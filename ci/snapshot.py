"""Read raw Git objects without loading candidate configuration or attributes."""

import hashlib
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


def snapshot(repo, sha):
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
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="")
    algorithm = "sha1" if len(sha) == 40 else "sha256"
    buffer = io.BytesIO()
    with tempfile.TemporaryDirectory() as scratch:
        subprocess.run(["git", "init", "--quiet", "--bare", "--template=", "--object-format=" + algorithm],
                       cwd=scratch, env=env, check=True, timeout=10)
        env.update(GIT_DIR=str(Path(scratch)), GIT_OBJECT_DIRECTORY=str(objects))
        with subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch"],
                              cwd=scratch, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as git:
            timer = Timer(60, git.kill)
            timer.start()
            try:
                with tarfile.open(fileobj=buffer, mode="w") as archive:
                    reader = Archive(git, archive)
                    commit = reader.read(sha.encode(), b"commit")
                    tree = commit.split(b"\n", 1)[0].removeprefix(b"tree ")
                    if len(tree) != len(sha) or not valid_sha(tree.decode("ascii")):
                        raise ValueError("Invalid root tree")
                    reader.tree(tree)
            finally:
                git.kill()
                timer.cancel()
    return buffer.getvalue()
