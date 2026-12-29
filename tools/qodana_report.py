"""Convert independently reviewed local Qodana and IDE evidence for diagnostics."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import tempfile
from xml.etree import ElementTree

from ci import review
from ci.review import PROFILE
from tools import diagnostics
from tools.diagnostics import fields, require
from tools.inspection_inputs import FINDING, decode, digest, private_file

LEVELS = {"WEAK WARNING": "weak", "WEAK_WARNING": "weak", "WARNING": "warning", "ERROR": "error"}
IDENTITY = {"version", "control", "origin", "reference", "inputs", "dependencies", "command",
            "tools", "profile", "environment", "scope"}
INVALID = (OSError, ValueError, LookupError, TypeError, AttributeError, RecursionError)
SCOPE = "all-project-sources"


def tool_versions(sources):
    """Encode the tool inventory in the normalized report format."""
    require(isinstance(sources, list))
    versions = [fields(source, ("kind", "engine", "version")) for source in sources]
    require(any(kind == "qodana" for kind, _, _ in versions))
    require(all(kind == "qodana" or (kind, engine) == ("ide", "jetbrains")
                for kind, engine, _ in versions))
    return json.dumps(sorted(versions))


def reusable(proof, identity, report, *, files=None, sources=None):
    """Check a previously validated report against a fresh index request."""
    try:
        require(set(identity) == IDENTITY and type(identity["version"]) is int and identity["version"] == 1)
        require(identity["control"] == "static-analysis" and identity["origin"] == "index")
        require(re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", identity["reference"]))
        for key in IDENTITY - {"version", "control", "origin", "reference"}:
            require(re.fullmatch("[a-f0-9]{64}", identity[key]))
        require(type(proof["version"]) is int and proof["complete"] is True)
        require(proof == dict(identity, complete=True, status="pass", report=digest(report)))
        data = decode(report)
        expected = dict(revision=identity["reference"], fingerprint=identity["inputs"],
                        tool="jetbrains", profile=identity["profile"])
        require(isinstance(files, dict) and diagnostics.fingerprint(files) == identity["inputs"])
        paths = diagnostics.coverage(files, "jetbrains")
        versions = tool_versions(sources)
        require(digest(versions.encode()) == identity["tools"])
        review.normalized(data, dict(expected, scope=SCOPE, covered=paths, version=versions,
                                     command=None, durationMs=None, complete=None, findings=None), {})
        require(identity["command"] == digest(data["command"].encode()))
        return True
    except INVALID:
        return False


def matrix(entries):
    """Expand a reviewed inventory of required inspections per Git path."""
    require(isinstance(entries, dict))
    pairs = set()
    for path, rules in entries.items():
        require(isinstance(rules, list) and rules and len(rules) == len(set(rules)))
        for rule in rules:
            require(isinstance(rule, str) and rule.strip())
            pairs.add((path, rule))
    return pairs


def occurrence(result):
    require(result.get("kind", "fail") == "fail" and not result.get("suppressions"))
    require("baselineState" not in result)
    rule, = fields(result, ("ruleId",))
    native, = fields(result["properties"], ("ideaSeverity",))
    severity = LEVELS[native]
    require(result["level"] == ("note" if severity == "weak" else severity))
    location, = result["locations"]
    artifact = location["physicalLocation"]["artifactLocation"]
    require(artifact.get("uriBaseId", "SRCROOT") == "SRCROOT")
    path, = fields(artifact, ("uri",))
    symbol, = fields(location["logicalLocations"][-1], ("fullyQualifiedName",))
    context = result["partialFingerprints"]["equalIndicator/v1"]
    require(re.fullmatch("[a-f0-9]{64}", context))
    return dict(path=path, rule=rule, symbol=digest(symbol.encode()), context=context, severity=severity)


def check_summary(run):
    """Reconcile the unfiltered Qodana counters before dropping native metadata."""
    properties = run["properties"]
    require(properties["baselineSource"] == "NONE")
    summary = properties["qodanaNewResultSummary"]
    require(isinstance(summary, dict) and all(type(value) is int for value in summary.values()))
    results = run["results"]
    require(isinstance(results, list) and summary["total"] == len(results))
    counts = Counter(result["properties"]["qodanaSeverity"].lower() for result in results)
    require("total" not in counts and dict(counts, total=len(results)) == summary)


def check_coverage(run, covered):
    """Reject contradictions to the independently reviewed file and rule inventory."""
    tool = run["tool"]
    active = {rule["id"] for component in [tool["driver"], *tool.get("extensions", [])]
              for rule in component["rules"] if rule.get("defaultConfiguration", {}).get("enabled") is True}
    require(all(rule in active for _, rule in covered))
    # Qodana may omit artifacts. An explicit target list must include every claimed file.
    if "artifacts" in run:
        targets = {item["location"]["uri"] for item in run["artifacts"]
                   if "analysisTarget" in item.get("roles", [])
                   and item["location"].get("uriBaseId", "SRCROOT") == "SRCROOT"}
        require(all(path in targets for path, _ in covered))


def checked_run(data):
    require(data["version"] == "2.1.0" and isinstance(data["runs"], list))
    run, = data["runs"]
    require(not run.get("externalPropertyFileReferences") and not data.get("inlineExternalProperties"))
    require("baselineGuid" not in run)
    require(run["properties"]["configProfile"] == "path")
    require(not data.get("properties", {}).get("qodana.sanity.results"))
    require(not run["properties"].get("qodana.sanity.results"))
    invocation, = run["invocations"]
    require(type(invocation["exitCode"]) is int and invocation["exitCode"] == 0)
    require(invocation["executionSuccessful"] is True and not invocation.get("toolExecutionNotifications"))
    require(not invocation.get("toolConfigurationNotifications"))
    # The catalog only describes defaults. Do not infer the effective rules after overrides.
    require(invocation.get("ruleConfigurationOverrides", []) == [])
    check_summary(run)
    return run


def sarif(data, source, covered):
    run = checked_run(data)
    driver = run["tool"]["driver"]
    require(driver["name"] == source["engine"] and driver["version"] == source["version"])
    check_coverage(run, covered)
    return [occurrence(result) for result in run["results"]]


def witness_positions(native, findings):
    """Bind the normalized rows to their original, independently checked SARIF results."""
    positions = {}
    try:
        run = checked_run(native)
        require(run.get("columnKind", "utf16CodeUnits") == "utf16CodeUnits")
        for result, finding in zip(run["results"], findings, strict=True):
            require(occurrence(result) == finding)
            region = result["locations"][0]["physicalLocation"]["region"]
            line, column = region["startLine"], region["startColumn"]
            require(type(line) is int and line > 0 and type(column) is int and column > 0)
            key = finding["path"], finding["rule"], line, column
            require(key not in positions)
            positions[key] = finding["severity"]
    except INVALID as exc:
        raise ValueError("Invalid SARIF witness") from exc
    return positions


def xml_coordinate(problem, tag):
    element, = problem.findall(tag)
    require(len(element) == 0 and re.fullmatch("[0-9]+", element.text or ""))
    return int(element.text)


def check_ide_witness(exports, findings, *, native, path, exit_code, log):
    """Compare positive IDE and SARIF witnesses by rule, severity and start position."""
    require(type(exit_code) is int and exit_code == 0)
    require(isinstance(path, str) and ":" not in path and "\\" not in path)
    require(all(part not in ("", ".", "..") for part in path.split("/")))
    require(isinstance(log, str))
    lines = [line for line in log.splitlines() if line.strip()]
    require(lines and lines[-1] == "Done." and lines.count("Done.") == 1)
    profiles = [line for line in lines if line.startswith("Inspecting with ")]
    require(profiles == ["Inspecting with the 'Project Default' profile"])
    require(not re.search(r"\b(?:failed|failure|errors?|fatal|cancelled|canceled|aborted|skipped|not found)\b|Exception\b"
                          r"|\b(?:timed?[- ]?out|incomplete|not complet(?:e|ed)|interrupted|terminated|stopped)\b"
                          r"|(?:sdk|jdk).*(?:invalid|missing|misconfigured|not (?:(?:a )?valid|configured|set|defined))"
                          r"|\b(?:invalid|missing|misconfigured|unknown|no)\b.*(?:sdk|jdk)", log, re.I))

    require(isinstance(exports, dict) and isinstance(findings, list) and findings)
    expected = witness_positions(native, findings)
    observed = {}
    for name, raw in exports.items():
        if name == ".descriptions.xml":
            continue
        require(name.endswith(".xml") and isinstance(raw, bytes))
        try:
            root = ElementTree.fromstring(raw)
        except ElementTree.ParseError as exc:
            raise ValueError("Invalid IDE witness XML") from exc
        require(root.tag == "problems")
        for problem in root:
            require(problem.tag == "problem")
            file, = problem.findall("file")
            require(len(file) == 0 and file.text == f"file://$PROJECT_DIR$/{path}")
            classification, = problem.findall("problem_class")
            rule = classification.get("id")
            severity = classification.get("severity")
            require(rule and rule.strip() and severity in LEVELS)
            line = xml_coordinate(problem, "line")
            require(line > 0)
            # IntelliJ offsets start at zero, SARIF columns at one.
            key = path, rule, line, xml_coordinate(problem, "offset") + 1
            require(key not in observed)
            observed[key] = LEVELS[severity]
    require(observed == expected)
    return len(observed)


def read_source(folder, source, covered, expected):
    kind, engine, version, name, command = fields(source, ("kind", "engine", "version", "file", "command"))
    require(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\.json", name))
    require(source["complete"] is True and type(source["exitCode"]) is int and source["exitCode"] == 0)
    require(type(source["durationMs"]) is int and source["durationMs"] > 0)
    raw = private_file(folder / name).read_bytes()
    require(digest(raw) == source["sha256"])
    data = decode(raw)
    if kind == "qodana":
        rows = sarif(data, source, covered)
    else:
        require(kind == "ide" and engine == "jetbrains")
        paths = {path for path, _ in covered}
        review.normalized(data, dict(expected, tool=engine, version=version, scope=SCOPE, covered=sorted(paths),
                                     command=command, durationMs=source["durationMs"], complete=True, findings=None), {})
        rows = [dict(zip(FINDING, fields(row, FINDING), strict=True)) for row in data["findings"]]
    require(all((row["path"], row["rule"]) in covered for row in rows))
    return rows


def normalize(manifest, approved, files, expected):
    """Require a private inventory approved independently for this exact snapshot."""
    require(not manifest.resolve().is_relative_to(Path.cwd().resolve()))
    raw = private_file(manifest).read_bytes()
    require(digest(raw) == approved)
    plan = decode(raw)
    profile = digest(Path(PROFILE).read_bytes().replace(b"\r\n", b"\n"))
    require(plan["profile"] == profile and plan["complete"] is True)
    require(all(plan[key] == expected[key] for key in ("revision", "fingerprint")))
    paths = diagnostics.coverage(files, "jetbrains")
    required = matrix(plan["required"])
    gaps = matrix(plan["ideRequired"])
    require(required and sorted(plan["required"]) == paths and gaps <= required)
    versions = tool_versions(plan["sources"])
    seen, findings = set(), []
    duration = 0
    for source in plan["sources"]:
        covered = matrix(source["covered"])
        require(covered and covered <= required and not seen & covered)
        if source["kind"] == "qodana":
            require(not gaps & covered)
        findings.extend(read_source(manifest.parent, source, covered, dict(expected, profile=profile)))
        duration += source["durationMs"]
        seen.update(covered)
    require(seen == required)
    commands = json.dumps(sorted(source["command"] for source in plan["sources"]))
    return dict(expected, tool="jetbrains", version=versions, profile=profile,
                scope=SCOPE, command=commands, complete=True, durationMs=duration, covered=paths, findings=findings)


def write_report(path, report):
    """Publish without replacement and return whether temporary cleanup succeeded."""
    stream = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    temporary = Path(stream.name)
    cleaned = True
    try:
        with stream:
            json.dump(report, stream, sort_keys=True)
        path.hardlink_to(temporary)
    finally:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            cleaned = False
    return cleaned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--combined", action="store_true")
    parser.add_argument("--side", required=True, choices=("reference", "candidate"))
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--approved", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(not args.output.resolve().is_relative_to(Path.cwd().resolve()))
        snapshot, old, new = diagnostics.snapshot(args.target, args.combined)
        files = old if args.side == "reference" else new
        report = normalize(args.manifest, args.approved, files, snapshot[args.side])
        message = {"status": "converted", "occurrences": len(report["findings"])}
        if not write_report(args.output, report):
            message["warning"] = "temporary-cleanup-failed"
        print(json.dumps(message))
        return 0
    except (*INVALID, subprocess.SubprocessError):
        print(json.dumps({"status": "pending", "action": "recollect-or-review"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
