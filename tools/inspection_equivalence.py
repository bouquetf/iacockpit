"""Prepare or verify a separately reviewed pair of JetBrains inspection reports."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

from ci import review
from tools import diagnostics
from tools.diagnostics import require
from tools.inspection_inputs import SIDES, collect, decode, digest, private_file


def encode(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False).encode() + b"\n"


def outside_worktree(path):
    require(not path.is_symlink() and not path.is_junction())
    resolved = path.resolve()
    require(not resolved.is_relative_to(Path.cwd().resolve()))
    return resolved


def check_decision(decision, draft):
    # Only the reviewer's reasons and agreed severity mappings can vary.
    for side in SIDES:
        inventory = draft["sides"][side]
        require(not inventory["missing"] and inventory["pieces"])
        for name, piece in inventory["pieces"].items():
            require(piece["complete"] is True)
            reason, = diagnostics.fields(decision["reasons"][side], (name,))
            draft["reasons"][side][name] = reason
    for native, mapping in draft["levels"].items():
        level, reason = diagnostics.fields(decision["levels"][native], ("severity", "reason"))
        require(level in diagnostics.LEVELS)
        mapping.update(severity=level, reason=reason)
    require(encode(decision) == encode(draft))


def normalize(expected, pieces, findings, levels):
    versions = {piece["version"] for piece in pieces.values()}
    require(len(versions) == 1)
    commands = {name: piece["command"] for name, piece in pieces.items()}
    duration = sum(piece["durationMs"] for piece in pieces.values())
    rows = [dict(row, severity=levels[row["severity"]]["severity"])
            if row["severity"] in levels else row for row in findings]
    return dict(expected, version=versions.pop(), command=json.dumps(commands, sort_keys=True),
                durationMs=duration, complete=True, findings=rows)


def classify(reports, spec, old, new, moves):
    metadata, before = review.normalized(reports["reference"], spec["reference"]["jetbrains"], moves)
    other, after = review.normalized(reports["candidate"], spec["candidate"]["jetbrains"], {})
    require(metadata == other)
    diagnostics.check_unresolved_moves(before, after, old, new, moves)
    return diagnostics.classify(before, after)


def compare(draft, findings, spec, old, new):
    reports = {}
    for side in SIDES:
        expected = spec[side]["jetbrains"]
        reports[side] = normalize(expected, draft["sides"][side]["pieces"], findings[side], draft["levels"])
    old = diagnostics.scoped_files(old, spec["reference"]["jetbrains"]["covered"])
    new = diagnostics.scoped_files(new, spec["candidate"]["jetbrains"]["covered"])
    moves = diagnostics.renames(draft["snapshot"]["reference"]["revision"], old, new)
    result = classify(reports, spec, old, new, moves)
    ci_moves = review.moves(old, new)
    if moves != ci_moves:
        # Matching totals can hide different diagnostic identities after an edited move.
        require(result == classify(reports, spec, old, new, ci_moves))
    counts = {name: len(rows) for name, rows in result.items()}
    return reports, counts


def publish(output, reports, receipt):
    require(not output.exists())
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        folder = Path(temp)
        for side, report in reports.items():
            (folder / (side + ".json")).write_bytes(encode(report))
        (folder / "receipt.json").write_bytes(encode(receipt))
        folder.rename(output)


def run(args):
    directory = outside_worktree(args.directory)
    if args.action == "verify":
        require(args.approved and re.fullmatch(r"[a-f0-9]{64}", args.approved) and args.output)
        output = outside_worktree(args.output)
        require(not output.is_relative_to(directory))
        raw = private_file(directory / "decision.json").read_bytes()
        require(digest(raw) == args.approved)
        decision = decode(raw)
    else:
        require(args.approved is None and args.output is None)
        require(not (directory / "decision.json").exists())
    snapshot, old, new = diagnostics.snapshot(args.target, args.combined)
    draft, findings, spec = collect(directory, snapshot, old, new)
    duplicates = {side: sum(count - 1 for count in draft["sides"][side]["duplicates"].values())
                  for side in SIDES}
    if args.action == "prepare":
        require(snapshot == diagnostics.snapshot(args.target, args.combined)[0])
        directory.mkdir(exist_ok=True)
        for side in SIDES:
            (directory / side).mkdir(exist_ok=True)
        with (directory / "decision.json").open("xb") as stream:
            stream.write(encode(draft))
        missing = {side: len(draft["sides"][side]["missing"]) for side in SIDES}
        incomplete = {side: sum(len(piece["covered"]) for piece in draft["sides"][side]["pieces"].values()
                                if not piece["complete"]) for side in SIDES}
        return 0, dict(status="draft", missing=missing, incomplete=incomplete, duplicates=duplicates)

    check_decision(decision, draft)
    reports, counts = compare(draft, findings, spec, old, new)
    require(snapshot == diagnostics.snapshot(args.target, args.combined)[0])
    blocked = bool(counts["new"] or counts["worsened"])
    receipt = dict(status="regression" if blocked else "pass", decisionSha256=args.approved,
                   reports={side: digest(encode(report)) for side, report in reports.items()},
                   counts=counts, duplicates=duplicates)
    publish(output, reports, receipt)
    return int(blocked), receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "verify"))
    parser.add_argument("--target", required=True)
    parser.add_argument("--combined", action="store_true")
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--approved")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        code, result = run(args)
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError):
        code, result = 2, dict(status="pending", action="recollect-or-review")
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
