"""Cross-check Jenkins stages, local evidence and TEST without calling promote or reconcile."""

import hashlib
import re
from types import SimpleNamespace

from . import deployment, deployment_runtime, evidence, promotion, review
from .client import build_result, matches, parameters, positive_id
from .migration_inventory import LEGACY, PERMANENT, TARGETS, expected, require
from .runner import browser
from .source import MASTER, valid_sha


def quiet(inventory):
    require(not inventory["registry"]["pending"] and not inventory["controller"]["queue"], "Outstanding work")
    for job in inventory["controller"]["jobs"].values():
        require(all(build["building"] is False and build["result"] for build in job["builds"]), "Busy controller")


def permanent(sample):
    quiet(sample)
    require(sample["project"] == PERMANENT and sample["observers"] == 1, "Expected one permanent observer")
    require(sample["controller"]["nodes"] == [["Built-In Node", 0, False], ["agent1", 1, False],
                                             ["agent2", 1, False]], "Unexpected executors")
    jobs = sample["controller"]["jobs"]
    for name, fingerprint in expected().items():
        require(not jobs[name]["disabled"] and jobs[name]["script"] == fingerprint, "Unexpected active pipeline")
    for name in LEGACY.keys() & jobs.keys():
        if jobs[name]["mode"].startswith("legacy-"):
            require(jobs[name]["disabled"], "Legacy job still enabled")
    require(all(item["status"] == "running" for item in sample["stack"]["container"].values()),
            "Inactive permanent service")


def check_restart(before, after):
    """Compare two idle samples straddling a recreation and a repeated observation of unchanged refs."""
    permanent(before)
    permanent(after)
    require(before["registry"] == after["registry"] and before["controller"] == after["controller"],
            "History, evidence or admissions changed during restart")
    require(before["stack"]["volume"] == after["stack"]["volume"], "Storage changed")
    old_networks, new_networks = ({name: value["id"] for name, value in sample["stack"]["network"].items()}
                                  for sample in (before, after))
    require(old_networks == new_networks, "Network changed")
    old, new = (item["stack"]["container"]["controller"] for item in (before, after))
    require(old["id"] != new["id"] and old["ports"] == new["ports"] and old["image"] == new["image"],
            "Controller recreation not confirmed")


def console_stages(console, source, combined, failed):
    replies = [(prefix + stage["id"], stage["status"], stage["durationMs"])
               for manifest, prefix in ((source, ""), (combined, "combined-")) if manifest
               for stage in manifest["stages"] if stage["report"]]
    names = ["Admission", *(step for step, _, _ in replies)]
    if not failed:
        names.append("Verify evidence")
    labels = re.findall(r"^\[Pipeline\] \{ \(([^)]+)\)\s*$", console, re.MULTILINE)
    actual = re.findall(r"^([a-z-]+) ([A-Z]+) (\d+)ms\s*$", console, re.MULTILINE)
    require(labels == names and [(name, status, int(ms)) for name, status, ms in actual] == replies,
            "Stage results disagree")
    return names, sum(duration for _, _, duration in replies)


def check_run(controller, home, row, failed):
    attempt = row["id"]
    folder = home / "builds" / attempt
    source, combined = evidence.verified_passes(folder, row)
    manifest = combined or source
    selected = folder / "combined" if combined else folder
    fingerprint = evidence.manifest_hash(selected)
    number = positive_id(source["build"])
    path = f"/job/{row['job']}/{number}/"
    require(row["url"] == controller.url + path and row["pipeline"] == "027" and row["status"] == "finished"
            and row["repo"] == "iacockpit" and row["result"] == ("FAILURE" if failed else "SUCCESS"),
            "Unexpected build identity")
    builds = controller.query("/job/" + row["job"] +
                              "/api/json?tree=allBuilds[number,displayName,result,building,duration,description,"
                              "actions[parameters[name,value]]]")["allBuilds"]
    owner, = [build for build in builds if build["displayName"] == "Admitted " + attempt]
    require(owner["number"] == number and build_result(owner) == row["result"]
            and matches(owner, parameters(row)), "Unexpected admission owner")
    console = controller.get(path + "consoleText")
    stages, elapsed = console_stages(console.decode(), source, combined, failed)
    require(elapsed <= positive_id(owner["duration"]) <= promotion.BUDGET, "Unexpected build duration")
    require(evidence.needs_combination(source) == bool(combined), "Missing combined pass")
    if failed:
        report = evidence.read_json(folder / "java.json")
        require(manifest["status"] == "FAIL" and not combined and report["status"] == "FAIL"
                and report["reason"] == "failed task :test" and report["failed"] == [":test"]
                and report["exitCode"] != 0 and b"Unverified stage: java - check failed" in console
                and not (folder / "package.tar").exists() and not owner["description"].startswith("027 qualified"),
                "Expected a failing Java test without qualification")
    else:
        require(manifest["status"] == "PASS", "Expected a successful build")
        promotion.terminal(SimpleNamespace(client=controller), row, manifest, fingerprint)
        package = promotion.stage_proofs(folder, source)
        if combined:
            package = promotion.stage_proofs(selected, combined)
        ui = package["browser"]
        require(browser.complete(ui, package["packageSha256"], ui["image"]), "Incomplete browser proof")
    require(evidence.manifest_hash(selected) == fingerprint, "Evidence changed")
    return dict(attempt=attempt, sha=row["sha"], build=number, url=row["url"], result=row["result"],
                stages=stages, manifest=fingerprint, console=hashlib.sha256(console).hexdigest(),
                durationMs=owner["duration"]), manifest


def acceptance(config, controller, data, revisions):
    """Use externally provided green, red and integrated SHAs, in that order."""
    require(len(revisions) == len(set(revisions)) == 3 and all(valid_sha(sha) for sha in revisions),
            "Expected three independent revisions")
    runtime = deployment_runtime.Runtime(config)
    records = []
    for index, sha in enumerate(revisions):
        role = "master" if index == 2 else "branches"
        row, = [entry for entry in data["attempts"] if entry["sha"] == sha and entry["job"] == TARGETS[role]
                and entry["parent"] is None]
        require((row["ref"] == MASTER) == (role == "master") and config.job(row["ref"]) == row["job"]
                and (row["target_ref"] == MASTER and valid_sha(row["target_sha"]) if index < 2
                     else not row["target_ref"] and not row["target_sha"]), "Unexpected build role")
        receipt, manifest = check_run(controller, config.state.parent, row, index == 1)
        deployed = [test for test in data["tests"] if test["attempt"] == row["id"] or test["requested_sha"] == sha]
        if index == 1:
            require(not deployed, "Red revision reached TEST")
        else:
            item, = deployed
            candidate = deployment.Candidate.from_record(item)
            require(item["status"] == "ACTIVE" and candidate.attempt == row["id"] and candidate.ref == row["ref"]
                    and candidate.requested_sha == sha and candidate.tested_sha == manifest["testedSha"]
                    and candidate.manifest_sha256 == receipt["manifest"] and candidate.phase == manifest["phase"]
                    and candidate.package_sha256 == manifest["components"][0]["sha256"], "TEST identity mismatch")
            document = review.read_review(config.state.parent, row["id"], candidate.review_sha256)
            require(document["context"]["attempt"] == row["id"]
                    and document["context"]["manifestSha256"] == receipt["manifest"], "Review mismatch")
            require(runtime.health(candidate, item["url"]) and runtime.version(candidate, item["url"]),
                    "TEST did not confirm the package")
            receipt.update(test=item["url"], package=candidate.package_sha256)
        records.append(receipt)
    return records
