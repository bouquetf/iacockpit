"""Run unittest discovery in the disposable Python container and validate its counters."""

import re
import time

IMAGE = "python:3.13.7-trixie@sha256:a7f3b1fe09b0845ef2e7b675ea3539062dc286bdc82d17da0caae58b03b67543"
VERSION = "3.13.7"
SUITES = {"tools": "tools", "loop": ".agents/skills/story-loop-fr/scripts"}
COUNTERS = ("collected", "tests", "failures", "errors", "skipped", "expectedFailures", "unexpectedSuccesses")

# Import the standard library before adding the candidate suite to sys.path.
DISCOVER = """
import os
import sys
import unittest

os.chdir("/tmp/src")
report = os.fdopen(os.dup(1), "w")
with open(os.devnull, "w") as sink:
    os.dup2(sink.fileno(), 1)

suite = unittest.TestLoader().discover(sys.argv[1])
collected = suite.countTestCases()
result = unittest.TestResult()
suite.run(result)
print(collected, result.testsRun, len(result.failures), len(result.errors),
      len(result.skipped), len(result.expectedFailures), len(result.unexpectedSuccesses), file=report, flush=True)
sys.exit(0 if result.wasSuccessful() and collected and collected == result.testsRun
         and not result.skipped and not result.expectedFailures else 1)
"""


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


def collect(container, guard, bounded):
    def execute(*args):
        guard()
        return bounded(container, args, 1024, guard, binary=True)

    code, version = execute("python", "-I", "-B", "--version")
    if code or version.strip() != ("Python " + VERSION).encode():
        raise ValueError("Unexpected Python version")
    code, git = execute("git", "--version")
    match = re.fullmatch(rb"git version ([0-9]+[.][0-9]+[.][0-9]+)\s*", git)
    if code or not match:
        raise ValueError("Unexpected Git version")
    proof = dict(version=VERSION, image=IMAGE, git=match[1].decode())
    for name, path in SUITES.items():
        started = time.monotonic()
        code, output = execute("python", "-I", "-B", "-c", DISCOVER, path)
        elapsed = int(1000 * (time.monotonic() - started))
        fields = output.split()
        if len(fields) != len(COUNTERS) or not all(re.fullmatch(rb"[0-9]{1,9}", field) for field in fields):
            raise ValueError("Missing Python counters")
        proof[name] = dict(zip(COUNTERS, map(int, fields), strict=True), durationMs=elapsed, exitCode=code)
    return proof
