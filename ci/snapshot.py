"""Read raw Git objects without loading candidate configuration or attributes."""

import hashlib
from contextlib import contextmanager
import io
import ntpath
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
from threading import Timer

from .source import child, git_directory, valid_sha

MIB = 1024 * 1024
EXCLUDED = {".git", ".gradle", "node_modules", "dist", "build"}


def validate_path(name, seen):
    key = name.lower()
    if (len(name) > 512 or name.count("/") > 32 or key in seen or
            any(not re.fullmatch(r"[a-z0-9._@+-]{1,200}", part)
                or part.endswith(".") or part in EXCLUDED or ntpath.isreserved(part)
                for part in key.split("/"))):
        raise ValueError("Unsafe Git entry")
    seen.add(key)


class Archive:
    def __init__(self, process, archive):
        self.process = process
        self.archive = archive
        self.remaining = 64 * MIB
        self.seen = set()

    def read(self, oid, kind):
        self.process.stdin.write(oid + b"\n")
        self.process.stdin.flush()
        actual, category, length = self.process.stdout.readline(128).split()
        size = int(length)
        self.remaining -= size
        if actual != oid or category != kind or not 0 <= size <= 16 * MIB or self.remaining < 0:
            raise ValueError("Invalid or oversized object")
        content = self.process.stdout.read(size)
        algorithm = "sha1" if len(oid) == 40 else "sha256"
        digest = hashlib.new(algorithm, kind + b" " + length + b"\0" + content)
        if digest.hexdigest().encode() != oid or self.process.stdout.read(1) != b"\n":
            raise ValueError("Git object integrity failure")
        return content

    def tree(self, oid, prefix=""):
        entries = self.read(oid, b"tree")
        offset = 0
        while offset < len(entries):
            if len(self.seen) >= 10000:
                raise ValueError("Too many entries")
            end = entries.index(0, offset)
            mode, name = entries[offset:end].decode("ascii").split(" ", 1)
            offset = end + 1 + len(oid) // 2
            target = entries[end + 1:offset].hex().encode()
            if "/" in name or offset > len(entries):
                raise ValueError("Malformed tree")
            path = prefix + name
            validate_path(path, self.seen)
            if mode == "40000":
                self.tree(target, path + "/")
            elif mode in ("100644", "100755"):
                data = self.read(target, b"blob")
                info = tarfile.TarInfo(path)
                info.mode = int(mode, 8) & 0o777
                info.size = len(data)
                self.archive.addfile(info, io.BytesIO(data))
            else:
                raise ValueError("Unsupported Git mode")


@contextmanager
def isolated_git(repo, sha):
    objects = child(git_directory(repo), "objects")
    if not valid_sha(sha) or not objects or not objects.is_dir():
        raise ValueError("Invalid object source")
    scanned = 0
    for folder in ("info", "pack", *(f"{i:02x}" for i in range(256))):
        directory = objects / folder
        if directory.is_symlink() or directory.is_junction():
            raise ValueError("Linked object directory")
        if directory.is_dir():
            with os.scandir(directory) as entries:
                for entry in entries:
                    scanned += 1
                    if (scanned > 250000 or entry.is_symlink() or entry.is_junction()
                            or entry.name.lower().endswith("alternates")):
                        raise ValueError("Unsupported object source")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
               GIT_ATTR_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1")
    algorithm = "sha1" if len(sha) == 40 else "sha256"
    with tempfile.TemporaryDirectory() as scratch:
        subprocess.run(["git", "init", "--quiet", "--bare", "--template=", "--object-format=" + algorithm],
                       cwd=scratch, env=env, check=True, timeout=10)
        if os.pathsep in str(objects) or str(objects).startswith('"'):
            raise ValueError("Ambiguous object source")
        # All new objects belong to scratch. Disable untrusted commit-graph acceleration.
        env.update(GIT_DIR=str(Path(scratch)), GIT_ALTERNATE_OBJECT_DIRECTORIES=str(objects))
        yield scratch, env


def extract(scratch, env, sha):
    buffer = io.BytesIO()
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=scratch, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as git:
        timer = Timer(60, git.kill)
        timer.start()
        try:
            with tarfile.open(fileobj=buffer, mode="w") as archive:
                reader = Archive(git, archive)
                commit = reader.read(sha.encode(), b"commit")
                headers = commit.partition(b"\n\n")[0].split(b"\n")
                tree = headers[0].removeprefix(b"tree ").decode("ascii")
                if len(tree) != len(sha) or not valid_sha(tree):
                    raise ValueError("Invalid root tree")
                parents = [line[7:].decode("ascii") for line in headers if line.startswith(b"parent ")]
                if any(len(parent) != len(sha) or not valid_sha(parent) for parent in parents):
                    raise ValueError("Invalid commit parent")
                reader.tree(tree.encode())
        finally:
            git.kill()
            timer.cancel()
    return buffer.getvalue(), tree, parents


def snapshot(repo, sha):
    with isolated_git(repo, sha) as (scratch, env):
        return extract(scratch, env, sha)[0]


class MergeConflict(ValueError):
    """Git could not produce a clean combined tree."""


def merge_commit(tree, target, source):
    identity = "CI <ci@example.invalid> 1700000000 +0000"
    return (f"tree {tree}\nparent {target}\nparent {source}\n"
            f"author {identity}\ncommitter {identity}\n\nCI candidate\n").encode("ascii")


def merge_sha(tree, target, source):
    content = merge_commit(tree, target, source)
    return hashlib.new("sha1" if len(source) == 40 else "sha256",
                       f"commit {len(content)}\0".encode() + content).hexdigest()


def candidate(repo, source, target, combined):
    if not target and not combined:
        with isolated_git(repo, source) as (scratch, env):
            archive, tree, parents = extract(scratch, env, source)
            return archive, dict(testedSha=source, tree=tree, mode="source", parents=parents)
    if not valid_sha(target) or len(target) != len(source):
        raise ValueError("Invalid target SHA")
    with isolated_git(repo, source) as (scratch, env):
        def run(*args, data=None):
            return subprocess.run(["git", "-c", "core.commitGraph=false", "-c", "core.attributesFile=" + os.devnull,
                                   *args], input=data, cwd=scratch, env=env, capture_output=True, timeout=60)

        base = run("merge-base", target, source)
        if combined or base.returncode != 1:
            base.check_returncode()
        ancestor = base.stdout.strip().decode("ascii")
        if not combined:
            archive, tree, parents = extract(scratch, env, source)
            mode = "fast-forward" if ancestor == target else "source"
            return archive, dict(testedSha=source, tree=tree, mode=mode, parents=parents)
        if ancestor == target:
            raise ValueError("Unexpected second pass")
        if ancestor == source:
            archive, tree, parents = extract(scratch, env, target)
            return archive, dict(testedSha=target, tree=tree, mode="target", parents=parents)
        result = run("merge-tree", "--write-tree", "--no-messages", target, source)
        if result.returncode == 1:
            raise MergeConflict()
        result.check_returncode()
        tree = result.stdout.strip().decode("ascii")
        if len(tree) != len(source) or not valid_sha(tree):
            raise ValueError("Invalid merged tree")
        commit = run("hash-object", "-t", "commit", "-w", "--stdin", data=merge_commit(tree, target, source))
        commit.check_returncode()
        tested = merge_sha(tree, target, source)
        if commit.stdout.strip() != tested.encode():
            raise ValueError("Invalid merged commit")
        archive, _, _ = extract(scratch, env, tested)
        return archive, dict(testedSha=tested, tree=tree, mode="merge", parents=[target, source])
