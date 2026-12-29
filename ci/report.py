"""Build a bounded read-only projection of #027 results for Jenkins."""

from collections import Counter
from functools import lru_cache
import ast
import hashlib
import io
import json
import math
import re
import subprocess
import tarfile
import xml.etree.ElementTree as ET

from . import python_checks
from .evidence import public_reason, stage_definition
from .runner import browser, prepare

MAX_BYTES = 512 * 1024
OUTCOMES = ("passed", "failures", "errors", "skipped")
OUTCOME_PRIORITY = {"skipped": 0, "passed": 1, "failures": 2, "errors": 3}
TITLES = {hashlib.sha256(title.encode()).hexdigest(): title
          for titles in browser.TITLES.values() for title in titles}


def fingerprint(value):
    return hashlib.sha256(value.encode()).hexdigest()


@lru_cache(maxsize=1)
def approved_names():
    """Never trust a candidate-supplied test title, even when it resembles an identifier."""
    names = set()
    try:
        with tarfile.open(fileobj=io.BytesIO(prepare.source())) as archive:
            for file in archive:
                if not file.isfile() or file.size > 1024 * 1024:
                    continue
                java = "src/test/java/" in file.name and file.name.endswith(".java")
                web = file.name.startswith("web/tests/") and ".test." in file.name
                if not java and not web:
                    continue
                body = archive.extractfile(file).read().decode(errors="replace")
                if java:
                    names.add(file.name.split("src/test/java/")[1][:-5].replace("/", "."))
                    names.update(re.findall(r"\bvoid\s+(\w+\(\))", body))
                else:
                    names.add(file.name[4:])
                    names.update(re.findall(r"""\b(?:it|test)\(['"]([^'"\n]{1,160})['"]""", body))
    except (OSError, tarfile.TarError, subprocess.SubprocessError):
        pass
    return names


def label(name):
    if name in approved_names() and re.fullmatch(r"[\w ./()':,-]{1,160}", name):
        return name
    return "redacted-" + fingerprint(name)[:16]


def duration(element):
    value = float(element.get("time", "0"))
    if not math.isfinite(value) or not 0 <= value <= 86400:
        raise ValueError("Invalid duration")
    return round(value * 1000)


def empty_suite(module, name):
    return dict(module=module, name=name, durationMs=0, diagnostics=[], **dict.fromkeys(OUTCOMES, 0))


def diagnostic(case, error):
    body = (error.get("message", "") + "\n" + (error.text or ""))[:8192]
    kind = next((name for name in ("AssertionFailedError", "AssertionError", "TimeoutException", "TypeError",
                                   "NullPointerException", "IllegalStateException", "ReferenceError")
                 if name in body or name in error.get("type", "")), error.tag)
    message = re.search(r"expected: <(true|false|null)> but was: <(true|false|null)>", body)
    lines = re.findall(r"\.(?:java|[jt]sx?):([0-9]{1,6})\b", body)[:8]
    return dict(test=label(case.attrib["name"]), message=kind + (" " + message[0] if message else " (redacted)"),
                trace=" > ".join("line " + line for line in lines) or "trace unavailable or redacted")


