"""Host-owned TEST deployment journal. Only an explicit 027 PASS can enqueue work."""

from contextlib import closing
from dataclasses import asdict, dataclass
import hashlib
import json
import re
import sqlite3
import subprocess
from typing import Protocol

from . import evidence, promotion, review
from .snapshot import MIB


@dataclass(frozen=True)
class Candidate:
    attempt: str
    ref: str
    requested_sha: str
    tested_sha: str
    manifest_sha256: str
    package_sha256: str
    phase: str
    review_sha256: str

    @classmethod
    def from_record(cls, item):
        return cls(**{key: item[key] for key in cls.__annotations__})

    @classmethod
    def from_pass(cls, row, details):
        proof = json.loads(details)
        promotion.check(proof["attempt"] == row["id"] and proof["requestedSha"] == row["sha"]
                        and proof["phase"] in ("source", "combined") and proof["pipeline"] == "027")
        return cls(row["id"], row["ref"], row["sha"], proof["tested"], proof["manifest"],
                   proof["package"], proof["phase"], proof["review"])


class Runtime(Protocol):
    """Resources belong to one installation and attempt. Removal must be idempotent."""

    def start(self, candidate: Candidate, package: bytes) -> str: ...
    def health(self, candidate: Candidate, url: str) -> bool: ...
    def version(self, candidate: Candidate, url: str) -> bool: ...
    def smoke(self, candidate: Candidate, url: str) -> bool: ...
    def remove(self, candidate: Candidate) -> None: ...


def configured(config):
    path = config.state.parent / "test-runtime.json"
    if not path.exists(follow_symlinks=False):
        return False
    evidence.check_archive_file(path, evidence.JSON_LIMIT)
    return True


def bind_review(db, attempt, digest):
    """Pin one independent decision per attempt across manual and watcher requests."""
    db.execute("CREATE INDEX IF NOT EXISTS test_attempts_by_ref ON attempts(ref)")
    db.execute("""CREATE TABLE IF NOT EXISTS test_reviews (
        attempt TEXT PRIMARY KEY, review_sha256 TEXT NOT NULL, status TEXT NOT NULL
    )""")
    db.execute("""INSERT INTO test_reviews VALUES (?, ?, 'WAITING') ON CONFLICT(attempt) DO NOTHING""",
               (attempt, digest))
    receipt = db.execute("SELECT * FROM test_reviews WHERE attempt=?", (attempt,)).fetchone()
    promotion.check(receipt["review_sha256"] == digest)


def approve_test(registry, row, digest):
    from .deployment_runtime import Runtime as DockerRuntime

    promotion.check(configured(registry.config) and row["pipeline"] == "027"
                    and row["ref"] in registry.config.refs)
    DockerRuntime(registry.config)  # Validate the dedicated host settings without starting Docker.
    document = review.read_review(registry.config.state.parent, row["id"], digest)
    promotion.check(document["context"]["attempt"] == row["id"])
    promotion.tips(registry.config, row)
    with registry.transaction() as db:
        promotion.check(current_attempt(db, row["ref"]) == row and registry.stops(db) == registry.generation)
        bind_review(db, row["id"], digest)


def enqueue_pass(registry, row, details, *, automatic=False):
    candidate = Candidate.from_pass(row, details)
    with registry.transaction() as db:
        if automatic:
            promotion.check(latest(registry, db, candidate) == row)
            claimed = db.execute("""UPDATE test_reviews SET status='QUEUED'
                                    WHERE attempt=? AND review_sha256=? AND status='WAITING'""",
                                 (candidate.attempt, candidate.review_sha256))
            if not claimed.rowcount:
                return
        else:
            promotion.check_observation(db, row, synchronized=registry.config.origin is not None)
            bind_review(db, candidate.attempt, candidate.review_sha256)
            db.execute("UPDATE test_reviews SET status='QUEUED' WHERE attempt=?", (candidate.attempt,))
        db.execute("""CREATE TABLE IF NOT EXISTS deployments (
            attempt TEXT PRIMARY KEY, ref TEXT NOT NULL, requested_sha TEXT NOT NULL,
            tested_sha TEXT NOT NULL, manifest_sha256 TEXT NOT NULL, package_sha256 TEXT NOT NULL,
            phase TEXT NOT NULL, review_sha256 TEXT NOT NULL, status TEXT NOT NULL,
            url TEXT, reason TEXT, cleanup INTEGER NOT NULL DEFAULT 0
        )""")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS active_test ON deployments(ref) WHERE status='ACTIVE'")
        db.execute("""INSERT INTO deployments
            (attempt, ref, requested_sha, tested_sha, manifest_sha256, package_sha256, phase, review_sha256, status)
            VALUES (:attempt, :ref, :requested_sha, :tested_sha, :manifest_sha256, :package_sha256,
                    :phase, :review_sha256, 'PENDING')
            ON CONFLICT(attempt) DO UPDATE SET status='PENDING'
            WHERE status='FAILED' AND manifest_sha256=excluded.manifest_sha256
              AND review_sha256=excluded.review_sha256
        """, asdict(candidate))
        existing = db.execute("SELECT * FROM deployments WHERE attempt=?", (candidate.attempt,)).fetchone()
        promotion.check(Candidate.from_record(existing) == candidate)


