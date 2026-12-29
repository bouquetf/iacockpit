"""Check staged blobs against HEAD using a trusted, external local inspection adapter."""

import argparse
from contextlib import chdir
import io
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys
import tempfile
import time

# Support python -I -B /trusted/tools/inspect_index.py from a different checkout.
TRUSTED = Path(__file__).resolve().parents[1]
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(TRUSTED))

from ci import review
from tools import diagnostics, qodana_report as qodana
from tools.diagnostics import require
from tools.inspection_inputs import SIDES, decode, digest, private_file


def encode(data):
    return json.dumps(data, sort_keys=True, allow_nan=False).encode()


def git(*args, raw=None):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "--no-lazy-fetch", "--no-replace-objects",
         "-c", "core.fsmonitor=false", *args],
        input=raw, stderr=subprocess.DEVNULL, timeout=60)


def snapshot():
    """Apply the cached raw delta, excluding intent-to-add entries and worktree filters."""
    head = git("rev-parse", "--verify", "HEAD^{commit}").decode().strip()
    index = Path(git("rev-parse", "--path-format=absolute", "--git-path", "index").decode().rstrip("\r\n"))
    stamp = digest(private_file(index).read_bytes())
    old = {}
    for entry in git("ls-tree", "-rz", head).decode().split("\0")[:-1]:
        info, path = entry.split("\t", 1)
        mode, kind, oid = info.split()
        require(kind == "blob")
        old[path] = (mode, oid)
    new = old.copy()
    delta = git("diff", "--cached", "--raw", "--no-abbrev", "-z", "--no-ext-diff", "--no-textconv",
                "--no-renames", "--ignore-submodules=none", "--ita-invisible-in-index", head, "--")
    entries = iter(delta.decode().split("\0")[:-1])
    for info, path in zip(entries, entries, strict=True):
        _, mode, _, oid, status = info.split()
        require(status in ("A", "D", "M", "T"))
        if status == "D":
            del new[path]
        else:
            new[path] = (mode, oid)
    return head, stamp, dict(reference=old, candidate=new)


def validate_tree(tree):
    for path, (mode, _) in tree.items():
        require(mode in ("100644", "100755") and not PureWindowsPath(path).anchor)
        require("\\" not in path and ":" not in path)
        for part in path.split("/"):
            require(part and not part.endswith((".", " ")) and part.casefold() != ".git")
            if os.name == "nt":
                require(not os.path.isreserved(part) if hasattr(os.path, "isreserved")
                        else not PureWindowsPath(part).is_reserved())


def materialize(root, trees):
    ids = sorted({oid for tree in trees.values() for _, oid in tree.values()})
    stream = io.BytesIO(git("cat-file", "--batch", raw=("\n".join(ids) + "\n").encode()))
    blobs = {}
    for oid in ids:
        name, kind, size = stream.readline().decode().split()
        require(name == oid and kind == "blob")
        content = stream.read(int(size))
        require(stream.read(1) == b"\n" and diagnostics.blob_id(
            "sha1" if len(oid) == 40 else "sha256", content) == oid)
        blobs[oid] = content
    for side, tree in trees.items():
        for path, (mode, oid) in tree.items():
            dest = root / side / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as out:
                out.write(blobs[oid])
            if mode == "100755" and os.name != "nt":
                dest.chmod(0o700)


def verify_copy(root, tree):
    """Reject mutated or extra inspection inputs, including generated files."""
    seen = set()
    for path in root.rglob("*"):
        require(not path.is_symlink() and path.resolve().is_relative_to(root))
        if path.is_dir():
            continue
        name = path.relative_to(root).as_posix()
        mode, oid = tree[name]
        algorithm = "sha1" if len(oid) == 40 else "sha256"
        require(path.is_file() and diagnostics.blob_id(algorithm, path.read_bytes()) == oid)
        if os.name != "nt":
            require(bool(path.stat().st_mode & 0o111) == (mode == "100755"))
        seen.add(name)
    require(seen == tree.keys())


def invoke(runner, phase, root, request):
    """The trusted adapter must isolate its tools and never run project code."""
    environment = {key: os.environ[key] for key in ("PATH", "SystemRoot", "TEMP", "TMP", "JAVA_HOME")
                   if key in os.environ}
    raw = subprocess.check_output([sys.executable, "-I", "-B", str(runner), phase],
                                  input=encode(request), cwd=root, env=environment,
                                  stderr=subprocess.DEVNULL, timeout=900)
    return decode(raw)


