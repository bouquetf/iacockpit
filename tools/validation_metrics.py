"""Measure local validation phases without recording source, paths or tool output."""

import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import NotRequired, TypedDict


SYNTAX_ERROR_EXIT = 65
COMMAND = ("-I", "-B", "-c", f"""
import sys

source = sys.stdin.buffer.read()
try:
    compile(source, '<fixture>', 'exec')
except SyntaxError:
    sys.exit({SYNTAX_ERROR_EXIT})
""")
FIXED = {"stable": b"flag = True", "edited": b"value = 1"}
PHASES = {"defect": dict(FIXED, edited=b"value ="), "correction": FIXED, "replay": FIXED}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compile_source(source):
    result = subprocess.run([sys.executable, *COMMAND], input=source, capture_output=True, timeout=15)
    if result.returncode not in (0, SYNTAX_ERROR_EXIT):
        raise RuntimeError("Unexpected compiler exit code")
    return result.returncode == 0


class Measurement(TypedDict):
    version: int
    scenario: str
    pair: int
    phase: str
    python: str
    system: str
    machine: str
    command: str
    script: str
    inputs: dict[str, str]
    calls: int
    rerun: int
    reused: int
    tokens: int | None
    status: str
    results: dict[str, bool]
    sources: dict[str, str]
    duration_ns: NotRequired[int]


def full_check(control, source, run):
    del control, source  # Full validation always invokes the bound compiler.
    return run()


def measure_phase(pair, phase, check=full_check, *, clock=time.monotonic_ns, tokens=None, emit):
    """Call check(control, source, run) for each input. A skipped run means verified reuse.

    The caller may supply a phase token total. Each run counts one compiler
    invocation attempt, including failures. Durations include lookup and retries.
    """
    if type(pair) is not int or pair < 1:
        raise ValueError("Invalid pair number")
    if tokens is not None and (type(tokens) is not int or tokens < 0):
        raise ValueError("Invalid token count")
    sources = PHASES[phase]
    row = Measurement(
        version=1, scenario="local-syntax-v1", pair=pair, phase=phase,
        python=platform.python_version(), system=platform.system(), machine=platform.machine(),
        command=digest(json.dumps(COMMAND).encode()), script=digest(Path(__file__).read_bytes()),
        inputs={name: digest(source) for name, source in sources.items()},
        calls=0, rerun=0, reused=0, tokens=tokens, status="error", results={},
        sources=dict(duration_ns="monotonic_ns", calls="compiler attempts",
                     tokens="unavailable" if tokens is None else "caller",
                     rerun="controls invoking compiler", reused="controls resolved without compiler"),
    )
    started = clock()
    try:
        for name, source in sources.items():
            previous = row["calls"]

            def run():
                if row["calls"] == previous:
                    row["rerun"] += 1
                row["calls"] += 1
                return compile_source(source)

            passed = check(name, source, run)
            if type(passed) is not bool:
                raise ValueError("Expected a boolean control result")
            if row["calls"] == previous:
                row["reused"] += 1
            row["results"][name] = passed
        row["status"] = "pass" if all(row["results"].values()) else "fail"
    finally:
        row["duration_ns"] = clock() - started
        emit(row)
    return row


def benchmark(emit, make_check=lambda pair: full_check):
    """Start each cold pair with fresh control state and replay its corrected inputs warm."""
    for pair in range(1, 4):
        check = make_check(pair)
        for phase in PHASES:
            row = measure_phase(pair, phase, check, emit=emit)
            if row["results"] != {"stable": True, "edited": phase != "defect"}:
                raise RuntimeError("Unexpected validation result")


if __name__ == "__main__":
    benchmark(lambda row: print(json.dumps(row), flush=True))