def history(registry, *, pending=False):
    with registry.transaction(False) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='deployments'").fetchone():
            return []
        condition = "WHERE status IN ('PENDING','STARTING') OR cleanup=1" if pending else ""
        return [dict(row) for row in db.execute(f"SELECT * FROM deployments {condition} ORDER BY rowid")]


def current_attempt(db, ref):
    # Admission order also distinguishes retries of the same Git SHA.
    return db.execute("SELECT * FROM attempts WHERE ref=? ORDER BY rowid DESC LIMIT 1", (ref,)).fetchone()


def latest(registry, db, candidate):
    row = current_attempt(db, candidate.ref)
    promotion.check(row and row["id"] == candidate.attempt and row["sha"] == candidate.requested_sha
                    and row["status"] == "finished" and row["result"] == "SUCCESS"
                    and registry.stops(db) == registry.generation)
    return row


def recheck(registry, candidate):
    with registry.transaction(False) as db:
        row = latest(registry, db, candidate)
    verdict, details = promotion.decision(registry, row, candidate.review_sha256)
    promotion.check(verdict == "PASS" and Candidate.from_pass(row, details) == candidate)
    return row


ERRORS = (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.SubprocessError)


def reconcile_review(registry, ref):
    with registry.transaction(False) as db:
        row = current_attempt(db, ref)
        if not row or row["status"] != "finished" or row["result"] != "SUCCESS" or row["pipeline"] != "027":
            return True
        receipt = db.execute("SELECT review_sha256 FROM test_reviews WHERE attempt=? AND status='WAITING'",
                             (row["id"],)).fetchone()
    if not receipt:
        return True
    verdict, details = promotion.decision(registry, row, receipt["review_sha256"])
    if verdict == "PASS":
        enqueue_pass(registry, row, details, automatic=True)
        return True
    if verdict == "FAIL":
        with registry.transaction() as db:
            db.execute("UPDATE test_reviews SET status='FAIL' WHERE attempt=? AND status='WAITING'",
                       (row["id"],))
    return False


def reconcile_reviews(registry):
    with registry.transaction(False) as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='test_reviews'").fetchone():
            return True
    success = True
    for ref in registry.config.refs:
        try:
            success &= reconcile_review(registry, ref)
        except (sqlite3.Error, *ERRORS):
            success = False
    return success


def activate(registry, candidate, folder, url):
    checked = recheck(registry, candidate)
    with registry.transaction() as db:
        row = latest(registry, db, candidate)
        promotion.check(row == checked and evidence.manifest_hash(folder) == candidate.manifest_sha256)
        promotion.check(not db.execute("SELECT 1 FROM deployments WHERE url=?", (url,)).fetchone())
        # recheck just verified the published tips. Catch any intervening
        # observation without holding the SQLite writer lock across a fetch.
        promotion.local_tips(registry.config, row)
        db.execute("""UPDATE deployments SET status='RETIRED', cleanup=1, url=NULL
                      WHERE ref=? AND status='ACTIVE'""", (candidate.ref,))
        changed = db.execute("""UPDATE deployments SET status='ACTIVE', url=?, reason=NULL
                                WHERE attempt=? AND status='STARTING'""", (url, candidate.attempt))
        promotion.check(changed.rowcount == 1)


