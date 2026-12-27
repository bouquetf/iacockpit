"""Compare complete local static analysis reports against a verified Git base."""
import argparse
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

LEVELS = ("weak", "warning", "error")
METADATA = ("tool", "version", "profile", "scope")


def require(condition):
    if not condition:
        raise ValueError("Invalid evidence")


def git(*args):
    return subprocess.check_output(
        ["git", "--no-optional-locks", "--no-lazy-fetch", *args],
        stderr=subprocess.DEVNULL, timeout=60
    ).decode("utf8")


def fingerprint(files):
    return hashlib.sha256(json.dumps(sorted(files.items())).encode()).hexdigest()


def tree(commit):
    files = {}
    for entry in git("ls-tree", "-rz", commit).split("\0")[:-1]:
        info, path = entry.split("\t", 1)
        mode, kind, oid = info.split()
        require(kind == "blob" and mode.startswith("100"))
        files[path] = oid
    return files


def blob_id(algorithm, content):
    blob = hashlib.new(algorithm, f"blob {len(content)}\0".encode(), usedforsecurity=False)
    blob.update(content)
    return blob.hexdigest()


def working_files():
    require(not git("ls-files", "-u"))
    algorithm = git("rev-parse", "--show-object-format").strip()
    files = {}
    for name in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")[:-1]:
        path = Path(name)
        require(not path.is_symlink() and path.resolve().is_relative_to(Path.cwd()))
        if path.exists():
            files[name] = blob_id(algorithm, path.read_bytes())
    return files


def snapshot(target, combined):
    require(not git("rev-parse", "--show-prefix").strip())
    head = git("rev-parse", "--verify", "HEAD").strip()
    tip = git("rev-parse", "--verify", "--end-of-options", target + "^{commit}").strip()
    if combined:
        require(head != tip and git("merge-base", "--all", tip, head).split() == [tip])
        require(not git("rev-list", "--merges", "-1", f"{tip}..{head}"))
        require(not git("status", "--porcelain", "--untracked-files=all"))
        base = tip
    else:
        bases = git("merge-base", "--all", tip, head).split()
        require(len(bases) == 1)
        base = bases[0]
    old, new = tree(base), working_files()
    evidence = dict(target=tip, mode="combined" if combined else "local",
                    reference=dict(revision=base, fingerprint=fingerprint(old)),
                    candidate=dict(revision=head, fingerprint=fingerprint(new)))
    return evidence, old, new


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


def scoped_files(files, covered):
    return {path: files[path] for path in covered}


def report_files(data, files):
    # Legacy and third-party reports retain the conservative repository-wide comparison.
    tool = data["tool"]
    if tool not in ("javac", "checkstyle", "typescript", "eslint", "jetbrains") or "covered" not in data:
        return files
    expected = coverage(files, tool)
    require(data["covered"] == expected)
    return scoped_files(files, expected)


def renames(base, old, new):
    pairs = git("diff", "--no-ext-diff", "--no-textconv", "-M", "--diff-filter=R",
                "--name-status", "-z", base, "--").split("\0")[:-1]
    mapping = {source: dest for source, dest in zip(pairs[1::3], pairs[2::3], strict=True)
               if source in old and dest in new}
    removed = Counter(old[p] for p in old.keys() - new.keys())
    require(mapping.keys() <= old.keys() - new.keys())
    # Git can choose arbitrarily among identical sources even for edited destinations.
    require(all(removed[old[source]] == 1 for source in mapping))
    # Git diff omits untracked destinations. Accept only unique exact moves.
    added = defaultdict(list)
    for name in new.keys() - old.keys():
        oid = new[name]
        if removed and oid not in removed:
            content = Path(name).read_bytes()
            if b"\0" not in content and b"\r\n" in content:
                algorithm = "sha1" if len(oid) == 40 else "sha256"
                oid = blob_id(algorithm, content.replace(b"\r\n", b"\n"))
        added[oid].append(name)
    for name in old.keys() - new.keys():
        oid = old[name]
        if added[oid]:
            require(removed[oid] == len(added[oid]) == 1)
            require(name not in mapping or mapping[name] == added[oid][0])
            mapping[name] = added[oid][0]
    require(len(mapping) == len(set(mapping.values())))
    return mapping


