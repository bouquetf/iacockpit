"""Summarize regressions-v1 comparisons. No local result authorizes promotion."""

import argparse
import contextlib
import json
import platform
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from typing import NotRequired, TypedDict

if __package__:
    from tools import diagnostics, validation_evidence
    from tools.validation_metrics import digest
else:
    import diagnostics
    import validation_evidence
    from validation_metrics import digest

encode = validation_evidence.encode
ROOT = Path("build/validation/comparisons")
UNAVAILABLE = (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError)


class Counts(TypedDict):
    calls: int
    reused: int
    pending: int
    required: int
    tokens: int | None
    duration_ns: NotRequired[int]


class Summary(TypedDict):
    version: int
    verdict: str
    action: str
    promotion: bool
    full: bool
    counts: Counts
    reports: list[str]
    regressions: list[dict]
    waiting: NotRequired[str]


class FrozenReport:
    """Let the original diagnostics reader validate exactly the bytes in the key."""

    def __init__(self, path):
        self.path = str(path.resolve())
        try:
            self.data = path.read_bytes()
        except OSError:
            self.data = None

    def read_text(self, encoding):
        if self.data is None:
            raise OSError("Report unavailable")
        return self.data.decode(encoding)


def compare(reports, snapshot, old, new, moves, full, counts):
    left, right = reports
    metadata, before = diagnostics.report(left, snapshot["reference"], old, moves)
    other, after = diagnostics.report(right, snapshot["candidate"], new, {})
    diagnostics.require(metadata == other)
    diagnostics.check_unresolved_moves(before, after, old, new, moves)
    tool, version, profile, scope = metadata
    if not diagnostics.__file__ or not validation_evidence.__file__:
        raise ValueError("Missing validation dependency")
    request = validation_evidence.Request.snapshot(
        control="diagnostics", origin="worktree", reference=snapshot["reference"]["revision"],
        inputs={"reference": left.data, "candidate": right.data, "snapshot": encode(snapshot)},
        dependencies={"moves": encode(moves), "comparison": Path(diagnostics.__file__).read_bytes(),
                      "adapter": Path(__file__).read_bytes(),
                      "store": Path(validation_evidence.__file__).read_bytes()},
        command=b"diagnostics.classify", tools=encode([tool, version, sys.version, sys.executable]),
        environment=encode([platform.platform(), platform.machine()]),
        profile=profile.encode(), scope=scope.encode(),
    )
    store = validation_evidence.EvidenceStore(ROOT / "cache", reference=request.key["reference"])
    identity = digest(encode(request.key))
    # Only a complete, successful classification of this exact pair is reusable.
    success = encode(dict(control=identity, complete=True, status="pass", new=[], worsened=[]))
    if not full and store.lookup(request) == success:
        counts["reused"] += 1
        report = success
        regressions = []
    else:
        counts["calls"] += 1
        result = diagnostics.classify(before, after)
        regressions = result["new"] + result["worsened"]
        status = "regression" if regressions else "pass"
        report = encode(dict(control=identity, complete=True, status=status,
                             new=result["new"], worsened=result["worsened"]))
        if not full and not regressions:
            proof = request.proof(report)
            # Only the cache copy is optional. The linked report must be published.
            with contextlib.suppress(OSError):
                store.save(request, proof, report)
    link = ROOT / (digest(report) + ".json")
    try:
        validation_evidence.atomic_write(link, report)
    except OSError:
        return None, regressions
    return link.as_posix(), regressions


