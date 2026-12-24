"""Verify a recorded branch tip against a merged PR range without changing refs."""
import argparse
import re
import subprocess


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def revision(ref):
    return git("rev-parse", "--verify", ref).decode("ascii").strip()


def changes(start, end):
    # Compare paths, modes and complete old/new object IDs, including binary files.
    return git("diff-tree", "-r", "--raw", "--no-abbrev", "--no-renames",
               "--ignore-submodules=none", "-z", start, end, "--")


def verify(ref, tip, before, integrated, target):
    if not ref.startswith(("refs/heads/", "refs/remotes/origin/")) or ref.endswith(("/master", "/HEAD")):
        raise ValueError("Expected a dedicated branch ref")
    git("check-ref-format", ref)
    if git("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise ValueError("Incomplete history")
    for oid in (tip, before, integrated, target):
        if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", oid) or revision(oid + "^{commit}") != oid:
            raise ValueError("Expected a full commit ID")
    if revision(ref) != tip or revision("refs/remotes/origin/master") != target:
        raise ValueError("Branch or target changed")
    if git("for-each-ref", "--format=%(symref)%(worktreepath)", ref).strip():
        raise ValueError("Symbolic or checked-out branch")
    git("merge-base", "--is-ancestor", before, integrated)
    git("merge-base", "--is-ancestor", integrated, target)
    if before == integrated or git("rev-list", "--merges", "-1", target, tip):
        raise ValueError("Empty integration range or non-linear history")
    base = git("merge-base", before, tip).decode("ascii").strip()
    delta = changes(base, tip)
    if not delta or delta != changes(before, integrated):
        raise ValueError("Branch changes do not exactly match the integrated range")
    print(f"Verified {ref} at {tip} against {before}..{integrated} on {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("ref", "tip", "before", "integrated", "target"):
        parser.add_argument(argument)
    try:
        verify(**vars(parser.parse_args()))
    except (ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