def deploy(registry, runtime, candidate):
    reason = "Qualification changed or superseded"
    started = False
    try:
        recheck(registry, candidate)
        folder = registry.config.state.parent / "builds" / candidate.attempt
        if candidate.phase == "combined":
            folder /= "combined"
        reason = "Package unavailable or changed"
        with evidence.archive_file(folder / "package.tar", 128 * MIB) as stream:
            package = stream.read(128 * MIB + 1)
        promotion.check(hashlib.sha256(package).hexdigest() == candidate.package_sha256)
        with registry.transaction() as db:
            latest(registry, db, candidate)
            db.execute("UPDATE deployments SET status='STARTING' WHERE attempt=?", (candidate.attempt,))
        started = True
        reason = "Startup failed"
        url = runtime.start(candidate, package)
        del package
        match = re.fullmatch(r"http://127\.0\.0\.1:([1-9][0-9]{0,4})/?", url)
        promotion.check(match and int(match[1]) <= 65535 and int(match[1]) != registry.config.port)
        url = url.rstrip("/")
        for name, probe in (("Health", runtime.health), ("Version", runtime.version), ("Smoke", runtime.smoke)):
            reason = name + " check failed"
            promotion.check(probe(candidate, url) is True)
        reason = "Qualification changed or superseded"
        activate(registry, candidate, folder, url)
        return True
    except ERRORS:
        # Never copy untrusted runtime output or addresses into the journal.
        with registry.transaction() as db:
            db.execute("UPDATE deployments SET status='FAILED', reason=?, cleanup=? WHERE attempt=?",
                       (reason, started, candidate.attempt))
        return False


def cleanup(registry, runtime, candidate):
    try:
        with registry.transaction(False) as db:
            row = db.execute("""SELECT d.* FROM deployments d JOIN attempts a ON a.id=d.attempt
                                WHERE d.attempt=? AND d.ref=a.ref AND d.requested_sha=a.sha
                                AND (d.status='STARTING' OR
                                     (d.status IN ('PENDING','FAILED','RETIRED') AND d.cleanup=1))""",
                             (candidate.attempt,)).fetchone()
            promotion.check(row and Candidate.from_record(row) == candidate)
        runtime.remove(candidate)
    except ERRORS:
        return False
    with registry.transaction() as db:
        db.execute("UPDATE deployments SET cleanup=0 WHERE attempt=?", (candidate.attempt,))
    return True


def cleanup_branch(registry, runtime, ref):
    success = True
    for item in history(registry, pending=True):
        if item["ref"] == ref and item["cleanup"]:
            success &= cleanup(registry, runtime, Candidate.from_record(item))
    return success


def process_branch(registry, runtime, ref):
    success = True
    if ref not in registry.config.refs:
        # Reject queued work, but retain cleanup obligations from interrupted starts and retries.
        with registry.transaction() as db:
            rejected = db.execute("""UPDATE deployments SET status='FAILED', reason='Branch no longer configured',
                                     cleanup=CASE WHEN status='STARTING' THEN 1 ELSE cleanup END
                                     WHERE ref=? AND status IN ('PENDING','STARTING')""", (ref,))
        return cleanup_branch(registry, runtime, ref) and rejected.rowcount == 0
    for item in history(registry, pending=True):
        if item["ref"] != ref:
            continue
        candidate = Candidate.from_record(item)
        if item["cleanup"] or item["status"] == "STARTING":
            if not cleanup(registry, runtime, candidate):
                return False
        if item["status"] in ("PENDING", "STARTING"):
            success &= deploy(registry, runtime, candidate)
    # A committed switch may retire an earlier row. Never remove the old instance before commit.
    return cleanup_branch(registry, runtime, ref) and success


def process(registry, runtime: Runtime):
    refs = {item["ref"] for item in history(registry, pending=True)}
    success = True
    for ref in sorted(refs):
        # Keep the same branch lock even after its job is removed from configuration.
        key = hashlib.sha256(ref.encode()).hexdigest()
        path = registry.config.state.parent / f"test-{key}.lock"
        with closing(sqlite3.connect(path, timeout=0)) as lock:
            try:
                lock.execute("BEGIN EXCLUSIVE")
            except sqlite3.OperationalError as error:
                if error.sqlite_errorcode != sqlite3.SQLITE_BUSY:
                    raise
                continue
            success &= process_branch(registry, runtime, ref)
    return success
