"""Import precomputed inspections into inspect_index from a trusted external directory.

Copy this standalone file beside an independently issued approval.json and
{reference,candidate}-reports/inventory.json with their source files. Approval
binds the exact request, jdk (25), environment and dependencies digests,
inventories (side to SHA-256), and markers (jdk, qodana and ide maps from
canonical absolute file paths to SHA-256). Pin JAVA_HOME/release and both
java and javac under bin. Pin the IntelliJ IDEA or PyCharm launcher, the
Qodana launcher (or its own bundled IDE launcher) and relevant plugin,
profile and runtime files. File checks do not prove live engine readiness.
Protect this directory and the consumer cache against untrusted writes.
Only inspect_index can validate report semantics and decide the result.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import sys

HOME = Path(__file__).parent
SIDES = ("reference", "candidate")


def require(condition):
    if not condition:
        raise ValueError("Invalid inspection evidence")


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def decode(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)


def local(path):
    require(path.is_absolute() and ".." not in path.parts)
    require(not path.drive.startswith("\\") and ":" not in str(path)[len(path.drive):])
    if hasattr(os.path, "isreserved"):
        require(not os.path.isreserved(path))
    return path.resolve(strict=True)


def regular(path):
    require(local(path) == path and not path.is_symlink())
    require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_size > 0)
    return path


def checked(path, expected):
    data = regular(path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected)
    return data


def launcher(path, data):
    header = data[:64]
    if path.suffix.lower() == ".exe":
        if len(header) != 64 or not header.startswith(b"MZ"):
            return False
        offset = int.from_bytes(header[60:64], "little")
        return data[offset:offset + 4] == b"PE\0\0"
    if path.suffix.lower() in (".cmd", ".bat"):
        return header.lower().startswith(b"@echo off")
    return header.startswith((b"\x7fELF", b"#!"))


def check_tools(markers):
    require(markers.keys() == {"jdk", "qodana", "ide"})
    home = local(Path(os.environ["JAVA_HOME"]))
    release = home / "release"
    binaries = {home / "bin" / (name + ".exe" if os.name == "nt" else name) for name in ("java", "javac")}
    require(binaries | {release} <= set(map(Path, markers["jdk"])))
    seen = set()
    for kind, group in markers.items():
        found = False
        for name, expected in group.items():
            path = Path(name)
            require(path not in seen)
            seen.add(path)
            if path == release:
                data = checked(path, expected).decode("utf-8")
                versions = re.findall(r'^JAVA_VERSION="([^"]*)"\r?$', data, re.M)
                require(len(versions) == 1 and re.fullmatch(r"25(?:\.\d+)*(?:[-+][\w.+-]+)?", versions[0]))
            elif path in binaries:
                require(launcher(path, checked(path, expected)))
            elif kind != "jdk" and re.fullmatch(r"(idea|pycharm|qodana)(64)?(\.(exe|sh|bat|cmd))?", path.name, re.I):
                require(kind == "qodana" or not path.name.lower().startswith("qodana"))
                require(launcher(path, checked(path, expected)))
                found = True
            else:
                with regular(path).open("rb") as stream:
                    require(hashlib.file_digest(stream, "sha256").hexdigest() == expected)
        require(kind == "jdk" or found)


def inventory(side, request, approved, inspect):
    folder = HOME / (side + "-reports")
    raw = checked(folder / "inventory.json", approved)
    data = decode(raw)
    state = request[side]
    require(data["complete"] is True and data["profile"] == request["profile"])
    require(all(data[key] == state[key] for key in ("revision", "fingerprint")))
    require(sorted(data["required"]) == state["covered"])
    plan = dict(required=data["required"], ideRequired=data["ideRequired"], sources=[])
    if inspect:
        output = Path(side + "-reports")
        output.mkdir()
    names = {"inventory.json"}
    for source in data["sources"]:
        name = source["file"]
        require(re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\.json", name))
        require(name.casefold() not in names)
        names.add(name.casefold())
        piece = checked(folder / name, source["sha256"])
        plan["sources"].append({k: source[k] for k in ("kind", "engine", "version", "command", "covered")})
        if inspect:
            with (output / name).open("xb") as stream:
                stream.write(piece)
    if inspect:
        with (output / "inventory.json").open("xb") as stream:
            stream.write(raw)
    return plan


def run(phase, request):
    require(phase in ("plan", "inspect"))
    regular(Path(__file__))
    raw = regular(HOME / "approval.json").read_bytes()
    approval = decode(raw)
    require(approval["request"] == request)
    require(type(approval["jdk"]) is int and approval["jdk"] == 25)
    for field in ("environment", "dependencies"):
        require(re.fullmatch("[a-f0-9]{64}", approval[field]))
    check_tools(approval["markers"])
    hashes = approval["inventories"]
    require(hashes.keys() == set(SIDES))
    # Bind even a reissued inventory with unchanged rules to a fresh cache key.
    plan = dict(jdk=25, dependencies=approval["dependencies"], environment=approval["environment"],
                inventories=hashes, approvalSha256=hashlib.sha256(raw).hexdigest())
    for side in SIDES:
        plan[side] = inventory(side, request, hashes[side], phase == "inspect")
    return plan if phase == "plan" else hashes


if __name__ == "__main__":
    try:
        _, command = sys.argv
        print(json.dumps(run(command, decode(sys.stdin.buffer.read())), allow_nan=False))
    except (OSError, ValueError, LookupError, TypeError, AttributeError, RecursionError, RuntimeError):
        sys.exit(2)
