"""Validate the independent authority and resolve requests against the host originals."""

from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time

from tools.diagnostics import unique_object

from . import issuer_identity, observations, promotion, review
from .client import Jenkins
from .evidence import check_archive_file
from .source import Config, MASTER, valid_sha

AUTHORITY = Path("C:/ProgramData/IACockpit/attestation" if os.name == "nt" else "/etc/iacockpit/attestation")
LIMIT = 8192
SHA256 = re.compile("[0-9a-f]{64}")
FIELDS = ("installationSha256", "attempt", "job", "build", "requestedSha", "targetSha",
          "testedSha", "manifestSha256", "packageSha256")
digest = observations.digest


class MissingMandate(Exception):
    """Distinguish an unprovisioned authority from a failed verification."""


def now():
    return time.time_ns() // 1_000_000


def require(condition):
    if not condition:
        raise ValueError("Invalid attestation inputs")


def read_file(path, limit=LIMIT):
    require(path.resolve(strict=True) == path)
    check_archive_file(path, limit)
    with path.open("rb") as stream:
        require(os.path.samestat(path.lstat(), os.fstat(stream.fileno())))
        data = stream.read(limit + 1)
        require(len(data) <= limit and os.path.samestat(path.lstat(), os.fstat(stream.fileno())))
    return data


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)


def _check_authority_acl(files):
    # The issuer must not be a writer or the owner of the independent authority.
    if os.name == "nt":
        script = """
        $ErrorActionPreference = 'Stop'
        $admins = 'S-1-5-32-544', 'S-1-5-18'
        $id = [Security.Principal.WindowsIdentity]::GetCurrent()
        if ($id.User.Value -in $admins -or
            ([Security.Principal.WindowsPrincipal]$id).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
            exit 1
        }
        foreach ($name in '..', '.', """ + ", ".join("'" + path.name + "'" for path in files) + """) {
            $acl = Get-Acl -LiteralPath $name
            $sid = [Security.Principal.SecurityIdentifier]
            if ($acl.GetOwner($sid).Value -notin $admins) { exit 1 }
            $rules = $acl.GetAccessRules($true, $true, $sid)
            if (!$rules.Count) { exit 1 }
            foreach ($rule in $rules) {
                if ($rule.AccessControlType -eq 'Allow' -and $rule.IdentityReference.Value -notin $admins -and
                    ([int]$rule.FileSystemRights -band 0x500d0156)) { exit 1 }
            }
        }
        """
        issuer_identity._run(issuer_identity.SYSTEM / "WindowsPowerShell/v1.0/powershell.exe",
                             "-NoProfile", "-NonInteractive", "-Command", script, cwd=AUTHORITY)
    else:
        require(os.geteuid() != 0)
        for path in (AUTHORITY.parent, AUTHORITY, *files):
            info = path.lstat()
            require(info.st_uid == 0 and not info.st_mode & 0o022 and not os.access(path, os.W_OK))


def check_window(document):
    start, end = document["issuedAtMs"], document["expiresAtMs"]
    require(type(start) is int and type(end) is int and start <= now() < end)


