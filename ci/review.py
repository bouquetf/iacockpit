"""Verify independent, host-reviewed inspection exports against raw Git snapshots."""

from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

from tools import diagnostics

from .evidence import archive_file
from .snapshot import MIB

TOOLS = {"javac": "25", "checkstyle": "10.26.1", "typescript": "5.9.3", "eslint": "10.17.0", "jetbrains": None}
PROFILE = ".idea/inspectionProfiles/Project_Default.xml"
# Only the independent reviewer can attest scope in the approved review.
OPTIONAL_CHECKS = ("nativeZoom200", "screenReader", "focusAndContrast")
MANUAL = (*OPTIONAL_CHECKS, "incompleteAxe")
NOT_REQUIRED = "No manual check required by the reviewed validation plan"
REVIEW_LIMIT = 4 * MIB
NO_TARGET = "No target configured, strict source analysis required"
NO_INCOMPLETE = "No incomplete axe checks in the verified browser report"


def require(condition):
    if not condition:
        raise ValueError("Incomplete or incomparable independent evidence")


def inventory(archive, revision):
    algorithm = "sha1" if len(revision) == 40 else "sha256"
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as entries:
        for entry in entries:
            stream = entries.extractfile(entry)
            if stream is None:
                raise ValueError("Missing source file")
            files[entry.name] = diagnostics.blob_id(algorithm, stream.read())
    return files


def coverage(files, tool):
    if tool in ("javac", "checkstyle"):
        return sorted(path for path in files if path.endswith(".java") and "/java/" in path)
    if tool == "typescript":
        return sorted(path for path in files if path.startswith(("web/src/", "web/tests/"))
                      and path.endswith((".ts", ".tsx")))
    if tool == "eslint":
        return sorted(path for path in files if path.startswith("web/") and not path.startswith("web/src/generated/")
                      and path.endswith((".ts", ".tsx", ".js", ".cjs", ".mjs")))
    return sorted(path for path in files if path.endswith((
        ".java", ".gradle", ".kts", ".ts", ".tsx", ".js", ".cjs", ".mjs", ".py", ".groovy", ".sh", ".ps1",
        ".sql", ".xml", ".properties", ".yaml", ".yml", ".json", ".css", ".html", ".bat", ".toml"))
        or Path(path).name in ("Jenkinsfile", "gradlew") or Path(path).name.startswith("Dockerfile"))


def requirements(context, snapshots):
    reports = {}
    for side, (revision, files) in snapshots.items():
        fingerprint = diagnostics.fingerprint(files)
        reports[side] = {
            tool: dict(revision=revision, fingerprint=fingerprint, tool=tool, version=version,
                       profile=None, scope="all-project-sources", covered=coverage(files, tool),
                       command=None, durationMs=None, complete=None, findings=None)
            for tool, version in TOOLS.items()
        }
    manual = dict.fromkeys(MANUAL)
    if context["incompleteAxe"] == 0:
        manual["incompleteAxe"] = NO_INCOMPLETE
    return dict(context=context.copy(), reports=reports, manual=manual,
                measurements=dict.fromkeys(("detectionMs", "maxPerBranch", "maxTotal", "residualResources",
                                            "leakedMarkers", "crossAccess", "saturationEvents")))


def moves(old, new):
    # A unique exact move is unambiguous. Leave modified renames requiring review pending.
    removed = defaultdict(list)
    added = defaultdict(list)
    for path in old.keys() - new.keys():
        removed[old[path]].append(path)
    for path in new.keys() - old.keys():
        added[new[path]].append(path)
    result = {}
    for oid in removed.keys() & added.keys():
        require(len(removed[oid]) == len(added[oid]) == 1)
        result[removed[oid][0]] = added[oid][0]
    return result