def transition(key, proof, pending):
    """Serialize claims across restarts. Never dispatch from an uncommitted claim."""
    ROOT.mkdir(parents=True, exist_ok=True)
    with contextlib.closing(sqlite3.connect(ROOT / "state.sqlite")) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS waiting (scope TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE IF NOT EXISTS consumed (proof TEXT PRIMARY KEY)")
        if pending:
            db.execute("INSERT OR IGNORE INTO waiting VALUES (?)", (key,))
            return "wait"
        waiting = db.execute("DELETE FROM waiting WHERE scope = ?", (key,)).rowcount
        if waiting:
            if db.execute("INSERT OR IGNORE INTO consumed VALUES (?)", (proof,)).rowcount:
                return "resume"
        if db.execute("SELECT 1 FROM consumed WHERE proof = ?", (proof,)).fetchone():
            return "already-processed"
        return "continue"


def freeze_reports(pairs):
    for pair in pairs:
        yield tuple(FrozenReport(path) for path in pair)


def report_token(target, reports):
    """A polling hint may only defer work, never establish success."""
    inputs = [(report.path, digest(report.data) if report.data is not None else None)
              for pair in reports for report in pair]
    return digest(encode([target, inputs]))


def save_wait(token, summary):
    """Bind the sanitized partial result to the exact input files."""
    data = encode([summary["reports"], summary["regressions"]])
    waiting = digest(token.encode() + data)
    validation_evidence.atomic_write(ROOT / "wait" / waiting, data)
    return waiting


def restore_wait(token, waiting, summary):
    """Restore only incomplete results. Never read a verdict or action from storage."""
    if not waiting or not re.fullmatch("[0-9a-f]{64}", waiting):
        return False
    try:
        data = (ROOT / "wait" / waiting).read_bytes()
    except FileNotFoundError:
        return False
    if digest(token.encode() + data) != waiting:
        return False
    reports, regressions = json.loads(data)
    required = summary["counts"]["required"]
    if not isinstance(reports, list) or not isinstance(regressions, list):
        return False
    for report in reports:
        if not re.fullmatch(re.escape(ROOT.as_posix()) + r"/[0-9a-f]{64}\.json", report):
            return False
    for item in regressions:
        if (not isinstance(item, dict) or set(item) - {"control", "id", "severity", "previous"}
                or type(item["control"]) is not int or not 0 <= item["control"] < required
                or not re.fullmatch("[0-9a-f]{64}", item["id"])
                or item["severity"] not in diagnostics.LEVELS
                or item.get("previous", item["severity"]) not in diagnostics.LEVELS):
            return False
    pending = required - len(reports)
    if pending <= 0:
        return False
    summary["counts"]["pending"] = pending
    verified = []
    for report in reports:
        path = Path(report)
        try:
            if digest(path.read_bytes()) == path.stem:
                verified.append(report)
        except OSError:
            continue
    summary.update(waiting=waiting, reports=verified, regressions=regressions,
                   action="wait" if len(verified) == len(reports) else "review",
                   verdict="regression" if regressions else "pending")
    return True


def summarize(target, pairs, *, full=False, waiting=None):
    started = time.monotonic_ns()
    counts = Counts(calls=0, reused=0, pending=0, required=len(pairs), tokens=None)
    summary = Summary(version=1, verdict="pending", action="wait", promotion=False, full=full,
                      counts=counts, reports=[], regressions=[])
    try:
        if not pairs:
            summary["action"] = "review"
            return summary
        reports = list(freeze_reports(pairs))
        token = report_token(target, reports)
        if not full and restore_wait(token, waiting, summary):
            return summary
        snapshot, old, new = diagnostics.snapshot(target, False)
        key = digest(encode([snapshot, [[report.path for report in pair] for pair in reports]]))
        moves = diagnostics.renames(snapshot["reference"]["revision"], old, new)
        publication_failed = False
        for index, pair in enumerate(reports):
            try:
                link, findings = compare(pair, snapshot, old, new, moves, full, counts)
                if link is None:
                    publication_failed = True
                    counts["pending"] += 1
                else:
                    summary["reports"].append(link)
                summary["regressions"].extend(dict(item, control=index) for item in findings)
            except UNAVAILABLE:
                counts["pending"] += 1
        if (diagnostics.snapshot(target, False)[0] != snapshot
                or token != report_token(target, freeze_reports(pairs))):
            summary["action"] = "review"
            return summary
        if summary["regressions"]:
            summary["verdict"] = "regression"
        if publication_failed:
            summary["action"] = "review"
            return summary
        incomplete = counts["pending"] > 0
        proof = digest(encode([key, summary["reports"]]))
        if full:
            summary["action"] = "wait" if incomplete else "review"
        else:
            summary["action"] = transition(key, proof, incomplete)
            if incomplete:
                summary["waiting"] = save_wait(token, summary)
        if not incomplete and not summary["regressions"]:
            summary["verdict"] = "pass"
    except (*UNAVAILABLE, sqlite3.Error):
        summary["action"] = "review"
    finally:
        counts["duration_ns"] = time.monotonic_ns() - started
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--reports", nargs=2, type=Path, action="append", required=True)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--waiting", help="Previous wait token for the same unchanged candidate")
    parser.add_argument("--policy", choices=("regressions-v1", "errors-v1"), default="regressions-v1")
    args = parser.parse_args()
    summary = summarize(args.target, args.reports, full=args.full, waiting=args.waiting)
    # Apply the decision policy after retrieval so cached observations stay policy-neutral.
    if args.policy == "errors-v1":
        summary["policy"] = args.policy
        if summary["verdict"] == "regression" and not diagnostics.blocks(summary["regressions"], args.policy):
            summary["verdict"] = "pending" if summary["counts"]["pending"] else "pass"
    print(json.dumps(summary))
    return {"pass": 0, "regression": 1, "pending": 2}[summary["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