def check_common_rules(request, plan, trees):
    """Compare coverage using the same scoped blob moves as the final verdict."""
    old, new = ({path: trees[side][path][1] for path in request[side]["covered"]} for side in SIDES)
    paths = {path: path for path in old.keys() & new.keys()}
    paths.update(review.moves(old, new))

    def coverage(spec, mapping):
        def shared(matrix):
            return {(mapping[path], rule) for path, rule in qodana.matrix(matrix) if path in mapping}

        assignments = {(source["kind"], source["engine"], source["version"], source["command"], path, rule)
                       for source in spec["sources"] for path, rule in shared(source["covered"])}
        return shared(spec["required"]), shared(spec["ideRequired"]), assignments

    targets = {path: path for path in paths.values()}
    require(coverage(plan["reference"], paths) == coverage(plan["candidate"], targets))


def identities(request, plan, trees, runner):
    require(type(plan["jdk"]) is int and plan["jdk"] == 25)
    check_common_rules(request, plan, trees)
    if "approvalSha256" in plan:
        require(re.fullmatch("[a-f0-9]{64}", plan["approvalSha256"]) and "inventories" in plan)
    if "inventories" in plan:
        require(plan["inventories"].keys() == set(SIDES))
        require(all(re.fullmatch("[a-f0-9]{64}", value) for value in plan["inventories"].values()))
    for field in ("dependencies", "environment"):
        require(re.fullmatch("[a-f0-9]{64}", plan[field]))
    implementations = [runner, Path(__file__), Path(qodana.__file__), Path(review.__file__),
                       Path(diagnostics.__file__), TRUSTED / "tools/inspection_inputs.py"]
    versions = [digest(private_file(path).read_bytes()) for path in implementations]
    context = digest(encode([versions, plan["environment"], plan["jdk"], sys.version, sys.platform]))
    keys = {}
    for side in SIDES:
        spec = plan[side]
        sources = spec["sources"]
        commands = json.dumps(sorted(source["command"] for source in sources))
        keys[side] = dict(version=1, control="static-analysis", origin="index",
                          reference=request[side]["revision"], inputs=request[side]["fingerprint"],
                          dependencies=plan["dependencies"], command=digest(commands.encode()),
                          tools=digest(qodana.tool_versions(sources).encode()), profile=request["profile"],
                          environment=context, scope=digest(encode([side, request, trees, plan])))
    return keys


def collect(root, runner, request, plan, trees, files):
    materialize(root, trees)
    approvals = invoke(runner, "inspect", root, request)
    if "inventories" in plan:
        require(approvals == plan["inventories"])
    reports = {}
    for side in SIDES:
        verify_copy(root / side, trees[side])
        manifest = root / (side + "-reports") / "inventory.json"
        raw = private_file(manifest).read_bytes()
        require(digest(raw) == approvals[side])
        inventory = decode(raw)
        sources = [{key: source[key] for key in ("kind", "engine", "version", "command", "covered")}
                   for source in inventory["sources"]]
        require(plan[side] == dict(required=inventory["required"], ideRequired=inventory["ideRequired"],
                                   sources=sources))
        expected = {key: request[side][key] for key in ("revision", "fingerprint")}
        with chdir(TRUSTED):
            reports[side] = qodana.normalize(manifest, approvals[side], files[side], expected)
    return reports


def verified(bundle, keys, files, plan):
    reports = bundle["reports"]
    for side in SIDES:
        require(qodana.reusable(bundle["proofs"][side], keys[side], encode(reports[side]),
                                files=files[side], sources=plan[side]["sources"]))
    return reports


def load_cache(cache, keys, files, plan):
    if cache:
        try:
            return verified(decode(private_file(cache).read_bytes()), keys, files, plan)
        except qodana.INVALID:
            pass
    return None


def compare(reports, files, policy):
    old, new = (diagnostics.report_files(reports[side], files[side]) for side in SIDES)
    moves = review.moves(old, new)
    meta, before = diagnostics.group_findings(reports["reference"], {}, old, moves)
    other, after = diagnostics.group_findings(reports["candidate"], {}, new, {})
    require(meta == other and reports["reference"]["command"] == reports["candidate"]["command"])
    diagnostics.check_unresolved_moves(before, after, old, new, moves)
    result = diagnostics.classify(before, after)
    regressions = result["new"] + result["worsened"]
    locations = {digest(encode(key)): dict(path=key[0], rule=key[1]) for key in after}
    for row in regressions:
        row.update(locations[row["id"]])
    blocked = diagnostics.blocks(regressions, policy)
    return dict(status="regression" if blocked else "pass",
                counts={key: len(rows) for key, rows in result.items()}, regressions=regressions)


