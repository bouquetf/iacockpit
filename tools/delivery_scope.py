"""Classify a linear Git change for review. A scope report is never an approval."""
import argparse
import json
from pathlib import Path
import re
import subprocess


if __package__:
    from .complete_stories import rewrite_links
else:
    from complete_stories import rewrite_links


ROOT = Path(__file__).resolve().parents[1]
PLAN = "docs/stories/plan-implementation.md"
SHA = re.compile("[0-9a-f]{40}")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def entries(revision, prefix):
    raw = git("ls-tree", "-r", "-z", revision, "--", prefix)
    result = {}
    for item in raw.split(b"\0"):
        if item:
            meta, path = item.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            result[path.decode()] = (mode, kind, oid)
    return result


def classify(story, base, head):
    if (not re.fullmatch(r"[0-9]{3}", story) or not SHA.fullmatch(base)
            or not SHA.fullmatch(head) or head == base):
        raise ValueError("Expected story and two distinct full commit IDs")
    for sha in (base, head):
        if git("cat-file", "-t", sha).strip() != b"commit":
            raise ValueError("Expected a commit")
    parents = git("show", "-s", "--format=%P", head).decode().split()
    if git("merge-base", base, head).strip().decode() != base:
        raise ValueError("Reconcile incoming changes against the current target")
    raw = git("diff-tree", "-r", "--no-commit-id", "--no-renames", "--no-ext-diff",
              "--no-textconv", "--name-only", "-z", base, head, "--")
    paths = {p.decode() for p in raw.split(b"\0") if p}
    if not paths:
        raise ValueError("Empty diff")
    report = dict(story=story, base=base, head=head, files=len(paths), profile="FULL",
                  promotionAuthorized=False, mergeAuthorized=False, receiptIssued=False,
                  requires=["exact-jenkins", "independent-review", "human-approval"])
    if parents != [base]:
        return report
    source = f"docs/stories/{story}/"
    dest = f"docs/stories/{story}-done/"
    archive = any(p.startswith(dest) for p in paths)
    rest = paths.copy()
    if archive:
        old, new = entries(base, source), entries(head, dest)
        if (source + "story.md" not in old or entries(head, source) or entries(base, dest)
                or any(item[:2] != ("100644", "blob") for item in old.values())
                or {dest + k[len(source):]: v for k, v in old.items()} != new):
            return report
        rest -= old.keys() | new.keys()
    for path in rest:
        if path != PLAN and not re.fullmatch(r"docs/(?:stories/[0-9]{3}/story|functional/[0-9]{3})\.md", path):
            return report
        contents = []
        for rev in (base, head):
            entry = entries(rev, path).get(path)
            if entry is None and rev == base:
                continue
            if entry is None or entry[:2] != ("100644", "blob"):
                return report
            blob = git("cat-file", "blob", entry[2])
            if b"\0" in blob or len(blob) > 1024 * 1024:
                return report
            contents.append(blob.decode("utf-8"))
        if archive and path != PLAN:
            if len(contents) != 2 or rewrite_links(Path(path), contents[0], {story}) != contents[1]:
                return report
    if archive or (source + "story.md" in rest and rest <= {source + "story.md", PLAN}):
        report.update(profile="ARCHIVE" if archive else "STORY_DOCS",
                      reviewPaths=sorted(rest), packageAction="none",
                      scopeReviewRequired=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("story")
    parser.add_argument("base")
    parser.add_argument("head")
    args = parser.parse_args()
    print(json.dumps(classify(args.story, args.base, args.head), indent=2))
