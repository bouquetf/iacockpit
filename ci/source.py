"""Observe Git's files backend without loading any repository configuration."""

import hashlib
import json
import ntpath
import os
import re
import stat
import sys
from dataclasses import dataclass, replace
from pathlib import Path

MASTER = "refs/heads/master"


def validate_origin(origin, repository):
    """Allow a credential-free GitHub URL or a separate host-owned local repository."""
    if not isinstance(origin, str) or not 1 <= len(origin) <= 1024:
        raise ValueError("Invalid origin")
    if re.fullmatch(r"https://github\.com/[A-Za-z0-9][A-Za-z0-9-]*/iacockpit(?:\.git)?", origin):
        return "https"
    path = Path(origin)
    if (origin.startswith(("//", "\\\\")) or not path.is_absolute()
            or any(ord(char) < 32 for char in origin) or path.resolve() != path
            or path.is_relative_to(repository) or repository.is_relative_to(path)):
        raise ValueError("Invalid local origin")
    return "file"


def valid_sha(value):
    return bool(re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", value) and value.strip("0"))


def valid_ref(value):
    return (re.fullmatch(r"refs/heads/[A-Za-z0-9_][A-Za-z0-9_./-]*", value)
            and ".." not in value and not value.endswith(".")
            and all(part and not part.startswith(".") and not part.endswith(".lock")
                    for part in value.split("/")))


def sync_refs(refs):
    refs = refs if MASTER in refs else (*refs, MASTER)
    if len(refs) > 64:
        raise ValueError("Too many synchronized refs")
    names = {ref.lower() for ref in refs}
    for ref in refs:
        if (len(ref) > 200 or not valid_ref(ref) or len(names) != len(refs)
                or any(ntpath.isreserved(part) for part in ref.split("/"))
                or any(other.startswith(ref.lower() + "/") for other in names)):
            raise ValueError("Invalid synchronized ref")
    return refs


def valid_target(ref, sha, target, tip):
    if target == "" and tip == "":
        return True
    return bool(target != ref and valid_ref(target) and valid_sha(tip) and len(sha) == len(tip))


@dataclass(frozen=True)
class Config:
    repository: Path
    refs: tuple[str, ...]
    state: Path
    poll_seconds: int = 2
    alias: str = "iacockpit"
    port: int = 18080
    target: str | None = None
    origin: str | None = None

    def target_tip(self, ref=None):
        if self.target is None or ref == MASTER:
            return "", ""
        git = git_directory(self.repository)
        sha = read_ref(git, self.target, packed_refs(git, (self.target,)))
        if not sha or not valid_sha(sha):
            raise ValueError("Missing or invalid target")
        return self.target, sha

    @property
    def key(self):
        path = os.path.normcase(str(self.repository))
        if self.origin is None:
            return path
        return path + "|" + hashlib.sha256(self.origin.encode()).hexdigest()

    def job(self, ref):
        if ref not in self.refs:
            raise ValueError("Unauthorized ref")
        return JOBS[self.alias]["master" if ref == MASTER else "branches"]

    @classmethod
    def read(cls, path, *, offline=False):
        path = path.resolve(strict=True)
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        repo = (path.parent / data.pop("repository")).resolve(strict=not offline)
        refs = data.pop("refs")
        if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
            raise ValueError("Invalid refs")
        config = cls(repo, tuple(refs), path.parent / "admissions.sqlite3", **data)
        if (not config.refs or len(set(config.refs)) != len(config.refs)
                or path.is_relative_to(repo) or Path(__file__).resolve().is_relative_to(repo)
                or path.is_relative_to(Path(__file__).resolve().parents[1])):
            raise ValueError("Invalid trust boundary or refs")
        if "origin" in data:
            validate_origin(config.origin, repo)
            if config.alias != "iacockpit" or config.target not in (None, MASTER):
                raise ValueError("Invalid synchronized repository or target")
            config = replace(config, refs=sync_refs(config.refs), target=MASTER)
        else:
            for ref in config.refs:
                if not valid_ref(ref) or len(ref) > 200:
                    raise ValueError("Invalid job")
            if config.target is not None and config.target != MASTER:
                if not offline or not isinstance(config.target, str) or not valid_ref(config.target):
                    raise ValueError("Invalid target ref")
            if MASTER in config.refs and config.target is None:
                config = replace(config, target=MASTER)
        if config.alias != "iacockpit" or set(JOBS) != {"iacockpit"}:
            raise ValueError("Invalid repository")
        for jobs in JOBS.values():
            if set(jobs) != {"branches", "master"} or jobs["branches"] == jobs["master"]:
                raise ValueError("Invalid job roles")
            for name in jobs.values():
                if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", name):
                    message = "Invalid job name in jobs.json: expected [a-zA-Z0-9_-]{1,64}"
                    print(message, file=sys.stderr)
                    raise ValueError(message)
        for value, maximum in [(config.poll_seconds, 30), (config.port, 65535)]:
            if type(value) is not int or not 1 <= value <= maximum:
                raise ValueError("Invalid setting")
        if not offline:
            git_directory(repo)
        return config


JOBS = json.loads(Path(__file__).with_name("jenkins").joinpath("jobs.json").read_bytes())


def child(directory, name):
    # Match the exact spelling even on case-insensitive filesystems.
    with os.scandir(directory) as entries:
        for entry in entries:
            if entry.name == name:
                path = Path(entry.path)
                if path.is_symlink() or path.is_junction():
                    raise ValueError("Linked Git metadata")
                return path
    return None


def git_directory(repo):
    if repo.resolve(strict=True) != repo:
        raise ValueError("Repository path changed")
    git = child(repo, ".git")
    if not git or not git.is_dir() or not child(git, "refs") or child(git, "reftable"):
        raise ValueError("Expected an ordinary Git clone")
    return git


def packed_refs(git, refs) -> dict[str, bytes]:
    packed: dict[str, bytes] = {}
    file = child(git, "packed-refs")
    if file:
        if not file.is_file():
            raise ValueError("Invalid packed refs file")
        allowed = {ref.encode(): ref for ref in refs}
        with file.open("rb") as stream:
            for line in stream:
                sha, _, ref = line.rstrip(b"\r\n").partition(b" ")
                if ref in allowed:
                    packed[allowed[ref]] = sha
    return packed


def loose_path(git: Path, ref: str) -> Path | None:
    current = git
    for part in ref.split("/"):
        if not current.is_dir():
            return None
        entry = child(current, part)
        if entry is None:
            return None
        current = entry
    return current


def read_loose(path: Path) -> str | None:
    mode = path.stat().st_mode
    if stat.S_ISDIR(mode):
        return None
    if not stat.S_ISREG(mode):
        raise ValueError("Invalid ref file")
    with path.open("rb") as stream:
        data = stream.read(80)
    if len(data) == 80:
        raise ValueError("Oversized ref")
    return data.rstrip(b"\r\n").decode("ascii")


def read_ref(git: Path, ref: str, packed: dict[str, bytes] | None) -> str | None:
    previous = packed.get(ref) if packed is not None else None
    for _ in range(2):
        try:
            path = loose_path(git, ref)
            if path is not None:
                try:
                    return read_loose(path)
                except FileNotFoundError:
                    # Compaction can remove the file between lookup and stat or open.
                    pass

            if packed is None:
                return None
            # Git publishes packed-refs before removing the loose file.
            # Confirm a changed tip and check for a new loose override.
            fresh: bytes | None = packed_refs(git, (ref,)).get(ref)
            if fresh == previous and loose_path(git, ref) is None:
                if fresh is None:
                    return None
                return fresh.decode("ascii")
            previous = fresh
        except FileNotFoundError:
            continue
    raise ValueError("Unstable Git ref")


def report_rejection(ref):
    print("Rejected local ref", ref, file=sys.stderr, flush=True)


def revisions(config, on_reject=report_rejection):
    git = git_directory(config.repository)
    try:
        packed = packed_refs(git, config.refs)
    except (ValueError, OSError):
        on_reject("packed-refs")
        packed = None
    for ref in config.refs:
        try:
            sha = read_ref(git, ref, packed)
            if sha is None:
                continue
            if not valid_sha(sha):
                raise ValueError("Invalid or symbolic ref")
        except (ValueError, OSError):
            on_reject(ref)
            continue
        yield ref, sha
