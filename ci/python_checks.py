"""Run unittest discovery in the disposable Python container and validate its counters."""

import re
import time

IMAGE = "python:3.13.7-trixie@sha256:a7f3b1fe09b0845ef2e7b675ea3539062dc286bdc82d17da0caae58b03b67543"
VERSION = "3.13.7"
SUITES = {"tools": "tools", "loop": ".agents/skills/story-loop-fr/scripts"}
COUNTERS = ("collected", "tests", "failures", "errors", "skipped", "expectedFailures", "unexpectedSuccesses")

EXCEPTIONS = ("AssertionError", "ValueError", "TypeError", "KeyError", "IndexError", "RuntimeError",
              "ImportError", "AttributeError", "FileNotFoundError", "TimeoutError", "ZeroDivisionError")

# Import the standard library before adding the candidate suite to sys.path.
DISCOVER = r"""
import builtins
import hashlib
import os
import sys
import unittest

os.chdir("/tmp/src")
report = os.fdopen(os.dup(1), "w")
with open(os.devnull, "w") as sink:
    os.dup2(sink.fileno(), 1)

diagnostics = sys.argv[1] == "--diagnostics"
if diagnostics:
    sys.argv.pop(1)
allowed = [(getattr(builtins, name), name) for name in %r]


class ReportResult(unittest.TestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1

    def _exc_info_to_string(self, err, test):
        # unittest calls this hook for failures, errors and failed subtests.
        # Never inspect formatted exceptions, source lines or candidate messages.
        exc_type, _, tb = err
        kind = next((name for cls, name in allowed if exc_type is cls), "Exception")
        lines = []
        while tb:
            if "__unittest" not in tb.tb_frame.f_globals and 0 < tb.tb_lineno <= 999999:
                lines = lines[-7:] + [tb.tb_lineno]
            tb = tb.tb_next
        return " ".join(map(str, [kind, *lines]))


suite = unittest.TestLoader().discover(sys.argv[1])
collected = suite.countTestCases()
result = ReportResult()
suite.run(result)
print(collected, result.testsRun, len(result.failures), len(result.errors),
      len(result.skipped), len(result.expectedFailures), len(result.unexpectedSuccesses), file=report, flush=True)
success = (result.wasSuccessful() and collected and collected == result.testsRun
           and not result.skipped and not result.expectedFailures)
if diagnostics and not success:
    print("passed", result.passed, file=report)
    for outcome, cases in (("failure", result.failures), ("error", result.errors)):
        for test, trace in cases[:128]:
            try:
                identity = hashlib.sha256(test.id().encode()).hexdigest()
                print(outcome, identity, trace, file=report)
            except Exception:
                continue
sys.exit(0 if success else 1)
""" % (EXCEPTIONS,)


def complete(proof, duration=None):
    if not isinstance(proof, dict) or set(proof) != {"version", "image", "git", *SUITES}:
        return False
    if (proof["version"] != VERSION or proof["image"] != IMAGE or not isinstance(proof["git"], str)
            or not re.fullmatch(r"[0-9]+[.][0-9]+[.][0-9]+", proof["git"])):
        return False
    elapsed = 0
    for name in SUITES:
        row = proof[name]
        if (not isinstance(row, dict) or set(row) != {*COUNTERS, "durationMs", "exitCode"}
                or any(type(value) is not int or value < 0 for value in row.values())
                or not row["tests"] or row["tests"] != row["collected"] or row["exitCode"]
                or any(row[key] for key in COUNTERS[2:])):
            return False
        elapsed += row["durationMs"]
    return duration is None or elapsed <= duration


class PythonProof(dict):
    """Only the counter mapping is serialized to #027. Diagnostics live for this attempt only."""

    def __init__(self, **metadata):
        super().__init__(metadata)
        self.diagnostics = {}
        self.passed = {}


def collect(container, guard, bounded):
    def execute(*args, limit=1024):
        guard()
        return bounded(container, args, limit, guard, binary=True)

    code, version = execute("python", "-I", "-B", "--version")
    if code or version.strip() != ("Python " + VERSION).encode():
        raise ValueError("Unexpected Python version")
    code, git = execute("git", "--version")
    match = re.fullmatch(rb"git version ([0-9]+[.][0-9]+[.][0-9]+)\s*", git)
    if code or not match:
        raise ValueError("Unexpected Git version")
    proof = PythonProof(version=VERSION, image=IMAGE, git=match[1].decode())
    for name, path in SUITES.items():
        started = time.monotonic()
        code, output = execute("python", "-I", "-B", "-c", DISCOVER, "--diagnostics", path, limit=64 * 1024)
        elapsed = int(1000 * (time.monotonic() - started))
        if code:
            output, _, raw = output.partition(b"\n")
            header, _, rows = raw.partition(b"\n")
            match = re.fullmatch(rb"passed ([0-9]{1,9})\r?", header)
            if match:
                proof.passed[name] = int(match[1])
            proof.diagnostics[name] = rows if match else raw
        fields = output.split()
        if (len(output) > 1024 or len(fields) != len(COUNTERS)
                or not all(re.fullmatch(rb"[0-9]{1,9}", field) for field in fields)):
            raise ValueError("Missing Python counters")
        proof[name] = dict(zip(COUNTERS, map(int, fields), strict=True), durationMs=elapsed, exitCode=code)
    return proof
