"""Private, immutable recovery generations and a single atomic publication point."""
import hashlib
import json
import os
import re
import stat
import subprocess
import tarfile
from datetime import datetime
from pathlib import Path, PurePosixPath
from uuid import uuid4


class RecoveryError(ValueError):
    """A fixed diagnostic safe for display on the operator's terminal."""


def require(condition, reason):
    if not condition:
        raise RecoveryError(reason)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def separate(root, locations):
    require(root.is_absolute() and root.resolve() == root, "Unexpected recovery path")
    for location in locations:
        other = Path(location).resolve()
        require(not root.is_relative_to(other) and not other.is_relative_to(root),
                "Recovery storage overlaps a shared location")


# Python 3.13 mkdir(0700) grants inheritable full control to OWNER RIGHTS,
# SYSTEM and Administrators. Validate existing directories and imported files too.
CHECK_ACL = """
$ErrorActionPreference = 'Stop'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$trusted = @($user, 'S-1-5-18', 'S-1-5-32-544')
foreach ($path in ($env:IAC_PRIVATE_PATHS | ConvertFrom-Json)) {
    $acl = Get-Acl -LiteralPath $path
    if ($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $user) {exit 1}
    $rules = $acl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
    if (!$rules.Count) {exit 1}
    foreach ($rule in $rules) {
        if ($rule.AccessControlType -eq 'Allow' -and
            ($trusted + 'S-1-3-4') -notcontains $rule.IdentityReference.Value) {exit 1}
    }
}
"""


def private(*paths):
    for path in paths:
        info = path.lstat()
        require(path.resolve() == path and (stat.S_ISDIR(info.st_mode) or
                (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)), "Unexpected recovery entry")
        if os.name != "nt":
            require(info.st_uid == os.getuid() and not info.st_mode & 0o077, "Private access required")
    if os.name == "nt":
        env = dict(os.environ, IAC_PRIVATE_PATHS=json.dumps(list(map(str, paths))))
        result = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", CHECK_ACL],
                                env=env, capture_output=True, timeout=15)
        require(result.returncode == 0, "Private Windows access required")


def initialize(root, locations):
    require(not any(os.getenv(key) for key in ("JENKINS_HOME", "JENKINS_URL", "IACOCKPIT_TEST_ATTEMPT")),
            "Personal recovery is unavailable in CI or TEST")
    separate(root, locations)
    root.mkdir(mode=0o700, exist_ok=True)
    private(root)


def create_file(path):
    return os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_BINARY", 0),
                             0o600), "wb")


def write_json(path, value):
    with create_file(path) as output:
        output.write(json.dumps(value, sort_keys=True, indent=2).encode())
        output.flush()
        os.fsync(output.fileno())


def inventory(path):
    """Compare file contents and modes independently of tar order and access times."""
    entries = {}
    with tarfile.open(path, "r:") as archive:
        for item in archive:
            name = PurePosixPath(item.name)
            require(not name.is_absolute() and ".." not in name.parts and str(name) not in entries
                    and (item.isdir() or item.isfile()), "Unsupported catalog entry")
            require(not (item.isfile() and name.name == ".git") and name.name != "commondir"
                    and name.parts[-3:] != ("objects", "info", "alternates"),
                    "Catalog must contain its own Git history")
            entry = dict(mode=item.mode, directory=item.isdir())
            if item.isfile():
                with archive.extractfile(item) as stream:
                    entry.update(size=item.size, sha256=hashlib.file_digest(stream, "sha256").hexdigest())
            entries[str(name)] = entry
    require(entries.get(".", {}).get("directory"), "Missing catalog root")
    return entries


def generation(root):
    directory = root / uuid4().hex
    directory.mkdir(mode=0o700)
    private(directory)
    return directory


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def same_json(actual, expected):
    # Preserve JSON types even when Python considers numeric values equal.
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def validate_metadata(data):
    created = data.get("created")
    require(matches(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|\+00:00)",
                    created), "Invalid UTC creation time")
    try:
        datetime.fromisoformat(created)
    except ValueError:
        raise RecoveryError("Invalid UTC creation time") from None
    require(data.get("excluded") == ["runtime environment", "images", "logs", "CI and TEST", "cluster roles"],
            "Invalid recovery exclusions")
    app = data.get("application")
    require(isinstance(app, dict) and matches("sha256:[0-9a-f]{64}", app.get("image")),
            "Invalid application image")
    if "source" in app:
        require(set(app) == {"source", "image"} and app["source"] == "compose", "Invalid Compose provenance")
    else:
        require(set(app) == {"revision", "package", "image"} and matches("[0-9a-f]{40}", app["revision"])
                and matches("[0-9a-f]{64}", app["package"]), "Invalid promotion provenance")


def validate(directory, digest):
    manifest = directory / "manifest.json"
    dump = directory / "postgres.dump"
    catalog = directory / "catalog.tar"
    private(directory, manifest, dump, catalog)
    require(sha256(manifest) == digest, "Changed manifest")
    data = json.loads(manifest.read_bytes())
    require(isinstance(data, dict) and type(data.get("format")) is int and data["format"] == 1
            and matches("[0-9a-f]{32}", data.get("generation")) and data["generation"] == directory.name,
            "Incompatible generation")
    validate_metadata(data)
    require(data.get("files") == {p.name: sha256(p) for p in (dump, catalog)}, "Changed recovery file")
    require(same_json(data.get("catalog"), inventory(catalog)), "Changed catalog")
    return data


def publish(directory, digest):
    pending = directory / "verified.tmp"
    write_json(pending, dict(generation=directory.name, sha256=digest))
    pending.replace(directory.parent / "verified.json")


def latest(root):
    pointer = root / "verified.json"
    private(pointer)
    reference = json.loads(pointer.read_bytes())
    require(re.fullmatch("[0-9a-f]{32}", reference["generation"]), "Invalid generation")
    directory = root / reference["generation"]
    return directory, validate(directory, reference["sha256"])
