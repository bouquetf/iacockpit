"""Allow-list runner evidence and publish atomic, host-owned manifests."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import tarfile
import textwrap
import time

from . import python_checks
from .runner import browser
from .runner.prepare import DATABASE
from .runner.probe import STAGES, command
from .snapshot import merge_sha, validate_path
from .source import Config, valid_ref, valid_sha, valid_target

PREVIOUS_BROWSER_PROFILE = "b43f66fc7cfc85a30e1b8883f4965aa85e6ef007a48d5d0593c62c4744c81acb"
LEGACY_BROWSER_PROFILE = "9b7b9a4ffa3cd225d72e18b5a24344d54a03681d54961e37012b8e50a3e28b20"
JSON_LIMIT = 64 * 1024
INTERRUPTED = "interrupted, retry required"
REPLACE_TIMEOUT = 0.5
GRADLE = (r"^> Task :verifyRunnerStage$", r"^BUILD SUCCESSFUL in ")
WEB_COUNT = r"Tests\s+([1-9]\d*) passed \((\d+)\)"
VITEST_SEGMENT = r"[a-zA-Z0-9._@+-]+"
VITEST_PATH = re.compile(
    rf"^([ \t]*(?:PASS|\u2713)[ \t]+)(?:{VITEST_SEGMENT}[/\\])*(?:{VITEST_SEGMENT})?"
    r"\.(?:test|spec)\.[cm]?[jt]sx?(?=[ \t]|$)", re.M)
REQUIRED = {
    "quick": (*GRADLE, r"^> Task :verifyModules$", r"^> tsc --noEmit$",
              r"^> eslint \. (?:--report-unused-disable-directives(?: --max-warnings 0)?|--max-warnings 0)$"),
    "java": (*GRADLE, r'<testcase name="testMigrationApplied\(\)" '
              r'classname="org\.jaalon\.iacockpit\.core\.db\.FlywayMigrationTest"'),
    "web": (WEB_COUNT,),
    "contract": (*GRADLE, r"^Matching client entries: [1-9]\d*$"),
    "build": (*GRADLE, r"^> Task :build(?: UP-TO-DATE)?$"),
    "package": (r"^Matching web package: index.html and assets: [1-9]\d*$",
                r"^[0-9a-f]{64}  /tmp/package.tar$"),
}
TOOLS = dict(java="25", gradle="9.9.4", node="22.20.0", npm="10.9.3", postgres=DATABASE,
             generator="7.28.0", checkstyle="10.26.1", quarkus="3.40.2")
CRITERIA = {
    "quick": "Python suites, compilation, Checkstyle, module boundaries, TypeScript and ESLint",
    "java": "Java tests including Flyway migration",
    "web": "Complete Vitest suite",
    "contract": "Generated client matches the OpenAPI contract",
    "build": "Quarkus application build",
    "package": "Web assets and packaged application readiness",
}


def stage_definition(name, client=None):
    if client is None:
        # Preparation may stop before the runner takes the client snapshot.
        planned = f"sh /opt/step.sh {name}" + (" <clientSha256>" if name == "contract" else "")
    else:
        planned = " ".join(command(name, client))
    return dict(criterion=CRITERIA[name], command=planned)


def report_context(manifest):
    keys = ("version", "attempt", "job", "build", "pipeline", "agent", "requestedSha", "testedSha", "tools")
    if manifest["pipeline"] == "027":
        keys += ("ref", "parent", "phase", "targetRef", "targetSha", "mode", "parents", "tree", "sourceSha256",
                 "previousSha256")
    context = {key: manifest[key] for key in keys}
    context["clientSha256"] = manifest.get("clientSha256")
    return context


def gradle_tasks(log, *, missing_quick_check=False):
    outcomes = re.finditer(
        r"^> Task (:[^\n]+)?:(compile(?:Test)?Java|test|checkstyleMain|checkstyleTest|"
        r"verifyModules|verifyRunnerStage|installWeb|buildWeb|copyWeb|build|quarkusBuild)"
        r"(?: (FAILED|SKIPPED|UP-TO-DATE|NO-SOURCE))?$", log, re.M)
    tasks = set()
    failed = set()
    for match in outcomes:
        project, name, outcome = match.groups()
        # Use the same public paths and hash input as the runner's JUnit collector.
        if project and project not in (":foundation", ":gateway"):
            project = ":module-" + hashlib.sha256(project.encode()).hexdigest()[:16]
        task = f"{project or ''}:{name}"
        if len(tasks) < 128:
            tasks.add(task)
        if outcome == "FAILED" and len(failed) < 128:
            failed.add(task)
    # Gradle may report the failure without a FAILED progress line.
    if missing_quick_check and len(failed) < 128 and re.search(
            r"^Execution failed for task ':verifyRunnerStage'"
            r"(?: \(registered in initialization script '/opt/verify\.gradle'\))?\.$", log, re.M):
        failed.add(":verifyRunnerStage")
    # A long list of successful tasks must never hide a later failure.
    return sorted(tasks | failed), sorted(failed)


def failure_reason(failed, log):
    # Mirror the verified build graph: root depends on foundation, never the reverse.
    if len(failed) != 1:
        return "multiple failed tasks, cause unconfirmed"
    task = failed[0]
    if task in (":foundation:compileJava", ":foundation:compileTestJava"):
        return "foundation failed, root is a potential consumer"
    if task in (":compileJava", ":compileTestJava"):
        # Source excerpts can mention unrelated calls in comments or string literals.
        identity = r"(?:org\.jaalon\.iacockpit\.core\.identity\.\w+|Actor(?:Provider)?)"
        location = r"location:[ \t]+(?:variable [\w$]+ of type|class|interface) " + identity
        call = r"error: " + identity + r"\.\w+\([^\n()]*\)"
        if any(re.search(rf"^[ \t]*{pattern}[ \t]*$", log, re.M) for pattern in (location, call)):
            return "root consumer failed using foundation API"
        return "root consumer failed, foundation involvement unconfirmed"
    project, _, name = task.rpartition(":")
    if project and name in ("compileJava", "compileTestJava"):
        return project[1:] + " failed, consumers unknown"
    return "failed task " + task


def diagnostic_issue(details, log=None):
    if details["exitCode"] != 0:
        return "command failed"
    if not isinstance(details["failed"], list) or details["failed"]:
        return failure_reason(details["failed"], log) if log is not None else "unexpected failed task"
    if details["notices"]["react"] != 0:
        return "mandatory warning"
    return None


def inspect_log(stage: str, code: int, output: bytes):
    log = re.sub(r"\x1b\[[0-9;]*m", "", output.decode(errors="replace")).replace("\r", "")
    reason = "verified"
    if code != 0:
        reason = "command failed"
        for marker, message in (
            ("Client drift:", "generated client differs"),
            ("Client changed during build", "client modified during checks"),
            ("Missing required check:", "missing required check"),
            ("offline mode", "missing offline dependency"),
            ("web content", "web package mismatch"),
            ("Project dependency cycle:", "module dependency cycle"),
            ("Circular dependency between the following tasks", "module dependency cycle"),
            ("Gateway must depend only on foundation", "forbidden module dependency"),
            ("Foundation must not depend on other projects", "forbidden module dependency"),
            ("The application must assemble gateway and foundation", "forbidden module dependency"),
            ("Infrastructure must depend only on foundation and gateway", "forbidden module dependency"),
            ("Workspace must depend only on foundation and infrastructure", "forbidden module dependency"),
            ("Legacy actions must depend only on foundation and infrastructure", "forbidden module dependency"),
            ("The application must assemble gateway, foundation, infrastructure and workspace",
             "forbidden module dependency"),
            ("The application must assemble gateway, foundation, infrastructure, workspace and legacy actions",
             "forbidden module dependency"),
            ("GatewayBoundaryTest >", "gateway boundary violation"),
        ):
            if marker.lower() in log.lower():
                reason = message
                break
    elif stage == "web" and re.search(r"(?i)\bwarn(?:ing)?\b|not wrapped in act", VITEST_PATH.sub(r"\1", log)):
        reason = "mandatory warning"
    elif any(not re.search(pattern, log, re.M) for pattern in REQUIRED[stage]):
        reason = "missing evidence"
    elif stage == "web" and (re.search(r"Tests\s++.*(?:skipped|todo|failed)", log)
                             or any(m[1] != m[2] for m in re.finditer(WEB_COUNT, log))):
        reason = "incomplete web suite"

    # Never publish raw diagnostics, exception messages or candidate-controlled names.
    tasks, failed = gradle_tasks(log, missing_quick_check=stage == "quick" and reason == "missing required check")
    facts = []
    for match in re.finditer(r"Matching client entries: \d{1,5}|Matching web package: index.html and assets: \d{1,5}"
                             r"|Tests\s+(\d{1,5}) passed|testMigrationApplied\(\)", log):
        facts.append(f"Tests {match[1]} passed" if match[1] else match[0])
        if len(facts) == 16:
            break
    if stage == "web" and reason == "verified" and not has_web_count(facts):
        reason = "missing evidence"
    notes = dict(jvm=log.count("Server VM warning:"), react=log.count("not wrapped in act"),
                 generator=log.count("WARN  o.o."))
    if stage != "web":
        notes["staticWarnings"] = len(re.findall(
            r"(?im)^(?:.*\.java:\d+: warning:|\s*\[WARN]|\s*warning:|.*\b[1-9]\d* warnings?$)", log))
    if reason == "command failed" and failed:
        reason = failure_reason(failed, log)
    details = dict(exitCode=code, tasks=tasks, failed=failed, checks=facts, notices=notes)
    if reason == "verified":
        reason = diagnostic_issue(details, log) or reason
    return reason, details


def has_web_count(checks):
    return any(re.fullmatch(r"Tests\s+[1-9]\d* passed", fact) for fact in checks)


def verify_package(data, output):
    digest = hashlib.sha256(data).hexdigest()
    if re.findall(rb"^([0-9a-f]{64}) {2}/tmp/package\.tar$", output, re.M) != [digest.encode()]:
        raise ValueError("Package hash mismatch")
    check_package(io.BytesIO(data))
    return digest


def check_package(stream):
    seen = set()
    launcher = False
    with tarfile.open(fileobj=stream, mode="r:") as archive:
        for entry in archive:
            if (not entry.name.startswith("quarkus-app/") and entry.name != "quarkus-app"
                    or entry.type not in (b"5", b"0")
                    or entry.linkname or len(seen) >= 10000):
                raise ValueError("Invalid package member")
            validate_path(entry.name, seen)
            if entry.name == "quarkus-app/quarkus-run.jar":
                launcher = entry.isfile() and entry.size > 0
    if not launcher:
        raise ValueError("Incomplete package")


class ReportTooLarge(ValueError):
    """The serialized report cannot be read back by the archive reader."""


def replace_json(temporary, path):
    deadline = time.monotonic() + REPLACE_TIMEOUT
    while True:
        try:
            temporary.replace(path)
            return
        except PermissionError as error:
            # Windows readers may briefly deny deletion of the previous manifest.
            if getattr(error, "winerror", None) not in (5, 32, 33):
                raise
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise
            time.sleep(min(0.02, remaining))
            if time.monotonic() >= deadline:
                raise


def write_json(path, value):
    data = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    if len(data) > JSON_LIMIT:
        raise ReportTooLarge("report exceeds 64 KiB")
    temporary = path.with_suffix(".json.pending")
    stream = temporary.open("xb")
    try:
        with stream as output:
            if output.write(data) != len(data):
                raise OSError("Incomplete JSON write")
        replace_json(temporary, path)
    except BaseException as error:
        try:
            temporary.unlink(missing_ok=True)
        except OSError as cleanup:
            error.add_note("Temporary file cleanup failed: " + type(cleanup).__name__)
        raise
    return hashlib.sha256(data).hexdigest()


def verdict(stages):
    if [stage["id"] for stage in stages] != list(STAGES):
        return "BLOCKED"
    if any(stage["status"] == "FAIL" for stage in stages):
        return "FAIL"
    return "PASS" if all(stage["status"] == "PASS" for stage in stages) else "BLOCKED"


def record_stage(folder, manifest, stage, status, duration, reason, details):
    name = stage["id"]
    path = folder / (name + ".json")
    report = dict(stage=name, status=status, durationMs=duration, reason=reason, **details)
    if manifest["version"] == 3:
        report.update(context=report_context(manifest), **stage_definition(name, manifest.get("clientSha256")))
    digest = write_json(path, report)
    stage.update(status=status, durationMs=duration, reason=reason, report=path.name, sha256=digest)


def initial_manifest(row, agent, number, image, previous=None):
    stages = [dict(id=name, status="BLOCKED", durationMs=0, reason="waiting for prerequisite",
                   report=None, sha256=None, **stage_definition(name)) for name in STAGES]
    return dict(version=3, pipeline="027", job=row["job"], build=number, agent=agent,
                phase="combined" if previous else "source", previousSha256=previous,
                targetRef=row["target_ref"], targetSha=row["target_sha"],
                mode=None, parents=[], tree=None, sourceSha256=None, status="BLOCKED",
                attempt=row["id"], parent=row["parent"], ref=row["ref"], requestedSha=row["sha"],
                testedSha=None, stages=stages, tools=dict(TOOLS, image=image), components=[])


class Evidence:
    def __init__(self, path, row, agent, number, image, *, combined=False):
        previous = None
        if combined:
            source = verify_source(path, row)
            if (not needs_combination(source) or source["agent"] != agent or source["build"] != number
                    or source["tools"]["image"] != image):
                raise ValueError("Invalid source pass")
            previous = manifest_hash(path)
            path = path / "combined"
        self.path = path
        self.path.mkdir()
        self.data = initial_manifest(row, agent, number, image, previous)
        self.stages = self.data["stages"]
        self.save()

    def save(self, *, blocked_by=None):
        if "clientSha256" in self.data:
            self.stages[STAGES.index("contract")].update(stage_definition("contract", self.data["clientSha256"]))
        if blocked_by is not None:
            for later in self.stages[STAGES.index(blocked_by) + 1:]:
                later["reason"] = "blocked by " + blocked_by
        self.data["status"] = verdict(self.stages)
        return write_json(self.path / "manifest.json", self.data)

    def record(self, name, status, duration, reason, details, *, package=None):
        stage = self.stages[STAGES.index(name)]
        if (package is not None) != (name == "package" and status == "PASS"):
            raise ValueError("Unexpected package payload")
        if package is not None:
            details = dict(details, packageSha256=hashlib.sha256(package).hexdigest())
        try:
            record_stage(self.path, self.data, stage, status, duration, reason, details)
        except ReportTooLarge as error:
            # Match the broker's error reply and release the session via its exception handler.
            record_stage(self.path, self.data, stage, "BLOCKED", 0, str(error), {})
            self.save(blocked_by=name)
            raise
        if package is not None:
            path = self.path / "package.tar"
            with path.open("xb") as stream:
                stream.write(package)
            self.data["components"] = [dict(name="quarkus-app", path=path.name,
                                            sha256=details["packageSha256"])]
        return self.save(blocked_by=name if status != "PASS" else None)


def check_archive_file(path, limit):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
        raise ValueError("Invalid archive file")


def archive_file(path, limit):
    check_archive_file(path, limit)
    return path.open("rb")


def read_json(path, expected=None):
    with archive_file(path, JSON_LIMIT) as stream:
        data = stream.read(JSON_LIMIT + 1)
    if len(data) > JSON_LIMIT or expected is not None and hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Invalid archive size or hash")
    return json.loads(data)


def success_issue(name: str, report, version=2):
    issue = diagnostic_issue(report)
    if issue:
        return issue
    if name == "quick" and version >= 2 and not python_checks.complete(report.get("python"), report.get("durationMs")):
        return "incomplete Python suite"
    if name == "java":
        suite = report["junit"]
        if (not suite["flyway"] or suite["tests"] < 1 or suite["suites"] < 1
                or any(suite[key] != 0 for key in ("skipped", "failures", "errors"))):
            return "incomplete Java suite"
    if name == "web" and not has_web_count(report["checks"]):
        return "incomplete web suite"
    return None


# Retain the two archived inventories for inspection only.
ARCHIVED_TITLES, ARCHIVED_AUDITS = browser.inventory(
    320, (320, 390, 768, 1440), ((1280, 1), (390, 1), (320, 1), (640, 2)))


def valid_browser_archive(proof, digest):
    profile = proof["profileSha256"]
    if profile not in (LEGACY_BROWSER_PROFILE, PREVIOUS_BROWSER_PROFILE):
        return browser.complete(proof, digest, proof["image"])
    legacy = profile == LEGACY_BROWSER_PROFILE
    expected = {hashlib.sha256(title.encode()).hexdigest(): (suite, ARCHIVED_AUDITS.get(title, ()))
                for suite, titles in ARCHIVED_TITLES.items() for title in titles
                if not legacy or title != browser.SHARED_ACTION}
    suites = dict(accessibility=3, ui=26 if legacy else 27, workflow=10, release=8)
    return browser.matches_inventory(proof, digest, proof["image"], suites, expected)


def check_report(folder, stage, manifest):
    name = stage["id"]
    status = stage["status"]
    version = manifest["version"]
    if version == 3:
        client = manifest.get("clientSha256")
        if client is None and status == "PASS":
            raise ValueError("Missing client snapshot")
        definition = stage_definition(name, client)
        if any(stage.get(key) != value for key, value in definition.items()):
            raise ValueError("Unexpected stage definition")
    elif "criterion" in stage or "command" in stage:
        raise ValueError("Unexpected legacy stage definition")
    if stage["report"] is None:
        if (status != "BLOCKED" or stage["sha256"] is not None
                or type(stage["durationMs"]) is not int or stage["durationMs"] != 0):
            raise ValueError("Missing report")
        return
    if stage["report"] != name + ".json" or not stage["sha256"]:
        raise ValueError("Unexpected report")
    report = read_json(folder / stage["report"], stage["sha256"])
    if not isinstance(report, dict):
        raise ValueError("Invalid report")
    if version == 3:
        context = report.get("context")
        if (context != report_context(manifest) or type(context["build"]) is not int
                or type(context["version"]) is not int
                or any(report.get(key) != value for key, value in definition.items())
                or manifest["testedSha"] is None and (name != "quick" or status != "BLOCKED")):
            raise ValueError("Unexpected report context")
    elif "context" in report:
        raise ValueError("Unexpected legacy report context")
    if (report["stage"] != name or any(report[key] != stage[key] for key in ("status", "reason", "durationMs"))
            or type(report["durationMs"]) is not int or type(stage["durationMs"]) is not int or stage["durationMs"] < 0
            or status not in ("PASS", "FAIL", "BLOCKED")
            or (status == "PASS") != (stage["reason"] == "verified")):
        raise ValueError("Inconsistent report")
    if status == "PASS" and success_issue(name, report, version):
        raise ValueError("Unexpected diagnostic")
    if name == "package" and status == "PASS" and manifest["pipeline"] == "027":
        component, = manifest["components"]
        if report.get("packageSha256") != component["sha256"]:
            raise ValueError("Unexpected package digest")
        if "browser" in report:
            proof = report["browser"]
            if (not isinstance(proof, dict) or not re.fullmatch("sha256:[a-f0-9]{64}", proof["image"])
                    or not valid_browser_archive(proof, component["sha256"])
                    or proof["durationMs"] > stage["durationMs"]):
                raise ValueError("Invalid browser evidence")


def verify_identity(data, row, source):
    target, requested = row["target_sha"], row["sha"]
    if (data["version"] != 3 or data["targetRef"] != row["target_ref"] or data["targetSha"] != target
            or data["phase"] != ("combined" if source else "source")):
        raise ValueError("Unexpected candidate inputs")
    if data["testedSha"] is None:
        if (data["parents"] != [] or data["tree"] is not None or data["mode"] is not None
                or data["sourceSha256"] is not None):
            raise ValueError("Unexpected untested identity")
        return
    tree = data["tree"]
    if not valid_sha(tree) or len(tree) != len(requested) or not re.fullmatch("[0-9a-f]{64}", data["sourceSha256"]):
        raise ValueError("Invalid tree or archive digest")
    # Older source and target archives omit parents. Promotion always compares
    # the complete list with the commit read from the trusted object store.
    parents = data["parents"]
    if not isinstance(parents, list) or any(not valid_sha(sha) or len(sha) != len(requested) for sha in parents):
        raise ValueError("Invalid commit parents")
    if source and data["mode"] == "merge":
        if parents != [target, requested]:
            raise ValueError("Unexpected merge parents")
        tested = merge_sha(tree, target, requested)
    elif source and data["mode"] == "target":
        tested = target
    elif not source and (data["mode"] == "source" or target and data["mode"] == "fast-forward"):
        tested = requested
    else:
        raise ValueError("Unexpected candidate mode")
    if data["testedSha"] != tested:
        raise ValueError("Unexpected tested revision")


def interrupted_source(row):
    """Only the admission survived. Never infer the agent or runner image from a draft."""
    match = re.fullmatch(r"http://127\.0\.0\.1:\d+/job/" + re.escape(row["job"]) + r"/([1-9]\d{0,9})/",
                         row["url"] or "")
    parent = row["parent"]
    if (not match or row["pipeline"] != "027" or row["status"] not in ("running", "finished")
            or not re.fullmatch("[a-f0-9]{32}", row["id"])
            or parent is not None and (not re.fullmatch("[a-f0-9]{32}", parent) or parent == row["id"])
            or not valid_ref(row["ref"]) or not valid_sha(row["sha"])
            or not valid_target(row["ref"], row["sha"], row["target_ref"], row["target_sha"])):
        raise ValueError("Unconfirmed interrupted admission")
    data = initial_manifest(row, None, int(match[1]), None)
    for stage in data["stages"]:
        stage["reason"] = INTERRUPTED
    return data


def verify_pass(folder, row, source=None):
    if folder.is_symlink() or folder.is_junction():
        raise ValueError("Unexpected archive directory")
    manifest = read_json(folder / "manifest.json")
    if source is None and manifest["agent"] is None:
        expected = interrupted_source(row)
        if json.dumps(manifest, sort_keys=True) != json.dumps(expected, sort_keys=True):
            raise ValueError("Unexpected interrupted source")
        return expected
    stages = manifest["stages"]
    status = verdict(stages)
    if (manifest["attempt"] != row["id"] or manifest["requestedSha"] != row["sha"]
            or manifest["ref"] != row["ref"] or manifest["parent"] != row["parent"]
            or manifest["job"] != row["job"] or manifest["status"] != status
            or type(manifest["version"]) is not int or manifest["version"] not in (1, 2, 3)
            or manifest["pipeline"] != row["pipeline"] or manifest["pipeline"] not in ("026", "027")
            or manifest["agent"] not in ("agent1", "agent2")
            or type(manifest["build"]) is not int or manifest["build"] < 1
            or not row["url"] or not row["url"].endswith(f"/job/{row['job']}/{manifest['build']}/")
            or [stage["id"] for stage in stages] != list(STAGES)):
        raise ValueError("Unexpected manifest")
    if manifest["pipeline"] == "027":
        verify_identity(manifest, row, source)
        if source:
            if (manifest["previousSha256"] != manifest_hash(folder.parent)
                    or any(manifest[key] != source[key] for key in ("agent", "build", "tools"))):
                raise ValueError("Mismatched source pass")
        elif manifest["previousSha256"] is not None:
            raise ValueError("Unexpected previous pass")
    elif manifest["testedSha"] not in (None, row["sha"]):
        raise ValueError("Unexpected legacy revision")
    if manifest["version"] == 3:
        if "clientSha256" in manifest and not isinstance(manifest["clientSha256"], str):
            raise ValueError("Invalid client snapshot")
        tools = manifest.get("tools")
        if (not isinstance(tools, dict) or not re.fullmatch("sha256:[0-9a-f]{64}", tools.get("image", ""))
                or tools != dict(TOOLS, image=tools["image"])):
            raise ValueError("Unexpected runner tools")
    blocked = False
    for stage in stages:
        if blocked and stage["report"] is not None:
            raise ValueError("Stage ran after failure")
        check_report(folder, stage, manifest)
        blocked = stage["status"] != "PASS"
    if status == "PASS":
        component, = manifest["components"]
        if component["path"] != "package.tar" or component["name"] != "quarkus-app" or not manifest["testedSha"]:
            raise ValueError("Unexpected package")
        with archive_file(folder / "package.tar", 128 * 1024 * 1024) as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != component["sha256"]:
                raise ValueError("Archive hash mismatch")
    elif manifest["components"]:
        raise ValueError("Unexpected components")
    return manifest


def manifest_hash(folder):
    with archive_file(folder / "manifest.json", JSON_LIMIT) as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_source(folder, row):
    if folder.name != row["id"]:
        raise ValueError("Unexpected archive directory")
    return verify_pass(folder, row)


def needs_combination(source):
    return (source["status"] == "PASS" and source["pipeline"] == "027" and bool(source["targetSha"])
            and source["mode"] != "fast-forward")


def check_initial_directory(folder):
    for entry in folder.iterdir():
        if entry.name != "manifest.json.pending":
            raise ValueError("Unexpected incomplete archive")
        check_archive_file(entry, JSON_LIMIT)


def verified_passes(folder, row, *, recover=False, agent=None):
    source = verify_source(folder, row)
    if agent is not None and source["agent"] != agent:
        raise ValueError("Unexpected archive agent")
    other = folder / "combined"
    if other.is_symlink() or other.is_junction():
        raise ValueError("Unexpected archive directory")
    if other.exists():
        if not needs_combination(source) or not other.is_dir():
            raise ValueError("Unexpected combined archive")
        if recover and not (other / "manifest.json").exists(follow_symlinks=False):
            # Only mkdir and the first exclusive JSON write may precede the initial manifest.
            check_initial_directory(other)
            return source, initial_manifest(row, source["agent"], source["build"], source["tools"]["image"],
                                            manifest_hash(folder))
        return source, verify_pass(other, row, source)
    return source, None


def verify_manifest(folder, row):
    source, combined = verified_passes(folder, row)
    if needs_combination(source) and combined is None:
        return dict(source, status="BLOCKED", components=[])
    return combined or source


def discard_drafts(folder, current):
    """Only the first unfinished stage could have started publishing files."""
    drafts = [folder / "manifest.json.pending"]
    duration = None
    if current["report"] is None:
        report = folder / (current["id"] + ".json")
        drafts.append(report.with_suffix(".json.pending"))
        if current["id"] == "package":
            drafts.append(folder / "package.tar")
            if report.exists(follow_symlinks=False):
                duration = read_json(report)["durationMs"]
                if type(duration) is not int or duration < 0:
                    raise ValueError("Invalid interrupted duration")
        else:
            drafts.append(report)
    # Validate all candidates before changing anything, including dangling links.
    for path in drafts:
        if path.exists(follow_symlinks=False):
            check_archive_file(path, 128 * 1024 * 1024 if path.name == "package.tar" else JSON_LIMIT)
    for path in drafts:
        path.unlink(missing_ok=True)
    return duration


def recover_evidence(folder, row, *, agent=None):
    """Reclaim abandoned files only at exclusive startup or after confirmed termination."""
    if folder.name != row["id"] or folder.is_symlink() or folder.is_junction():
        raise ValueError("Unexpected archive directory")
    if not (folder / "manifest.json").exists(follow_symlinks=False):
        data = interrupted_source(row)
        check_initial_directory(folder)
        (folder / "manifest.json.pending").unlink(missing_ok=True)
        write_json(folder / "manifest.json", data)
        return
    source, combined = verified_passes(folder, row, recover=True, agent=agent)
    data = combined or source
    if combined:
        folder = folder / "combined"
    if data["status"] != "BLOCKED":
        return
    # The manifest is the commit point. Never promote an uncommitted report or tar.
    stages = data["stages"]
    current = next(stage for stage in stages if stage["status"] != "PASS")
    duration = discard_drafts(folder, current)
    changed = False
    if duration is not None:
        record_stage(folder, data, current, "BLOCKED", duration, INTERRUPTED, {})
        changed = True
    for stage in stages:
        if stage["reason"] == "waiting for prerequisite":
            stage["reason"] = INTERRUPTED
            changed = True
    if changed:
        write_json(folder / "manifest.json", data)


PUBLIC_REASONS = {
    "waiting for prerequisite", INTERRUPTED, "verified", "merge conflict", "report exceeds 64 KiB",
    "cleanup failed", "command failed", "mandatory warning", "missing evidence", "incomplete web suite",
    "incomplete Java suite", "incomplete Python suite", "generated client differs", "client modified during checks",
    "missing required check", "missing offline dependency", "web package mismatch", "package browser checks failed",
    "multiple failed tasks, cause unconfirmed", "foundation failed, root is a potential consumer",
    "root consumer failed using foundation API", "root consumer failed, foundation involvement unconfirmed",
    "missing gateway boundary tests", "module dependency cycle", "forbidden module dependency",
    "gateway boundary violation", *("blocked by " + stage for stage in STAGES),
}


def public_reason(stage):
    reason = stage["reason"]
    if isinstance(reason, str):
        project = r"(?:gateway|foundation|module-[a-f0-9]{16})"
        task = (r"compile(?:Test)?Java|test|checkstyleMain|checkstyleTest|verifyModules|verifyRunnerStage|"
                r"installWeb|buildWeb|copyWeb|build|quarkusBuild")
        if (reason in PUBLIC_REASONS or re.fullmatch(project + " failed, consumers unknown", reason)
                or re.fullmatch(rf"failed task (?::{project})?:(?:{task})", reason)):
            return reason
        if reason.startswith("runner or admission unavailable: "):
            return "runner or admission unavailable"
    return "unrecognized reason"


def summary(folder, row, width):
    source, combined = verified_passes(folder, row)
    manifest = combined or source
    status = manifest["status"]
    lines = [row["id"], "SHA " + row["sha"], "Jenkins " + str(row["result"]), row["url"] or ""]
    if source.get("targetSha"):
        lines.append("Target " + source["targetRef"] + " " + source["targetSha"])
    for current in (source, combined):
        if current is None:
            continue
        if current["pipeline"] == "027":
            lines.append(f"{current['phase']} {current['mode']} tested {current['testedSha']}")
            lines.extend("Parent " + sha for sha in current["parents"])
        for stage in current["stages"]:
            lines.append(f"{stage['id']} {stage['status']} {stage['durationMs']} ms {public_reason(stage)}")
    if needs_combination(source) and combined is None:
        lines.append("Missing combined pass")
        status = "BLOCKED"
    if status == "PASS":
        lines.append("SHA256 " + manifest["components"][0]["sha256"])
        if manifest["pipeline"] == "027":
            directory = folder / "combined" if combined else folder
            package = manifest["stages"][-1]
            if "browser" not in read_json(directory / package["report"], package["sha256"]):
                lines.append("Build only (no browser qualification)")
            elif row["result"] != "SUCCESS":
                lines.append("Jenkins did not confirm qualification")
        if row["result"] != "SUCCESS":
            status = "BLOCKED"
    lines.append("Build " + status)
    return status, "\n".join(textwrap.fill(line, width) for line in lines)


def main():
    from .registry import Registry

    parser = argparse.ArgumentParser(description="Read build evidence or check local promotion eligibility")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--width", type=int, choices=(80, 120), default=80)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--approve-test", action="store_true", help="Record an independent review for the TEST watcher")
    modes.add_argument("--promotion", action="store_true", help="Check eligibility and queue TEST if configured")
    modes.add_argument("--promotion-only", action="store_true", help="Check eligibility without queuing TEST")
    modes.add_argument("--requirements", action="store_true", help="List private inspection inputs, without approval")
    parser.add_argument("--pr", action="append", metavar="N",
                        help="Request independent attestation for this PR with --promotion-only")
    parser.add_argument("--review-sha256", help="Digest of the independently approved private review")
    parser.add_argument("attempt")
    options = parser.parse_args()
    check_promotion = options.promotion or options.promotion_only
    if options.pr and (not options.promotion_only or options.review_sha256 is not None
                       or len(options.pr) != 1 or not re.fullmatch("[1-9][0-9]{0,18}", options.pr[0])):
        parser.error("Use a single positive --pr with --promotion-only and without --review-sha256")
    if options.review_sha256 and not (check_promotion or options.approve_test):
        parser.error("--review-sha256 requires --promotion-only, --promotion or --approve-test")
    try:
        offline = not (check_promotion or options.requirements or options.approve_test)
        registry = Registry(Config.read(options.config, offline=offline), read_only=bool(options.pr))
        with registry.transaction(False) as db:
            row, = db.execute("SELECT * FROM attempts WHERE id=?", (options.attempt,))
        if options.approve_test:
            from . import deployment

            deployment.approve_test(registry, row, options.review_sha256)
            print("TEST review recorded. Promotion requires verification by the watcher.")
            return 0
    except (OSError, KeyError, TypeError, ValueError, sqlite3.Error, IndexError, AttributeError, RecursionError):
        if not (check_promotion or options.approve_test):
            raise
        if options.pr:
            print("Check the trusted installation and attempt before retrying.")
        print("TEST review BLOCKED" if options.approve_test else "Promotion BLOCKED")
        return 2
    if check_promotion or options.requirements:
        from . import promotion, review

        if options.requirements:
            print(json.dumps(review.requirements(*promotion.inputs(registry, row)), indent=2))
            return 0
        if options.pr:
            from . import attestation_client

            result, details = attestation_client.decision(registry, row, int(options.pr[0]))
        else:
            result, details = promotion.decision(registry, row, options.review_sha256)
        if options.promotion and result == "PASS":
            from . import deployment

            try:
                if deployment.configured(registry.config):
                    deployment.enqueue_pass(registry, row, details)
                    print("TEST deployment recorded")
            except (sqlite3.Error, *deployment.ERRORS):
                print("Promotion BLOCKED")
                return 2
        print(textwrap.fill(details, options.width))
        print("Promotion " + result)
        return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[result]
    status, display = summary(registry.config.state.parent / "builds" / row["id"], row, options.width)
    print(display)
    return int(status != "PASS")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError, AttributeError, IndexError, sqlite3.Error,
            RecursionError, tarfile.TarError, subprocess.SubprocessError):
        raise SystemExit("BLOCKED: missing, inconsistent or damaged build evidence.") from None
