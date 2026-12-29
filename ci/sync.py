"""Synchronize a dedicated files-backend clone without loading its Git config."""

from pathlib import Path
import subprocess
import time

from .snapshot import isolated_git
from .source import child, git_directory, loose_path, packed_refs, sync_refs, valid_sha, validate_origin

# isolated_git selects the object format from the length of a nonzero OID.
SHA1_FORMAT_HINT = "1" * 40


def announced(output, refs):
    tips = {}
    suffixes = tuple("/" + ref for ref in refs)
    for line in output.decode("ascii", errors="surrogateescape").splitlines():
        sha, _, ref = line.partition("\t")
        if ref in tips or not valid_sha(sha) or len(sha) != 40:
            raise ValueError("Invalid origin advertisement")
        if ref not in refs:
            # ls-remote also matches patterns after any slash in a branch name.
            if ref.startswith("refs/heads/") and ref.endswith(suffixes):
                continue
            raise ValueError("Invalid origin advertisement")
        tips[ref] = sha
    if tips.keys() != set(refs):
        raise ValueError("Missing origin ref")
    return tips


def fetch(config, git, scratch, env):
    protocol = validate_origin(config.origin, config.repository)
    origin = config.origin if protocol == "https" else Path(config.origin).as_uri()
    refs = sync_refs(config.refs)
    if any(loose_path(git, ref) is not None for ref in refs):
        raise ValueError("Loose override in synchronized clone")
    deadline = time.monotonic() + 45
    # Keep all refs, hooks, remote settings and FETCH_HEAD private to scratch.
    # Only content-addressed objects can be added before publication.
    env["GIT_OBJECT_DIRECTORY"] = env.pop("GIT_ALTERNATE_OBJECT_DIRECTORIES")
    env.update(GIT_ALLOW_PROTOCOL=protocol, GIT_TERMINAL_PROMPT="0", HOME=scratch,
               USERPROFILE=scratch, XDG_CONFIG_HOME=scratch)

    def run(*args, data=b""):
        return subprocess.run(
            ["git", "-c", "http.followRedirects=false", "-c", "fetch.fsckObjects=true", *args],
            cwd=scratch, env=env, input=data, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=max(0, deadline - time.monotonic()), check=True,
        ).stdout

    packed = child(git, "packed-refs")
    if packed:
        if not packed.is_file() or packed.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("Unsupported packed refs")
        (Path(scratch) / "packed-refs").write_bytes(packed.read_bytes())

    def observe():
        return announced(run("ls-remote", "--heads", "--refs", "--", origin, *refs), refs)

    tips = observe()
    run("fetch", "--atomic", "--no-tags", "--no-recurse-submodules", "--no-auto-maintenance",
        "--no-write-fetch-head", "--", origin, *(f"+{ref}:{ref}" for ref in refs))
    actual = run("cat-file", "--batch-check=%(objectname) %(objecttype)",
                 data="".join(ref + "\n" for ref in refs).encode())
    if actual.splitlines() != [f"{tips[ref]} commit".encode() for ref in refs]:
        raise ValueError("Unexpected fetched object")
    run("fsck", "--no-dangling", "--no-reflogs", *tips.values())
    run("pack-refs", "--all")
    if (packed_refs(Path(scratch), refs) != {ref: sha.encode() for ref, sha in tips.items()}
            or observe() != tips):
        raise ValueError("Inconsistent synchronized refs")
    return tips, (Path(scratch) / "packed-refs").read_bytes()


def synchronize(config):
    """Return one verified snapshot for the scan, or None for local-only monitoring.

    The host owns the clone exclusively. Start with git init or pack managed
    refs before enabling polling. A loose override would defeat atomic reads.
    """
    if config.origin is None:
        return None
    try:
        git = git_directory(config.repository)
        lock = git / "packed-refs.lock"
        stream = lock.open("xb")
        try:
            with stream, isolated_git(config.repository, SHA1_FORMAT_HINT) as (scratch, env):
                tips, content = fetch(config, git, scratch, env)
                if any(loose_path(git, ref) is not None for ref in tips):
                    raise ValueError("Loose override in synchronized clone")
                stream.write(content)
            lock.replace(git / "packed-refs")
            return tips
        except BaseException:
            lock.unlink(missing_ok=True)
            raise
    except (OSError, ValueError, subprocess.SubprocessError):
        raise ValueError("Cannot synchronize authorized Git refs") from None
