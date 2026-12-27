"""Read private, occurrence-preserving inspection exports and inventory their evidence."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from ci import review
from tools import diagnostics
from tools.diagnostics import require


SIDES = ("reference", "candidate")
GRAZIE = {"GrazieInspection": "GRAMMAR_ERROR", "GrazieStyle": "STYLE_SUGGESTION"}
FINDING = ("path", "rule", "symbol", "context", "severity")
EXPORT = re.compile(r"(?:direct|extra-[a-zA-Z0-9_-]+)\.json")


def decode(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=diagnostics.unique_object)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def private_file(path):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size > 0)
    return path


def read_export(path, template):
    raw = private_file(path).read_bytes()
    data = decode(raw)
    require(isinstance(data, dict) and data.keys() == template.keys())
    require(all(data[key] == value for key, value in template.items() if value is not None))
    _, _, proof = diagnostics.fields(data, ("version", "command", "proof"))
    require(type(data["durationMs"]) is int and data["durationMs"] > 0)
    require(type(data["complete"]) is bool)
    require(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", proof) and not proof.endswith("."))
    require(not EXPORT.fullmatch(proof.lower()))
    source = private_file(path.with_name(proof))
    require(not source.samefile(path))
    with source.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == data["proofSha256"])
    covered = data["covered"]
    require(isinstance(covered, list) and covered and len(set(covered)) == len(covered))
    permitted = set(covered)
    findings = data.pop("findings")
    require(isinstance(findings, list))
    for row in findings:
        require(isinstance(row, dict) and set(row) == set(FINDING))
        name, rule, _, _, level = diagnostics.fields(row, FINDING)
        require(name in permitted)
        if rule in GRAZIE:
            require(level == GRAZIE[rule])
        else:
            require(level in diagnostics.LEVELS)
    return dict(data, sha256=digest(raw), occurrences=len(findings)), findings


def duplicates(rows):
    counts = Counter(diagnostics.fields(row, FINDING) for row in rows)
    return {digest(json.dumps(key).encode()): count for key, count in counts.items() if count > 1}


def inventory(directory, side, expected):
    folder = directory / side
    require(not folder.is_symlink() and not folder.is_junction())
    template = dict(expected, side=side, covered=None, proof=None, proofSha256=None)
    pieces = {}
    rows = []
    seen = set()
    expected_paths = set(expected["covered"])
    if folder.exists():
        names = {path.name for path in folder.iterdir()}
        for name in sorted(names):
            if not EXPORT.fullmatch(name):
                continue
            piece, findings = read_export(folder / name, template)
            paths = set(piece["covered"])
            require(paths <= expected_paths and not paths & seen)
            seen.update(paths)
            pieces[name] = piece
            rows.extend(findings)
        require(names == set(pieces) | {piece["proof"] for piece in pieces.values()})
    direct = set(pieces["direct.json"]["covered"]) if "direct.json" in pieces else set()
    return dict(template=template, expected=expected["covered"], pieces=pieces,
                missingDirect=sorted(expected_paths - direct), missing=sorted(expected_paths - seen),
                duplicates=duplicates(rows)), rows


def collect(directory, snapshot, old, new):
    if directory.exists():
        require({path.name for path in directory.iterdir()} <= {*SIDES, "decision.json"})
    snapshots = {side: (snapshot[side]["revision"], files)
                 for side, files in zip(SIDES, (old, new), strict=True)}
    spec = review.requirements({"incompleteAxe": 0}, snapshots)["reports"]
    profile = Path(review.PROFILE).read_bytes().replace(b"\r\n", b"\n")
    reference = diagnostics.git("cat-file", "blob", old[review.PROFILE]).encode()
    trusted = Path(review.__file__).resolve().parents[1] / review.PROFILE
    require(review.PROFILE in new and reference.replace(b"\r\n", b"\n") == profile)
    require(trusted.read_bytes().replace(b"\r\n", b"\n") == profile)
    sides, findings, reasons, levels = {}, {}, {}, {}
    for side in SIDES:
        expected = spec[side]["jetbrains"]
        expected["profile"] = digest(profile)
        sides[side], findings[side] = inventory(directory, side, expected)
        reasons[side] = dict.fromkeys(sides[side]["pieces"])
        for row in findings[side]:
            if row["rule"] in GRAZIE:
                levels[row["severity"]] = dict(rule=row["rule"], severity=None, reason=None)
    draft = dict(snapshot=snapshot, sides=sides, reasons=reasons, levels=levels)
    return draft, findings, spec
