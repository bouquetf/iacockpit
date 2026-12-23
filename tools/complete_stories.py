"""Archive validated stories after integration, from a clean checkout of origin/master."""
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


def complete(ids):
    if (git("rev-parse", "--show-prefix") or git("rev-parse", "HEAD") !=
            git("rev-parse", "--verify", "refs/remotes/origin/master")
            or git("status", "--porcelain", "--untracked-files=all")):
        raise ValueError("Run at the clean repository root on the fetched origin/master revision")
    root = Path("docs/stories")
    moves = {}
    for key in dict.fromkeys(ids):
        if not re.fullmatch("[0-9]{3}", key):
            raise ValueError(f"Invalid story ID: {key}")
        source, target = root / key, root / (key + "-done")
        if source.is_symlink() or target.is_symlink():
            raise ValueError(f"Unexpected symlink for {key}")
        if target.exists():
            if source.exists() or not (target / "story.md").is_file():
                raise ValueError(f"Conflicting destination: {target}")
            continue
        if not (source / "story.md").is_file():
            raise ValueError(f"Missing story: {source}")
        eligible(source)
        moves[key] = (source, target)
    if not moves:
        return
    edits = {}
    for name in git("ls-files", "-z", "--", "*.md").split("\0"):
        if not name:
            continue
        path = Path(name)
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
    try:
        complete(parser.parse_args().stories)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