def unique_object(items):
    result = dict(items)
    require(len(result) == len(items))
    return result


def fields(data, keys):
    require(isinstance(data, dict))
    values = tuple(data[key] for key in keys)
    require(all(isinstance(value, str) and value.strip() for value in values))
    return values


def read_report(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    require(isinstance(data, dict))
    return data


def report(path, expected, files, moves):
    return group_findings(read_report(path), expected, files, moves)


def group_findings(data, expected, files, moves):
    metadata = fields(data, METADATA)
    require(all(data[key] == value for key, value in expected.items()))
    require(data["complete"] is True and isinstance(data["findings"], list))
    groups = defaultdict(Counter)
    for item in data["findings"]:
        name, rule, symbol, context, level = fields(item, ("path", "rule", "symbol", "context", "severity"))
        require(name in files and level in LEVELS)
        groups[moves.get(name, name), rule, symbol, context][level] += 1
    return metadata, groups


def check_unresolved_moves(before, after, old, new, moves):
    # The reference keys already use the destinations of confirmed moves.
    missing = {key[1:] for key in before if key[0] not in new}
    if missing:
        added = new.keys() - old.keys() - set(moves.values())
        require(not any(key[0] in added and key[1:] in missing for key in after))


def prepare_pair(reports, evidence, old, new):
    reference, candidate = map(read_report, reports)
    require(("covered" in reference) == ("covered" in candidate))
    old, new = report_files(reference, old), report_files(candidate, new)
    moves = renames(evidence["reference"]["revision"], old, new)
    metadata, before = group_findings(reference, evidence["reference"], old, moves)
    other, after = group_findings(candidate, evidence["candidate"], new, {})
    require(metadata == other)
    check_unresolved_moves(before, after, old, new, moves)
    return metadata, before, after, moves


def classify(before, after):
    result = {key: [] for key in ("unchanged", "resolved", "improved", "new", "worsened")}
    for key in sorted(before.keys() | after.keys()):
        old, new = before[key], after[key]
        identifier = hashlib.sha256(json.dumps(key).encode()).hexdigest()
        common = old & new
        for level in LEVELS:
            result["unchanged"].extend([dict(id=identifier, severity=level)] * common[level])
        previous = sorted((old - common).elements(), key=LEVELS.index)
        current = sorted((new - common).elements(), key=LEVELS.index)
        while previous and current:
            source, destination = previous.pop(), current.pop()
            category = "worsened" if LEVELS.index(destination) > LEVELS.index(source) else "improved"
            result[category].append(dict(id=identifier, previous=source, severity=destination))
        for category, remaining in (("resolved", previous), ("new", current)):
            result[category].extend(dict(id=identifier, severity=level) for level in remaining)
    return result


def blocks(findings, policy):
    require(policy in ("regressions-v1", "errors-v1"))
    return any(policy == "regressions-v1" or item["severity"] == "error" for item in findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--policy", choices=("regressions-v1", "errors-v1"), default="regressions-v1")
    parser.add_argument("--combined", action="store_true")
    parser.add_argument("--snapshot", action="store_true")
    parser.add_argument("reports", nargs="*", type=Path)
    args = parser.parse_args()
    evidence = {}
    try:
        evidence, old, new = snapshot(args.target, args.combined)
        if args.snapshot:
            require(not args.reports)
            print(json.dumps(evidence))
            return 0
        metadata, before, after, _ = prepare_pair(args.reports, evidence, old, new)
        evidence["metadata"] = {key: hashlib.sha256(value.encode()).hexdigest()
                                for key, value in zip(METADATA, metadata, strict=True)}
        result = classify(before, after)
        blocked = blocks(result["new"] + result["worsened"], args.policy)
        print(json.dumps(dict(evidence, status="regression" if blocked else "pass", **result)))
        return 1 if blocked else 0
    except (OSError, ValueError, KeyError, RecursionError, subprocess.SubprocessError):
        print(json.dumps(dict(evidence, status="pending", action="recollect-or-review")))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