def external(path):
    require(path.is_absolute() and not path.is_symlink())
    path = path.resolve(strict=True)
    require(not path.is_relative_to(Path.cwd().resolve()))
    return path


def save_cache(cache, bundle):
    out = tempfile.NamedTemporaryFile(dir=cache.parent, delete=False)
    temporary = Path(out.name)
    try:
        with out:
            out.write(encode(bundle))
        temporary.replace(cache)
    finally:
        temporary.unlink(missing_ok=True)


def prepare(root, request, head, stamp, trees):
    """Export private inputs for independent review. Ignore incomplete directories."""
    require(root.is_absolute() and ".." not in root.parts and root.name)
    require(external(root.parent) == root.parent)
    root.mkdir(mode=0o700)
    materialize(root, trees)
    for side in SIDES:
        verify_copy(root / side, trees[side])
    require(snapshot() == (head, stamp, trees))
    with (root / "request.json").open("xb") as stream:
        stream.write(encode(request))
    return dict(status="pending", action="prepared-for-review")


def check(args):
    require(not git("rev-parse", "--show-prefix").strip())
    if args.prepare is not None:
        require(args.runner is None and args.cache is None)
    else:
        require(args.runner is not None)
        runner = private_file(external(args.runner))
    head, stamp, trees = snapshot()
    profile = digest((TRUSTED / review.PROFILE).read_bytes().replace(b"\r\n", b"\n"))
    request = dict(profile=profile, policy=args.policy)
    files = {}
    for side, tree in trees.items():
        validate_tree(tree)
        files[side] = {path: oid for path, (_, oid) in tree.items()}
        xml = git("cat-file", "blob", files[side][review.PROFILE])
        require(digest(xml.replace(b"\r\n", b"\n")) == profile)
        request[side] = dict(revision=head, fingerprint=diagnostics.fingerprint(files[side]),
                             covered=diagnostics.coverage(files[side], "jetbrains"))

    if args.prepare is not None:
        return prepare(args.prepare, request, head, stamp, trees)

    temp = external(Path(tempfile.gettempdir()))
    with tempfile.TemporaryDirectory(dir=temp) as directory:
        root = Path(directory)
        runner_hash = digest(runner.read_bytes())
        plan = invoke(runner, "plan", root, request)
        require(digest(runner.read_bytes()) == runner_hash)
        keys = identities(request, plan, trees, runner)
        cache = external(args.cache) / (digest(encode(keys)) + ".json") if args.cache else None
        reports = load_cache(cache, keys, files, plan)
        reused = reports is not None
        if not reused:
            reports = collect(root, runner, request, plan, trees, files)
        proofs = {side: dict(keys[side], complete=True, status="pass", report=digest(encode(reports[side])))
                  for side in SIDES}
        bundle = dict(reports=reports, proofs=proofs)
        result = compare(verified(bundle, keys, files, plan), files, args.policy)
        require(identities(request, invoke(runner, "plan", root, request), trees, runner) == keys)

    require(snapshot() == (head, stamp, trees))
    if cache and not reused and result["status"] == "pass":
        save_cache(cache, bundle)
        require(snapshot() == (head, stamp, trees))
    return dict(result, reused=reused, reference=head, inputs=keys["candidate"]["inputs"],
                policy=args.policy, evidence=digest(encode(keys)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", type=Path,
                        help="Export HEAD, index and request.json to a new absolute private directory outside the "
                             "worktree. Excludes --runner and --cache. Always pending (exit 2).")
    parser.add_argument("--runner", type=Path, help="Absolute path of a trusted external Python adapter")
    parser.add_argument("--cache", type=Path, help="Existing private directory outside the worktree")
    parser.add_argument("--policy", choices=("errors-v1", "regressions-v1"), default="regressions-v1")
    args = parser.parse_args()
    start = time.monotonic_ns()
    try:
        result = check(args)
    except (*qodana.INVALID, subprocess.SubprocessError, OverflowError):
        result = dict(status="pending", action="recollect-or-review")
    print(json.dumps(dict(result, durationMs=(time.monotonic_ns() - start) // 1_000_000)))
    return {"pass": 0, "regression": 1, "pending": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
