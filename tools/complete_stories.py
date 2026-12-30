"""Prepare a validated story in its delivery PR or finish an existing legacy closure."""
import argparse
import json
import posixpath
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8").strip()


def eligible(folder):
    cycles = [p for p in (folder / "cycles").iterdir() if p.is_dir() and p.name.isdigit()]
    latest = max(cycles, key=lambda p: int(p.name))
    result = json.loads((latest / "resultat.json").read_text(encoding="utf-8-sig"))
    decisions = {"GO": "RENDRE", "GO avec réserves": "RENDRE_AVEC_RESERVES"}
    tasks = folder / "story"
    pending, done = set(), set()
    for path in tasks.glob("task-*.md"):
        match = re.fullmatch(r"task-([0-9]{3,})(-done)?[.]md", path.name)
        if match:
            (done if match[2] else pending).add(match[1])
    if (result.get("verdict") not in decisions
            or result.get("decision") != decisions[result["verdict"]]
            or sorted(pending) != sorted(result["restantes"])
            or (pending and result["verdict"] == "GO")
            or not done or pending & done or (tasks / "questions.md").exists()):
        raise ValueError(f"Unfinished or inconsistent story: {folder}")


def rewrite_links(document, text, moves):
    def replace(match):
        target = match[1]
        parts = target.split("/")
        for i, part in enumerate(parts):
            if part in moves:
                path = posixpath.normpath(posixpath.join(document.parent.as_posix(), *parts[:i+1]))
                if path == f"docs/stories/{part}":
                    parts[i] += "-done"
        return "](" + "/".join(parts)
    return re.sub(r"\]\(([^)#?\s]+)", replace, text)


def check_checkout(ids, prepare_on):
    if git("rev-parse", "--show-prefix") or git("status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Run from a clean repository root")
    target = git("rev-parse", "--verify", "refs/remotes/origin/master")
    head = git("rev-parse", "HEAD")
    if prepare_on is None:
        if head != target:
            raise ValueError("Legacy closure requires the fetched origin/master revision")
        return
    if len(ids) != 1 or not re.fullmatch("[0-9]{3}", ids[0]):
        raise ValueError("Prepare one story per delivery branch")
    branch = git("branch", "--show-current")
    if not re.fullmatch(rf"story/{ids[0]}(?:-[A-Za-z0-9._-]+)?", branch):
        raise ValueError("Expected the dedicated delivery branch for this story")
    if prepare_on != target or head == target or git("merge-base", head, target) != target:
        raise ValueError("Replay the candidate on the expected remote master before preparing closure")
    if git("rev-list", "--merges", f"{target}..{head}"):
        raise ValueError("Delivery history must be linear")
    if not git("diff", "--name-only", target, head, "--", f"docs/stories/{ids[0]}"):
        raise ValueError("Missing story changes on the delivery branch")


def complete(ids, prepare_on=None):
    check_checkout(ids, prepare_on)
    root = Path("docs/stories")
    moves = {}
    for key in dict.fromkeys(ids):
        if not re.fullmatch("[0-9]{3}", key):
            raise ValueError(f"Invalid story ID: {key}")
        source, target = root / key, root / (key + "-done")
        if source.is_symlink() or target.is_symlink():
            raise ValueError(f"Unexpected symlink for {key}")
        if target.exists():
            if prepare_on is not None:
                raise ValueError("Closure already prepared or conflicting destination")
            if source.exists() or not (target / "story.md").is_file():
                raise ValueError(f"Conflicting destination: {target}")
            continue
        if not (source / "story.md").is_file():
            raise ValueError(f"Missing story: {source}")
        eligible(source)
        if prepare_on is not None:
            latest = max((p for p in (source / "cycles").iterdir() if p.is_dir() and p.name.isdigit()),
                         key=lambda p: int(p.name))
            result = json.loads((latest / "resultat.json").read_text(encoding="utf-8-sig"))
            audit = result.get("audit")
            if not isinstance(audit, str) or not re.fullmatch(r"[\w-]+", audit):
                raise ValueError("Missing validation reference")
            index = source / "validation" / audit / "index.md"
            if git("ls-tree", prepare_on, "--", index.as_posix()):
                raise ValueError("Audit already present on the delivery base")
            for proof in (latest / "resultat.json", index):
                if not git("diff", "--name-only", prepare_on, "HEAD", "--", proof.as_posix()):
                    raise ValueError("Expected new validation evidence in this delivery")
            title = index.read_text(encoding="utf-8-sig").splitlines()
            verdict = title and re.search(r"\b(NO GO|GO avec réserves|GO)$", title[0].strip().strip("*"))
            if not verdict or verdict[1] != result["verdict"]:
                raise ValueError("Audit verdict mismatch")
            for filename in ("bilan.md", "transmis.md"):
                if not (latest / filename).read_text(encoding="utf-8-sig").strip():
                    raise ValueError(f"Missing final handoff: {filename}")
        moves[key] = (source, target)
    if not moves:
        return
    edits = {}
    for name in git("ls-files", "-z", "--", "*.md").split("\0"):
        if not name:
            continue
        path = Path(name)
        if path.is_symlink() or not path.resolve().is_relative_to(Path.cwd()):
            raise ValueError(f"Unexpected document link: {path}")
        original = path.read_bytes().decode("utf-8")
        updated = rewrite_links(path, original, moves)
        if updated != original:
            edits[path] = updated.encode("utf-8")
    for path, content in edits.items():
        path.write_bytes(content)
    for source, target in moves.values():
        source.rename(target)
        print(f"{source} -> {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stories", nargs="+")
    parser.add_argument("--prepare-on", metavar="TARGET_SHA", help="Prepare closure in the delivery PR")
    try:
        args = parser.parse_args()
        complete(args.stories, args.prepare_on)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