class PromotionRegistry:
    """Open only existing, current admissions. Never run Registry's migrations."""

    def __init__(self, config):
        self.config = config
        self.client = Jenkins(config, None)

    @contextmanager
    def transaction(self, write):
        config = self.config
        require(not write and config.state.resolve(strict=True) == config.state)
        check_archive_file(config.state, 2**63 - 1)
        with closing(sqlite3.connect(config.state.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            db.execute("BEGIN")
            require(db.execute("PRAGMA user_version").fetchone()[0] == 7
                    and db.execute("SELECT path,alias,port FROM control").fetchmany(2)
                    == [(config.key, config.alias, config.port)])
            db.row_factory = sqlite3.Row
            yield db


def check_binding(binding, installation):
    observations.fields(binding, "pr", "contextSha256", *FIELDS)
    require(binding["installationSha256"] == installation
            and re.fullmatch("[a-f0-9]{32}", binding["attempt"])
            and re.fullmatch("[A-Za-z0-9_-]{1,64}", binding["job"])
            and all(type(binding[k]) is int and binding[k] > 0 for k in ("pr", "build"))
            and all(valid_sha(binding[k]) for k in ("requestedSha", "targetSha", "testedSha"))
            and all(SHA256.fullmatch(binding[k]) for k in ("contextSha256", "manifestSha256", "packageSha256")))


class Policy:
    def __init__(self, path, identity):
        self.path = path
        self.identity = identity
        if not (AUTHORITY / "mandate.json").exists(follow_symlinks=False):
            raise MissingMandate()
        self.config = self.read_config()
        self.registry = PromotionRegistry(self.config)
        self.installation = promotion.installation(self.config)
        self.credentials = {name: read_file(identity / name, 65536) for name in issuer_identity.FILES}
        self.ca = hashlib.sha256(self.credentials["ca.pem"]).hexdigest()
        self.mandate = self.authorize()
        self.ledger = identity / "requests.sqlite3"

    def read_config(self):
        json.loads(read_file(self.path, 65536).decode("utf-8-sig"), object_pairs_hook=unique_object)
        config = Config.read(self.path)
        require(config.target == MASTER and not self.identity.is_relative_to(config.repository)
                and not AUTHORITY.is_relative_to(config.repository)
                and not AUTHORITY.is_relative_to(promotion.CONTROL_ROOT))
        return config

    def authorize(self, binding=None):
        path = AUTHORITY / "mandate.json"
        if not path.exists(follow_symlinks=False):
            raise MissingMandate()
        require(AUTHORITY.resolve(strict=True) == AUTHORITY
                and all(read_file(self.identity / name, 65536) == data for name, data in self.credentials.items())
                and not (AUTHORITY / "revoked.json").exists(follow_symlinks=False)
                and not (self.identity / "revoked.json").exists(follow_symlinks=False))
        files = [path]
        if binding:
            decision = AUTHORITY / (binding["attempt"] + ".json")
            if decision.exists(follow_symlinks=False):
                files.append(decision)
        before = [file.lstat() for file in files]
        for file in files:
            check_archive_file(file, LIMIT)
        _check_authority_acl(files)
        mandate = decode(read_file(path))
        export = decode(read_file(files[1])) if len(files) == 2 else None
        require(all(os.path.samestat(info, file.lstat()) and info.st_mtime_ns == file.lstat().st_mtime_ns
                    for info, file in zip(before, files))
                and not (AUTHORITY / "revoked.json").exists(follow_symlinks=False))
        observations.fields(mandate, "purpose", "repository", "target", "installationSha256", "caSha256",
                            "qualified", "issuedAtMs", "expiresAtMs")
        require(mandate["purpose"] == "strict-attestation-v1" and mandate["qualified"] is True
                and mandate["repository"] == self.config.key and mandate["target"] == MASTER
                and mandate["installationSha256"] == self.installation == promotion.installation(self.config)
                and mandate["caSha256"] == self.ca
                and self.read_config() == self.config)
        with self.registry.transaction(False):
            check_window(mandate)
        if binding is None:
            return mandate
        require(mandate == self.mandate)
        if len(files) == 1:
            return None
        state = export["state"]
        require(state in ("ACTIVE", "DENIED", "REVOKED"))
        extra = ["reviewSha256"] if state == "ACTIVE" else []
        observations.fields(export, "mandateSha256", "binding", "state", "issuedAtMs", "expiresAtMs", *extra)
        check_window(export)
        require(export["issuedAtMs"] >= mandate["issuedAtMs"] and export["mandateSha256"] == digest(mandate)
                and digest(export["binding"]) == digest(binding))
        if state == "ACTIVE":
            require(SHA256.fullmatch(export["reviewSha256"]))
        return export

    @contextmanager
    def requests(self):
        for suffix in ("", "-journal", "-wal", "-shm"):
            path = self.ledger.with_name(self.ledger.name + suffix)
            if path.exists(follow_symlinks=False):
                check_archive_file(path, 2**63 - 1)
        with closing(sqlite3.connect(self.ledger, timeout=1)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS requests(
                attempt TEXT PRIMARY KEY, key TEXT UNIQUE, binding TEXT NOT NULL, approved TEXT, refusal TEXT)""")
            yield db

    def verify_originals(self, binding, approved):
        with self.registry.transaction(False) as db:
            row = db.execute("SELECT * FROM attempts WHERE id=?", (binding["attempt"],)).fetchone()
            require(row and row["target_ref"] == MASTER and row["ref"] != MASTER)
        result, _ = promotion.decision(self.registry, row, approved)
        require(result == "PASS")
        # decision compares this hash-pinned review against the reconstructed host context.
        document = review.read_review(self.config.state.parent, row["id"], approved)
        context = document["context"]
        require(digest(context) == binding["contextSha256"] and all(context[k] == binding[k] for k in FIELDS))

    def resolve(self, key, binding=None):
        require(SHA256.fullmatch(key))
        if binding is not None:
            check_binding(binding, self.installation)
            require(digest(binding) == key)
            export = self.authorize(binding)
        with self.requests() as db:
            if binding is not None:
                db.execute("INSERT OR IGNORE INTO requests(attempt,key,binding) VALUES (?,?,?)",
                           (binding["attempt"], key, json.dumps(binding)))
            row = db.execute("SELECT binding,approved,refusal FROM requests WHERE key=?", (key,)).fetchone()
            require(row)
            stored = json.loads(row[0], object_pairs_hook=unique_object)
            check_binding(stored, self.installation)
            require(digest(stored) == key)
        if binding is None:
            binding = stored
            export = self.authorize(binding)
        if row[2]:
            require(row[2] in ("DENIED", "REVOKED"))
            return dict(binding=binding, state=row[2])
        if export is None:
            return dict(binding=binding, state="PENDING")
        approved = export.get("reviewSha256")
        if export["state"] == "ACTIVE":
            require(row[1] in (None, approved))
            self.verify_originals(binding, approved)
            current = self.authorize(binding)
            require(current and (current == export or current["state"] in ("DENIED", "REVOKED")))
            export = current
        with self.requests() as db:
            if export["state"] != "ACTIVE":
                db.execute("UPDATE requests SET refusal=? WHERE key=?", (export["state"], key))
                return dict(binding=binding, state=export["state"])
            require(db.execute("""UPDATE requests SET approved=? WHERE key=? AND attempt=?
                                  AND refusal IS NULL AND (approved IS NULL OR approved=?)""",
                               (approved, key, binding["attempt"], approved)).rowcount == 1)
        return dict(binding=binding, state="ACTIVE", reviewSha256=approved, deadline=export["expiresAtMs"])
