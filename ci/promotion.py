"""Fail-closed eligibility decision using the host's synchronized clone."""

import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import tarfile

from . import observations, review
from .client import build_result, matches, parameters, positive_id
from .evidence import (archive_file, check_package, manifest_hash, needs_combination, read_json, report_context,
                       verified_passes)
from .runner import browser
from .snapshot import MIB, candidate, snapshot
from .source import revisions
from .sync import synchronize

GATEWAY = "src/test/java/org/jaalon/iacockpit/gateway/GatewayBoundaryTest.java"
CONTROL_ROOT = Path(__file__).resolve().parents[1]
BUDGET = 1800000


class Failure(ValueError):
    """A measured rejection, as opposed to missing evidence."""


def check(condition):
    if not condition:
        raise ValueError("Missing or inconsistent qualification")


def controls(archive):
    # A renamed, disabled or rewritten verifier cannot be promoted on a matching task name alone.
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as entries:
        for name in (GATEWAY, "build.gradle.kts"):
            stream = entries.extractfile(name)
            check(stream is not None)
            actual = stream.read().replace(b"\r\n", b"\n")
            trusted = (CONTROL_ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            if name == "build.gradle.kts":
                begin = b'val verifyModules = tasks.register("verifyModules")'
                end = b'tasks.named("check") { dependsOn(verifyModules) }'
                check(trusted.count(begin) == trusted.count(end) == actual.count(begin) == actual.count(end) == 1)
                trusted = trusted[trusted.index(begin):trusted.index(end) + len(end)]
                check(trusted in actual)
            else:
                check(actual == trusted)


def terminal(registry, row, manifest, digest, *, include_window=False):
    number = manifest["build"]
    path = f"/job/{row['job']}/{number}/"
    check(row["url"] == registry.client.url + path and row["status"] == "finished" and row["result"] == "SUCCESS")
    timing = "timestamp," if include_window else ""
    build = registry.client.query(path + "api/json?tree=number,building,result,duration," + timing +
                                  "description,actions[parameters[name,value]]")
    check(positive_id(build["number"]) == number and build_result(build) == "SUCCESS")
    check(build["description"] == f"027 qualified {row['id']} {digest}")
    fields = parameters(row)
    action, = [item for item in build["actions"] if "parameters" in item]
    check(len(action["parameters"]) == len(fields) and matches(build, fields))
    duration = positive_id(build["duration"])
    return (positive_id(build["timestamp"]), duration) if include_window else duration


def stage_proofs(folder, manifest):
    reports = {}
    for stage in manifest["stages"]:
        proof = read_json(folder / stage["report"], stage["sha256"])
        check(type(proof["exitCode"]) is int and proof["exitCode"] == 0)
        check(type(proof["commandMs"]) is int and 0 < proof["commandMs"] <= stage["durationMs"])
        check(type(proof["notices"]["react"]) is int and proof["notices"]["react"] == 0)
        reports[stage["id"]] = proof
    for name in ("quick", "build"):
        check(":verifyModules" in reports[name]["tasks"])
    for name in ("java", "build"):
        suite = reports[name]["junit"]
        check(suite["flyway"] is True and type(suite["gatewayBoundaryTests"]) is int)
        check(4 <= suite["gatewayBoundaryTests"] < suite["modules"][":"]["tests"])
        for key in ("tests", "suites", "failures", "errors", "skipped"):
            check(all(type(counts[key]) is int and counts[key] >= 0 for counts in suite["modules"].values()))
            check(suite[key] == sum(counts[key] for counts in suite["modules"].values()))
        check(suite["suites"] > 0 and not any(suite[k] for k in ("failures", "errors", "skipped")))
    check(reports["java"]["junit"] == reports["build"]["junit"])
    check(any(re.fullmatch(r"Matching client entries: [1-9]\d*", item) for item in reports["contract"]["checks"]))
    check(any(re.fullmatch(r"Matching web package: index.html and assets: [1-9]\d*", item)
              for item in reports["package"]["checks"]))
    return reports["package"]


def local_tips(config, row):
    ref = row["ref"]
    check(row["repo"] == config.alias and row["job"] == config.job(ref))
    check(config.target_tip(ref) == (row["target_ref"], row["target_sha"]))
    check(dict(revisions(config)).get(ref) == row["sha"])


def tips(config, row):
    published = synchronize(config)
    if published is not None:
        target = row["target_ref"]
        check(published[row["ref"]] == row["sha"] and (not target or published[target] == row["target_sha"]))
    local_tips(config, row)


def installation(config):
    directory = config.state.parent / "builds"
    check(not directory.is_symlink() and not directory.is_junction())
    with archive_file(directory / "owner", 32) as stream:
        owner = stream.read(33).decode("ascii")
    check(re.fullmatch("[a-f0-9]{32}", owner))
    return observations.digest([owner, str(config.state), config.key, config.alias, config.port])


def _verified_inputs(registry, row):
    config = registry.config
    check(row["pipeline"] == "027" and re.fullmatch("[a-f0-9]{32}", row["id"]))
    folder = config.state.parent / "builds" / row["id"]
    check(not folder.parent.is_symlink() and not folder.parent.is_junction())
    source, combined = verified_passes(folder, row)
    manifest = combined or source
    if manifest["status"] == "FAIL":
        raise Failure("Build failed")
    check(manifest["status"] == "PASS" and needs_combination(source) == bool(combined))
    local_tips(config, row)
    selected = folder / "combined" if combined else folder
    digest = manifest_hash(selected)
    total = 0
    for current, directory in ((source, folder), (combined, selected)):
        if not current:
            continue
        total += sum(step["durationMs"] for step in current["stages"])
        archive, identity = candidate(config.repository, row["sha"], row["target_sha"], current is combined)
        check(all(value == current[key] for key, value in identity.items()))
        check(hashlib.sha256(archive).hexdigest() == current["sourceSha256"])
        controls(archive)
        package = stage_proofs(directory, current)
        with archive_file(directory / "package.tar", 128 * MIB) as stream:
            check_package(stream)
        if current is manifest:
            snapshots = {"candidate": (current["testedSha"], review.inventory(archive, current["testedSha"]))}
            report = package["browser"]
            check(re.fullmatch("sha256:[a-f0-9]{64}", report["image"]))
            check(report["profileSha256"] == browser.profile_hash(browser.scripts()))
            check(browser.complete(report, package["packageSha256"], report["image"]))
            check(report["durationMs"] + package["commandMs"] <= package["durationMs"])
    check(row["admitted"] >= row["detected"])
    if row["target_sha"]:
        target = row["target_sha"]
        snapshots["reference"] = (target, review.inventory(snapshot(config.repository, target), target))
    timestamp, duration = terminal(registry, row, manifest, digest, include_window=True)
    check(total <= duration)
    incomplete = sum(audit["incomplete"] for case in report["results"]["cases"] for audit in case["audits"])
    context = dict(report_context(manifest), installationSha256=installation(config),
                   manifestSha256=digest, packageSha256=report["packageSha256"],
                   browser=report["image"], incompleteAxe=incomplete, durationMs=duration, timestampMs=timestamp,
                   policy="errors-v1", referenceExemption=None if row["target_sha"] else review.NO_TARGET)
    check(manifest_hash(selected) == digest and verified_passes(folder, row) == (source, combined))
    return context, snapshots


def inputs(registry, row):
    evidence = _verified_inputs(registry, row)
    tips(registry.config, row)
    return evidence


def check_observation(db, row, *, synchronized=True):
    # Matching Git tips cannot revive a verdict after a different observation.
    # Same-pair retries have independent reviews and are ordered at TEST activation.
    check(db.execute("""
        SELECT 1 FROM attempts AS candidate WHERE candidate.id=? AND NOT EXISTS (
            SELECT 1 FROM attempts AS newer
            WHERE newer.repo=candidate.repo AND newer.ref=candidate.ref AND newer.job=candidate.job
              AND newer.rowid>candidate.rowid
              AND (newer.parent IS NULL OR (? AND
                   (newer.sha, newer.target_ref, newer.target_sha) <>
                   (candidate.sha, candidate.target_ref, candidate.target_sha)))
        )
    """, (row["id"], synchronized)).fetchone())


def decision(registry, row, approved):
    try:
        context, snapshots = _verified_inputs(registry, row)
        document = review.read_review(registry.config.state.parent, row["id"], approved)
        result, counts = review.compare(document, context, snapshots)
        block = document["observations"]
        review.verify_collection(registry.config.state.parent, row["id"], block)
        tips(registry.config, row)
        with registry.transaction(False) as db:
            stored = db.execute("SELECT * FROM attempts WHERE id=?", (row["id"],)).fetchone()
            check(stored is not None and dict(stored) == dict(row))
            check_observation(db, row, synchronized=registry.config.origin is not None)
        check(installation(registry.config) == context["installationSha256"])
        identity = {key: context[key] for key in ("attempt", "job", "build", "pipeline", "phase", "durationMs",
                                                   "timestampMs", "requestedSha", "parents", "policy")}
        return result, json.dumps(dict(identity, reference=context["targetSha"], tested=context["testedSha"],
                                       package=context["packageSha256"], manifest=context["manifestSha256"],
                                       review=approved, exemption=context["referenceExemption"], counts=counts,
                                       observationsSha256=observations.digest(block),
                                       manual=document["manual"], measurements=document["measurements"],
                                       recommendations=dict(durationOverTarget=context["durationMs"] > BUDGET,
                                                            detectionOverTarget=document["measurements"]["detectionMs"] >= 60000,
                                                            ideReport="jetbrains" in counts)),
                                  sort_keys=True)
    except observations.Missing:
        return "BLOCKED", "Missing observations"
    except observations.Incomplete:
        return "BLOCKED", "Incomplete or inconsistent observations"
    except Failure:
        return "FAIL", "Required check failed"
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, sqlite3.Error,
            RecursionError, tarfile.TarError, subprocess.SubprocessError):
        return "BLOCKED", "Missing, outdated or inconsistent evidence"
