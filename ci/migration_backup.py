"""Verify a cold migration bundle and copy it to a new private location."""

from contextlib import closing
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import shutil
import sqlite3
import subprocess
import tarfile
import xml.etree.ElementTree as ET

from . import deployment, deployment_runtime, evidence, review
from .client import positive_id
from .migration_inventory import (LEGACY, PERMANENT, Blocked, digest, docker_resources, observers, pipeline,
                                  require, script_hash)
from .source import MASTER, valid_sha


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def ledger(home, config=None):
    """No Registry constructor, schema changes, WAL creation or reconciliation."""
    state = home / "admissions.sqlite3"
    require(not state.is_symlink() and state.is_file(), "Missing registry")
    for suffix in ("-journal", "-wal", "-shm"):
        require(not state.with_name(state.name + suffix).exists(follow_symlinks=False), "Unstable registry")
    with state.open("rb") as stream:
        require(stream.read(20)[18:] == b"\x01\x01", "Unsupported database journal")
    # Use ordinary shared locks on a live registry. An immutable connection would bypass them.
    with closing(sqlite3.connect(state.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        require(db.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Damaged registry")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        require(version in (4, 5, 6, 7), "Unsupported registry")
        control, = db.execute("SELECT * FROM control")
        if config:
            require((control["path"], control["alias"], control["port"]) == (config.key, config.alias, config.port),
                    "Registry binding changed")
        rows = [dict(row) for row in db.execute("SELECT * FROM attempts ORDER BY rowid")]
        tables = {item[0] for item in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        tests = ([dict(row) for row in db.execute("SELECT * FROM deployments ORDER BY rowid")]
                 if "deployments" in tables else [])
        reviews = ([dict(row) for row in db.execute("SELECT * FROM test_reviews ORDER BY rowid")]
                   if "test_reviews" in tables else [])
        for row in rows:
            require(re.fullmatch("[a-f0-9]{32}", row["id"]) and valid_sha(row["sha"]), "Invalid attempt")
            if version == 4:
                row.update(pipeline="026", target_ref="", target_sha="")
        return dict(version=version, binding=digest(dict(control)), attempts=rows, tests=tests, reviews=reviews)


def check_reviews(home, data, manifests):
    """Verify pinned files offline, including superseded attempts and retired deployments."""
    deployments = {row["attempt"]: deployment.Candidate.from_record(row) for row in data["tests"]}
    require(len(deployments) == len(data["tests"]), "Duplicate TEST deployment")
    for row in data["reviews"]:
        attempt = row["attempt"]
        approved = row["review_sha256"]
        try:
            context = review.read_review(home, attempt, approved)["context"]
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise Blocked("Invalid TEST review file") from error
        require(attempt in manifests and isinstance(context, dict), "Missing TEST evidence")
        manifest, proof = manifests[attempt]
        require(manifest["pipeline"] == "027" and context.get("manifestSha256") == proof
                and all(context.get(key) == value for key, value in evidence.report_context(manifest).items())
                and manifest["components"] and context.get("packageSha256") == manifest["components"][0]["sha256"],
                "TEST review identity mismatch")
        candidate = deployments.pop(attempt, None)
        require((row["status"] == "QUEUED") == (candidate is not None), "Missing or unexpected TEST deployment")
        if candidate:
            require(candidate == deployment.Candidate(attempt, manifest["ref"], manifest["requestedSha"],
                                                      manifest["testedSha"], proof, context["packageSha256"],
                                                      manifest["phase"], approved), "TEST deployment mismatch")
    require(not deployments, "Missing TEST review")


def history(home, data):
    archive = home / "builds"
    require(not archive.is_symlink() and not archive.is_junction(), "Unexpected builds link")
    attempts = []
    pending = []
    manifests = {}
    for row in data["attempts"]:
        attempt = row["id"]
        folder = archive / attempt
        proof = None
        verdict = None
        if row["status"] not in ("finished", "rejected", "stopped"):
            pending.append(attempt)
        elif folder.exists(follow_symlinks=False):
            source, combined = evidence.verified_passes(folder, row)
            require(not evidence.needs_combination(source) or combined is not None, "Missing combined pass")
            proof = evidence.manifest_hash(folder / "combined" if combined else folder)
            final = combined or source
            verdict = final["status"]
            manifests[attempt] = final, proof
        attempts.append(dict(id=attempt, sha=row["sha"], proof=proof, verdict=verdict, record=digest(row)))
    known = {row["id"] for row in attempts}
    if archive.exists():
        require(all(item.name == "owner" or item.name in known for item in archive.iterdir()),
                "Unassigned build evidence")
    latest = {row["ref"]: row for row in data["attempts"]}
    eligible = {row["id"] for row in latest.values() if row["pipeline"] == "027"
                and row["status"] == "finished" and row["result"] == "SUCCESS"}
    for row in data["reviews"]:
        require(row["attempt"] in known and row["status"] in ("WAITING", "QUEUED", "FAIL"), "Unknown TEST review")
        if row["status"] == "WAITING" and row["attempt"] in eligible:
            pending.append(row["attempt"])
    check_reviews(home, data, manifests)
    return dict(binding=data["binding"], version=data["version"], attempts=attempts, pending=pending,
                tests=digest(data["tests"]), reviews=digest(data["reviews"]),
                deployments={row["attempt"]: digest(vars(deployment.Candidate.from_record(row)))
                             for row in data["tests"]},
                approvals={row["attempt"]: digest(row["review_sha256"]) for row in data["reviews"]})


def tree_hash(root):
    """Cover every regular file and empty directory. Do not follow links."""
    require(root.is_dir() and not root.is_symlink() and not root.is_junction(), "Invalid bundle")
    entries = {}
    pending = list(root.iterdir())
    while pending:
        path = pending.pop()
        require(not path.is_symlink() and not path.is_junction(), "Unexpected link in cold export")
        key = path.relative_to(root).as_posix()
        if path.is_dir():
            entries[key] = None
            pending.extend(path.iterdir())
        else:
            require(path.is_file() and path.stat().st_nlink == 1, "Unsupported file in cold export")
            entries[key] = file_hash(path)
    return digest(entries)


def check_run_file(archive, entry, build, number):
    require(entry.isfile() and entry.size > 0, "Missing build content")
    with archive.extractfile(entry) as stream:
        if entry.name.endswith("/log"):
            require(hashlib.file_digest(stream, "sha256").hexdigest() == build.get("logSha256"),
                    "Changed build log")
            stream.seek(max(0, entry.size - 4096))
            tail = stream.read().rstrip()
            result = b"Finished: " + build["result"].encode()
            require(tail.endswith(b"\n" + result) and (entry.size > 4096 or tail[:-len(result)].strip()),
                    "Incomplete build log")
            return
        require(entry.size < 16 * 1024 * 1024, "Oversized build metadata")
        try:
            root = ET.fromstring(stream.read())
        except ET.ParseError as error:
            raise Blocked("Invalid build metadata") from error
    require(root.findtext("number", number) == number and root.findtext("result") == build["result"],
            "Changed build result or number")
    description = root.findtext("description", "")
    require(description.startswith("METADATA ONLY ") == build["metadata"]
            and digest(description) == build["descriptionDigest"], "Changed build description")
    return root


def original_job(name, job):
    return (job["mode"] == "legacy-metadata"
            and LEGACY.get(name, {}).get(job["script"]) == {"revision": "bec5aea", "mode": "metadata"})


def original_probe(root, job):
    """Recognize only the original sandboxed master probe recorded inside this run."""
    if not original_job("master", job) or root.tag != "flow-build":
        return False
    if len(root.findall("execution")) != 1 or len(root.findall(".//script")) != 1:
        return False
    execution = root.find("execution")
    if execution.attrib != {"class": "org.jenkinsci.plugins.workflow.cps.CpsFlowExecution"}:
        return False
    fields = ("description", "result", "execution/sandbox", "execution/done", "execution/result",
              "execution/loadedScripts", "execution/script")
    for tag in fields:
        nodes = root.findall(tag)
        if len(nodes) != 1 or len(nodes[0]):
            return False
        attributes = {"class": "linked-hash-map"} if tag == "execution/loadedScripts" else {}
        if nodes[0].attrib != attributes:
            return False
    return (execution.findtext("sandbox") == execution.findtext("done") == "true"
            and execution.findtext("result") == "SUCCESS" and not execution.findtext("loadedScripts")
            and script_hash(execution.findtext("script", "")) == job["script"])


def archived_pipeline(name, xml, expected_config):
    """Jenkins inserts an empty actions list when reserializing the original probes."""
    job = pipeline(name, xml)
    if job["config"] != expected_config and original_job(name, job):
        canonical = ET.canonicalize(xml, with_comments=True)
        if ET.fromstring(xml).find("actions") is None:
            expanded = re.sub(r"^(<flow-definition[^>]*>)(\s*)(?=<keepDependencies>)",
                              r"\1\2<actions></actions>\2", canonical, count=1)
            if digest(expanded) == expected_config:
                job["config"] = expected_config
    return job


def controller_archive(path, jobs):
    """Check a tar stream from docker cp, without extracting controller secrets or following links."""
    files = set()
    configs = {}
    expected = {}
    probes = set()
    for key, metadata in jobs.items():
        for build in metadata["builds"]:
            require(build["building"] is False and build["result"], "Busy controller")
            number = str(positive_id(build["number"]))
            for kind in ("build.xml", "log"):
                identity = key, number, kind
                require(identity not in expected, "Duplicate build in inventory")
                expected[identity] = build
    with tarfile.open(path, "r:") as archive:
        for entry in archive:
            name = PurePosixPath(entry.name).as_posix()
            require(not name.startswith("/") and ".." not in name.split("/"), "Invalid archive path")
            run = re.fullmatch(r"jobs/([^/]+)/builds/([^/]+)/(build\.xml|log)", name)
            if run:
                raw, number, kind = run.groups()
                key = raw if raw in jobs else "foreign-" + digest(raw)
                build = expected.pop((key, number, kind), None)
                require(build is not None, "Unexpected controller history")
                root = check_run_file(archive, entry, build, number)
                if key == "master" and kind == "build.xml" and original_probe(root, jobs[key]):
                    probes.add(build["number"])
            if not entry.isfile():
                continue
            require(name not in files, "Duplicate controller file")
            files.add(name)
            match = re.fullmatch(r"jobs/([^/]+)/config\.xml", name)
            if match or name == "queue.xml":
                require(entry.size < 16 * 1024 * 1024, "Oversized controller metadata")
                xml = archive.extractfile(entry).read()
                if match:
                    raw = match[1]
                    key = raw if raw in jobs else "foreign-" + digest(raw)
                    require(key in jobs, "Unexpected controller job")
                    configs[key] = archived_pipeline(raw, xml, jobs[key]["config"])
                else:
                    require(not list(ET.fromstring(xml).findall("./items/*")), "Pending Jenkins queue")
    require("config.xml" in files and set(configs) == set(jobs), "Incomplete controller export")
    require(not expected, "Missing build history")
    for name, metadata in jobs.items():
        for field, value in configs[name].items():
            require(metadata[field] == value, f"Changed pipeline {field} for job {digest(name)[:12]}")
    return probes


def check_managed_runs(report, data, probes=frozenset()):
    """Match every finished attempt to its Jenkins run, leaving unrelated jobs intact."""
    archived = {entry["id"]: entry for entry in report["registry"]["attempts"]}
    finished = [row for row in data["attempts"] if row["status"] == "finished"]
    runs = {row["url"]: row for row in finished}
    require(len(runs) == len(finished), "Duplicate build assignment")
    for name, job in report["controller"]["jobs"].items():
        if job["mode"] == "unknown":
            continue
        for build in job["builds"]:
            url = report["url"] + f"/job/{name}/{build['number']}/"
            require(url in runs and runs[url]["result"] == build["result"], "Unassigned build")
            row = runs.pop(url)
            identity = f"{row['repo']} {row['ref']} {row['sha']} {row['id']} {row['parent'] or ''}"
            metadata = build["metadata"] and build["descriptionDigest"] == digest("METADATA ONLY " + identity)
            legacy = (report.get("project") == PERMANENT and name == "master" and build["number"] in probes
                      and row["pipeline"] == "026" and row["repo"] == "iacockpit" and row["ref"] == MASTER
                      and row["result"] == "SUCCESS" and not build["metadata"]
                      and build["descriptionDigest"] == digest(identity))
            entry = archived[row["id"]]
            require(row["job"] == name and (entry["proof"] or metadata or legacy), "Missing build proof")
            if not metadata and row["pipeline"] == "027" and row["result"] == "SUCCESS":
                require(entry["verdict"] == "PASS", "Missing final PASS for successful build")
    require(not runs, "Missing controller history")


def bundle(root):
    fingerprint = tree_hash(root)
    home = root / "home"
    inventory = json.loads((root / "inventory.json").read_text(encoding="utf-8-sig"))
    require(not inventory["observers"] and not inventory["controller"]["queue"], "Admissions are not paused")
    require((home / "monitor.json").is_file() and (root / "authorizations").is_dir(), "Incomplete host export")
    data = ledger(home)
    actual = history(home, data)
    require(not actual["pending"] and actual == inventory["registry"], "Unresolved or changed registry")
    probes = controller_archive(root / "state.tar", inventory["controller"]["jobs"])
    check_managed_runs(inventory, data, probes)
    return fingerprint, inventory


def copy_bundle(source, destination, expected=None):
    """For both backup and restore, fail if the destination exists, even after an interrupted copy."""
    source = source.resolve(strict=True)
    require(not destination.resolve().is_relative_to(source), "Nested destination")
    before, _ = bundle(source)
    require(expected is None or expected == before, "Unexpected backup digest")
    destination.mkdir(mode=0o700)
    for path in source.iterdir():
        target = destination / path.name
        if path.is_dir():
            shutil.copytree(path, target, symlinks=True)
        else:
            shutil.copy2(path, target, follow_symlinks=False)
    require(bundle(destination)[0] == before == tree_hash(source), "Copy verification failed")
    return before


def stopped(inventory, home):
    """Only allow capture of the exact stopped stack identified while it was still online."""
    project = inventory["project"]
    require(not observers(home), "Observer still active")
    current = [item for item in docker_resources().values() if item["project"] == project]
    original = [row for group in inventory["stack"].values() for row in group.values()]
    require(project != "foreign" and len(current) == len(original), "Project changed")
    for row in current:
        previous = inventory["stack"][row["kind"]][row["role"]]
        if row["kind"] == "container":
            require(row["status"] == "exited", "Service still running")
            row = dict(row, status=previous["status"])
        elif row["kind"] == "network":
            require(not row["attached"], "Network still occupied")
            row = dict(row, attached=previous["attached"])
        require(row == previous, "Resource changed")
    return inventory["stack"]["container"]["controller"]["id"]


def capture(config, inventory, destination):
    home = config.state.parent
    auth = home.with_name(home.name + ".authorizations")
    require(not destination.resolve().is_relative_to(home) and not destination.resolve().is_relative_to(auth),
            "Nested destination")
    require(not inventory["observers"] and not inventory["controller"]["queue"]
            and not inventory["registry"]["pending"], "Admissions are not paused")
    require(history(home, ledger(home, config)) == inventory["registry"], "Registry changed")
    identity = stopped(inventory, home)
    require(re.fullmatch("[a-f0-9]{64}", identity), "Invalid controller ID")
    destination.mkdir(mode=0o700)
    (destination / "inventory.json").write_text(json.dumps(inventory), encoding="utf-8")
    for source, target in ((home, destination / "home"), (auth, destination / "authorizations")):
        if source == auth and not source.exists(follow_symlinks=False):
            require(not inventory["stack"]["container"]["controller"]["bindings"], "Missing authorizations")
            target.mkdir()
            continue
        before = tree_hash(source)
        shutil.copytree(source, target, symlinks=True)
        require(tree_hash(target) == before == tree_hash(source), "Host export changed")
    env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "TEMP", "TMP") if key in os.environ}
    with (destination / "state.tar").open("xb") as stream:
        subprocess.run(["docker", "--host", deployment_runtime.local_host(), "cp",
                        identity + ":/var/jenkins_home/.", "-"], stdout=stream, stderr=subprocess.DEVNULL,
                       env=env, timeout=600, check=True)
    require(stopped(inventory, home) == identity, "Controller changed")
    return bundle(destination)[0]