def normalized(data, expected, renamed):
    require(isinstance(data, dict) and data.keys() == expected.keys())
    require(all(data[key] == value for key, value in expected.items() if value is not None))
    require(data["complete"] is True and data["covered"] and isinstance(data["findings"], list))
    require(type(data["durationMs"]) is int and data["durationMs"] > 0)
    require(re.fullmatch("[0-9a-f]{64}", data["profile"]))
    metadata = diagnostics.fields(data, (*diagnostics.METADATA, "command"))
    if data["tool"] == "jetbrains":
        profile = (Path(__file__).resolve().parents[1] / PROFILE).read_bytes().replace(b"\r\n", b"\n")
        require(data["profile"] == hashlib.sha256(profile).hexdigest())
    groups = defaultdict(Counter)
    covered = set(data["covered"])
    for item in data["findings"]:
        keys = ("path", "rule", "symbol", "context", "severity")
        require(isinstance(item, dict) and set(item) == set(keys))
        path, rule, symbol, context, level = diagnostics.fields(item, keys)
        require(path in covered and level in diagnostics.LEVELS)
        groups[renamed.get(path, path), rule, symbol, context][level] += 1
    return metadata, groups


def compare(document, context, snapshots):
    spec = requirements(context, snapshots)
    require(isinstance(document, dict) and document.keys() == spec.keys())
    require(json.dumps(document["context"], sort_keys=True) == json.dumps(context, sort_keys=True))
    reports = document["reports"]
    require(isinstance(reports, dict) and reports.keys() == spec["reports"].keys())
    for batch in reports.values():
        require(isinstance(batch, dict) and set(batch) in (set(TOOLS), set(TOOLS) - {"jetbrains"}))
        require(batch.keys() == reports["candidate"].keys())
    manual = document["manual"]
    require(isinstance(manual, dict) and manual.keys() == spec["manual"].keys())
    for key in OPTIONAL_CHECKS:
        require(manual[key] in ("PASS", "FAIL", NOT_REQUIRED))
    axe = NO_INCOMPLETE if context["incompleteAxe"] == 0 else "PASS"
    require(manual["incompleteAxe"] in (axe, "FAIL"))
    failed = any(manual[key] == "FAIL" for key in ("focusAndContrast", "incompleteAxe"))
    measures = document["measurements"]
    require(isinstance(measures, dict) and measures.keys() == spec["measurements"].keys())
    require(all(type(value) is int and value >= 0 for value in measures.values()))
    require(measures["maxPerBranch"] > 0 and measures["maxTotal"] >= measures["maxPerBranch"])
    if (measures["maxPerBranch"] > 1 or measures["maxTotal"] > 2
            or any(measures[key] for key in ("residualResources", "leakedMarkers", "crossAccess", "saturationEvents"))):
        failed = True
    new = snapshots["candidate"][1]
    old = snapshots["reference"][1] if "reference" in snapshots else {}
    renamed = moves(old, new)
    outcomes: dict[str, dict[str, object]] = {}
    for tool in reports["candidate"]:
        metadata, after = normalized(reports["candidate"][tool], spec["reports"]["candidate"][tool], {})
        before = defaultdict(Counter)
        if "reference" in reports:
            other, before = normalized(reports["reference"][tool], spec["reports"]["reference"][tool], renamed)
            require(metadata == other)
            diagnostics.check_unresolved_moves(before, after, old, new, renamed)
        result = diagnostics.classify(before, after)
        outcomes[tool] = {key: len(rows) for key, rows in result.items()}
        if result["new"] or result["worsened"]:
            failed |= diagnostics.blocks(result["new"] + result["worsened"], context["policy"])
            outcomes[tool]["regressions"] = result["new"] + result["worsened"]
    return ("FAIL" if failed else "PASS"), outcomes


def read_review(root, attempt, approved):
    require(re.fullmatch("[a-f0-9]{64}", approved))
    directory = root / "reviews"
    require(not directory.is_symlink() and not directory.is_junction())
    with archive_file(directory / (attempt + ".json"), REVIEW_LIMIT) as stream:
        raw = stream.read(REVIEW_LIMIT + 1)
    require(len(raw) <= REVIEW_LIMIT and hashlib.sha256(raw).hexdigest() == approved)
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=diagnostics.unique_object)
