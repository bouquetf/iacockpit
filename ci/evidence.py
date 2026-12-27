"""Allow-list runner evidence and publish atomic, host-owned manifests."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import tarfile
import textwrap
import time

from . import python_checks
from .runner.prepare import DATABASE
from .runner.probe import STAGES
from .snapshot import validate_path
from .source import Config

JSON_LIMIT = 64 * 1024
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


def gradle_tasks(log):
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
    tasks, failed = gradle_tasks(log)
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
    seen = set()
    launcher = False
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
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
    return digest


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


def record_stage(folder, stage, status, duration, reason, details):
    name = stage["id"]
    path = folder / (name + ".json")
    digest = write_json(path, dict(stage=name, status=status, durationMs=duration, reason=reason, **details))
    stage.update(status=status, durationMs=duration, reason=reason, report=path.name, sha256=digest)


class Evidence:
    def __init__(self, path, row, agent, number, image):
        self.path = path
        self.path.mkdir()
        self.stages = [dict(id=name, status="BLOCKED", durationMs=0, reason="waiting for prerequisite",
                            report=None, sha256=None) for name in STAGES]
        self.data = dict(version=2, pipeline="026", job=row["job"], build=number, agent=agent,
                         attempt=row["id"], parent=row["parent"], ref=row["ref"], requestedSha=row["sha"],
                         testedSha=None, stages=self.stages, tools=dict(TOOLS, image=image), components=[])
        self.save()

    def save(self, *, blocked_by=None):
        if blocked_by is not None:
            for later in self.stages[STAGES.index(blocked_by) + 1:]:
                later["reason"] = "blocked by " + blocked_by
        self.data["status"] = verdict(self.stages)
        write_json(self.path / "manifest.json", self.data)

    def record(self, name, status, duration, reason, details, *, package=None):
        stage = self.stages[STAGES.index(name)]
        if (package is not None) != (name == "package" and status == "PASS"):
            raise ValueError("Unexpected package payload")
        try:
            record_stage(self.path, stage, status, duration, reason, details)
        except ReportTooLarge as error:
            # Match the broker's error reply and release the session via its exception handler.
            record_stage(self.path, stage, "BLOCKED", 0, str(error), {})
            self.save(blocked_by=name)
            raise
        if package is not None:
            path = self.path / "package.tar"
            with path.open("xb") as stream:
                stream.write(package)
            self.data["components"] = [dict(name="quarkus-app", path=path.name,
                                            sha256=hashlib.sha256(package).hexdigest())]
        self.save(blocked_by=name if status != "PASS" else None)


def archive_file(path, limit):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
        raise ValueError("Invalid archive file")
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
    if name == "quick" and version == 2 and not python_checks.complete(report.get("python"), report.get("durationMs")):
        return "incomplete Python suite"
    if name == "java":
        suite = report["junit"]
        if (not suite["flyway"] or suite["tests"] < 1 or suite["suites"] < 1
                or any(suite[key] != 0 for key in ("skipped", "failures", "errors"))):
            return "incomplete Java suite"
    if name == "web" and not has_web_count(report["checks"]):
        return "incomplete web suite"
    return None


def check_report(folder, stage, version):
    name = stage["id"]
    status = stage["status"]
    if stage["report"] is None:
        if status != "BLOCKED" or stage["sha256"] is not None or stage["durationMs"] != 0:
            raise ValueError("Missing report")
        return
    if stage["report"] != name + ".json" or not stage["sha256"]:
        raise ValueError("Unexpected report")
    report = read_json(folder / stage["report"], stage["sha256"])
    if (report["stage"] != name or any(report[key] != stage[key] for key in ("status", "reason", "durationMs"))
            or type(stage["durationMs"]) is not int or stage["durationMs"] < 0
            or status not in ("PASS", "FAIL", "BLOCKED")
            or (status == "PASS") != (stage["reason"] == "verified")):
        raise ValueError("Inconsistent report")
    if status == "PASS" and success_issue(name, report, version):
        raise ValueError("Unexpected diagnostic")


def verify_manifest(folder, row):
    if folder.is_symlink() or folder.is_junction() or folder.name != row["id"]:
        raise ValueError("Unexpected archive directory")
    manifest = read_json(folder / "manifest.json")
    stages = manifest["stages"]
    status = verdict(stages)
    if (manifest["attempt"] != row["id"] or manifest["requestedSha"] != row["sha"]
            or manifest["testedSha"] not in (None, row["sha"])
            or manifest["ref"] != row["ref"] or manifest["parent"] != row["parent"]
            or manifest["job"] != row["job"] or manifest["status"] != status
            or type(manifest["version"]) is not int or manifest["version"] not in (1, 2) or manifest["pipeline"] != "026"
            or manifest["agent"] not in ("agent1", "agent2")
            or type(manifest["build"]) is not int or manifest["build"] < 1
            or not row["url"] or not row["url"].endswith(f"/job/{row['job']}/{manifest['build']}/")
            or [stage["id"] for stage in stages] != list(STAGES)):
        raise ValueError("Unexpected manifest")
    blocked = False
    for stage in stages:
        if blocked and stage["report"] is not None:
            raise ValueError("Stage ran after failure")
        check_report(folder, stage, manifest["version"])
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


def recover_evidence(folder, row, *, agent=None):
    """Reclaim abandoned files only at exclusive startup or after confirmed termination."""
    data = verify_manifest(folder, row)
    if agent is not None and data["agent"] != agent:
        raise ValueError("Unexpected archive agent")
    if data["status"] != "BLOCKED":
        return
    # The manifest is the commit point. Never promote an uncommitted report or tar.
    (folder / "manifest.json.pending").unlink(missing_ok=True)
    stages = data["stages"]
    package = stages[-1]
    changed = False
    if package["report"] is None and all(stage["status"] == "PASS" for stage in stages[:-1]):
        (folder / "package.json.pending").unlink(missing_ok=True)
        report = folder / "package.json"
        if report.exists():
            duration = read_json(report)["durationMs"]
            if type(duration) is not int or duration < 0:
                raise ValueError("Invalid interrupted duration")
            record_stage(folder, package, "BLOCKED", duration, "interrupted, retry required", {})
            changed = True
        (folder / "package.tar").unlink(missing_ok=True)
    for stage in stages:
        if stage["reason"] == "waiting for prerequisite":
            stage["reason"] = "interrupted, retry required"
            changed = True
    if changed:
        write_json(folder / "manifest.json", data)


def summary(folder, row, width):
    manifest = verify_manifest(folder, row)
    status = manifest["status"]
    lines = [row["id"], "SHA " + row["sha"], "Jenkins " + str(row["result"]), row["url"] or ""]
    for stage in manifest["stages"]:
        lines.append(f"{stage['id']} {stage['status']} {stage['durationMs']} ms {stage['reason']}")
    if status == "PASS":
        lines.append("SHA256 " + manifest["components"][0]["sha256"])
        if row["result"] != "SUCCESS":
            status = "BLOCKED"
    lines.append("Build " + status)
    return status, "\n".join(textwrap.fill(line, width) for line in lines)


def main():
    from .registry import Registry

    parser = argparse.ArgumentParser(description="Check archived evidence against the last known Jenkins result")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--width", type=int, choices=(80, 120), default=80)
    parser.add_argument("attempt")
    options = parser.parse_args()
    registry = Registry(Config.read(options.config, offline=True))
    row, = [item for item in registry.history() if item["id"] == options.attempt]
    status, display = summary(registry.config.state.parent / "builds" / row["id"], row, options.width)
    print(display)
    return int(status != "PASS")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, KeyError, TypeError, ValueError):
        raise SystemExit("BLOCKED: missing, inconsistent or damaged build evidence.") from None
