"""Observe Git's files backend without loading any repository configuration."""

import json
import os
import re
import stat
import sys
from dataclasses import dataclass
from pathlib import Path


def valid_sha(value):
    return bool(re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", value) and value.strip("0"))


def valid_ref(value):
    return (re.fullmatch(r"refs/heads/[A-Za-z0-9_][A-Za-z0-9_./-]*", value)
            and ".." not in value and not value.endswith(".")
            and all(part and not part.startswith(".") and not part.endswith(".lock")
                    for part in value.split("/")))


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

    def target_tip(self):
        if self.target is None:
            return "", ""
        git = git_directory(self.repository)
        sha = read_ref(git, self.target, packed_refs(git, (self.target,)))
        if not sha or not valid_sha(sha):
            raise ValueError("Missing or invalid target")
        return self.target, sha

    @property
    def key(self):
        return os.path.normcase(str(self.repository))

    def job(self, ref):
        if ref not in self.refs:
            raise ValueError("Unauthorized ref")
        return JOBS[self.alias][ref]

    @classmethod
    def read(cls, path, *, offline=False):
        path = path.resolve(strict=True)
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        repo = (path.parent / data.pop("repository")).resolve(strict=not offline)
        config = cls(repo, tuple(data.pop("refs")), path.parent / "admissions.sqlite3", **data)
        if (not config.refs or len(set(config.refs)) != len(config.refs)
                or path.is_relative_to(repo) or Path(__file__).resolve().is_relative_to(repo)
                or path.is_relative_to(Path(__file__).resolve().parents[1])):
            raise ValueError("Invalid trust boundary or refs")
        for ref in config.refs:
            if not valid_ref(ref) or ref not in JOBS[config.alias]:
                raise ValueError("Invalid job")
        if config.target is not None and (not isinstance(config.target, str)
                                          or not valid_ref(config.target) or config.target in config.refs):
            raise ValueError("Invalid target ref")
        for jobs in JOBS.values():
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