class TestTree(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError("Document type declarations are not allowed")


def retain_worst(selected, key, outcome, details):
    if key not in selected or OUTCOME_PRIORITY[outcome] > OUTCOME_PRIORITY[selected[key][0]]:
        selected[key] = outcome, details


def junit(module, content):
    if len(content) > 4 * 1024 * 1024 or "\x00" in content:
        raise ValueError("Unsafe XML")
    root = ET.fromstring(content, parser=ET.XMLParser(target=TestTree()))
    if root.tag not in ("testsuite", "testsuites"):
        raise ValueError("Unknown format")
    for suite in root.iter("testsuite"):
        cases = suite.findall("testcase")
        if not cases and suite.find("testsuite") is not None:
            continue
        result = empty_suite(module, label(suite.attrib["name"]))
        result["durationMs"] = duration(suite) if "time" in suite.attrib else None
        selected = {}
        for case in cases:
            key = (case.get("classname"), case.attrib["name"])
            failures = [child for child in case if child.tag in ("failure", "error", "skipped")]
            if len(failures) > 1:
                raise ValueError("Multiple outcomes")
            error = failures[0] if failures else None
            outcome = "passed"
            if error is not None:
                outcome = {"failure": "failures", "error": "errors", "skipped": "skipped"}[error.tag]
            if key in selected:
                result["incomplete"] = True
            details = diagnostic(case, error) if outcome in ("failures", "errors") else None
            retain_worst(selected, key, outcome, details)
        counts = Counter(outcome for outcome, _ in selected.values())
        if not cases or int(suite.get("tests", len(cases))) != len(cases) or any(
                int(suite.get(key, counts[key])) != counts[key] for key in OUTCOMES[1:]):
            raise ValueError("Inconsistent totals")
        yield result, selected


def parse_documents(stage, data, expected):
    suites = {}
    incomplete = data["incomplete"] is not False
    for module, content in data["documents"]:
        if module not in (":", ":foundation", ":gateway", ":infrastructure", ":workspace", ":legacy-actions", "web"):
            module = "module-" + fingerprint(module)[:16]
        if (stage == "web") != (module == "web"):
            incomplete = True
            continue
        try:
            for suite, cases in junit(module, content):
                key = module, suite["name"]
                if key in suites:
                    incomplete = True
                    previous, selected = suites[key]
                    if previous["durationMs"] != suite["durationMs"]:
                        previous["durationMs"] = None
                    for identity, (outcome, details) in cases.items():
                        retain_worst(selected, identity, outcome, details)
                    continue
                if len(suites) >= 512:
                    incomplete = True
                    continue
                suites[key] = suite, cases
                if suite.get("incomplete") or suite["durationMs"] is None:
                    incomplete = True
        except (ET.ParseError, KeyError, ValueError, OverflowError):
            incomplete = True
    rows = []
    for suite, selected in suites.values():
        for outcome, details in selected.values():
            suite[outcome] += 1
            if details is not None:
                suite["diagnostics"].append(details)
        rows.append(suite)
    total = sum(row[field] for row in rows for field in OUTCOMES)
    coverage = data.get("coverage")
    percent = None
    if (isinstance(coverage, list) and len(coverage) == 2 and all(browser.counter(n) for n in coverage)
            and 0 <= coverage[0] <= coverage[1] and coverage[1]):
        percent = round(100 * coverage[0] / coverage[1], 2)
    return dict(suites=rows, coverage=percent,
                incomplete=incomplete or not total or (expected is not None and total != expected))


def collect(stage, runner, guard, bounded, details):
    if stage not in ("java", "web"):
        return {}
    script = (prepare.ROOT / "collect.cjs").read_text(encoding="utf-8")
    code, raw = bounded(runner, ["node", "--max-old-space-size=256", "-e", script, stage],
                        12 * 1024 * 1024, guard, binary=True)
    if code:
        return {}
    expected = details.get("junit", {}).get("tests")
    if stage == "web":
        expected = next((int(item.split()[1]) for item in details.get("checks", [])
                         if re.fullmatch(r"Tests \d+ passed", item)), None)
    return parse_documents(stage, json.loads(raw), expected)


def e2e(results):
    browser.validate_report(results)
    suites = {}
    seen = set()
    incomplete = False
    for item in results["cases"]:
        key = item["id"]
        if key in seen or browser.EXPECTED.get(key, (None,))[0] != item["suite"]:
            incomplete = True
            continue
        seen.add(key)
        suite = suites.setdefault(item["suite"], empty_suite("E2E", item["suite"]))
        suite["durationMs"] += item["durationMs"]
        outcome = {"passed": "passed", "skipped": "skipped", "failed": "failures"}.get(item["status"], "errors")
        suite[outcome] += 1
        if outcome in ("errors", "failures"):
            suite["diagnostics"].append(dict(test=TITLES[key], message=item["assertion"] or item["status"],
                                              trace=f"line {item['line']} > {item['trace']}"))
    return dict(suites=list(suites.values()), incomplete=incomplete or seen != TITLES.keys())


@lru_cache(maxsize=1)
def approved_python_tests():
    """Resolve unittest IDs from reviewed source without importing candidate modules."""
    names = {}
    try:
        with tarfile.open(fileobj=io.BytesIO(prepare.source())) as archive:
            for file in archive:
                if not file.isfile() or file.size > 1024 * 1024:
                    continue
                for suite, directory in python_checks.SUITES.items():
                    module = file.name.removeprefix(directory + "/")
                    if module == file.name or not re.fullmatch(r"test\w*[.]py", module):
                        continue
                    for cls in ast.parse(archive.extractfile(file).read()).body:
                        if not isinstance(cls, ast.ClassDef):
                            continue
                        for method in cls.body:
                            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                name = f"{module[:-3]}.{cls.name}.{method.name}"
                                if method.name.startswith("test") and re.fullmatch(r"[a-zA-Z0-9_.]{1,160}", name):
                                    names[suite, fingerprint(name)] = name
    except (OSError, tarfile.TarError, subprocess.SubprocessError, SyntaxError):
        pass
    return names


def python_diagnostics(suite, raw):
    remaining = {"failure": suite["failures"], "error": suite["errors"]}
    rows = raw.splitlines()
    complete = len(rows) <= 256
    for row in rows[:256]:
        if not re.fullmatch(rb"(failure|error) [0-9a-f]{64} [A-Za-z]{1,48}( [1-9][0-9]{0,5}){0,8}", row):
            complete = False
            continue
        outcome, identity, kind, *lines = row.decode("ascii").split()
        if not remaining[outcome]:
            complete = False
            continue
        remaining[outcome] -= 1
        test = approved_python_tests().get((suite["name"], identity))
        if not test:
            test = "redacted-" + fingerprint(identity)[:16]
        if kind not in python_checks.EXCEPTIONS:
            kind = "Exception"
        trace = " > ".join("line " + line for line in lines)
        if not trace:
            complete = False
        suite["diagnostics"].append(dict(test=test, message=f"{outcome}: {kind} (redacted)",
                                         trace=trace or "trace unavailable or redacted"))
    return complete and not any(remaining.values())


def projection(request, manifest, status, duration_ms, reason, details, observations, image):
    stage = request.stage
    profile = [manifest["tools"], manifest["targetRef"], manifest["mode"], image,
               browser.profile_hash(browser.scripts()) if image else None]
    result = dict(version=1, job=request.job, build=request.build, attempt=request.attempt, step=request.step,
                  ref=manifest["ref"], requestedSha=manifest["requestedSha"], testedSha=manifest["testedSha"],
                  parent=manifest["parent"], targetSha=manifest["targetSha"], profile=fingerprint(json.dumps(profile)),
                  status=status, durationMs=duration_ms, reason=public_reason(dict(reason=reason)),
                  command=stage_definition(stage)["command"], suites=[], incomplete=False)
    if stage in ("java", "web"):
        result.update(observations or dict(incomplete=True))
    elif stage == "quick":
        notices = details.get("notices", {})
        warnings = notices.get("staticWarnings")
        result["staticWarnings"] = warnings if status == "PASS" or warnings else None
        for name in python_checks.SUITES:
            values = details.get("python", {}).get(name)
            if not values:
                result["incomplete"] = True
                continue
            suite = empty_suite("Python", name)
            suite.update({key: values[key] for key in (*OUTCOMES[1:], "durationMs")})
            # testsRun counts methods, while failures and errors may count several subtests each.
            if values["exitCode"] or any(values[key] for key in python_checks.COUNTERS[2:]):
                passed = getattr(details["python"], "passed", {}).get(name)
                if type(passed) is not int or not 0 <= passed <= values["tests"]:
                    result["incomplete"] = True
                else:
                    suite["passed"] = passed
            else:
                suite["passed"] = values["tests"]
            if values["tests"] != values["collected"] or values["unexpectedSuccesses"] or values["expectedFailures"]:
                result["incomplete"] = True
            diagnostics = getattr(details["python"], "diagnostics", {})
            if not python_diagnostics(suite, diagnostics.get(name, b"")):
                result["incomplete"] = True
            result["suites"].append(suite)
    elif stage == "package" and image and (not manifest["targetSha"] or manifest["mode"] != "source"):
        result["command"] += " && " + " ".join(browser.COMMAND)
        result.update(e2e(details["browser"]["results"]) if "browser" in details else dict(incomplete=True))
    elif stage == "build" and details.get("junit"):
        result["javaVerification"] = details["junit"]["tests"]
    data = json.dumps(result, allow_nan=False).encode()
    if len(data) > MAX_BYTES:
        result.update(suites=[], incomplete=True)
        data = json.dumps(result, allow_nan=False).encode()
    return data
