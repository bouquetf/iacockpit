"""Persist admission identity before POST. Jenkins owns scheduling and execution."""

from contextlib import closing, contextmanager
import re
import sqlite3
import time
import uuid

from .client import Jenkins
from .source import Config, valid_sha, valid_target


def check_legacy_archives(root, db):
    """Stop before schema changes. An interrupted 026 archive cannot be reconstructed."""
    from .evidence import JSON_LIMIT, check_archive_file, check_initial_directory

    if not root.exists(follow_symlinks=False):
        return
    if root.is_symlink() or root.is_junction() or not root.is_dir():
        raise ValueError("Unexpected archive root")
    for folder in root.iterdir():
        if folder.is_symlink() or folder.is_junction():
            raise ValueError("Unexpected archive link")
        if folder.name == "owner":
            check_archive_file(folder, 32)
            continue
        if (not folder.is_dir() or not re.fullmatch("[a-f0-9]{32}", folder.name)
                or not db.execute("SELECT 1 FROM attempts WHERE id=?", (folder.name,)).fetchone()):
            raise ValueError("Unexpected legacy archive")
        manifest = folder / "manifest.json"
        if manifest.exists(follow_symlinks=False):
            check_archive_file(manifest, JSON_LIMIT)
            continue
        check_initial_directory(folder)
        raise ValueError(f"Migration blocked: incomplete 026 archive {folder.name}. "
                         "Preserve it and follow the manual recovery procedure in ci/README.md.")


def preflight(config):
    """Inspect an offline v4 installation without creating a database or migrating it."""
    state = config.state
    for suffix in ("-journal", "-wal", "-shm"):
        if state.with_name(state.name + suffix).exists(follow_symlinks=False):
            raise ValueError("Database sidecar present. Stop and reconcile the old installation first.")
    with closing(sqlite3.connect(state.as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        if (db.execute("PRAGMA user_version").fetchone()[0] != 4
                or db.execute("SELECT path,alias,port FROM control").fetchone()
                != (config.key, config.alias, config.port)):
            raise ValueError("Expected the matching offline v4 installation")
        check_legacy_archives(state.parent / "builds", db)


class Registry:
    def __init__(self, config):
        self.config = config
        self.client = Jenkins(config, self.post_guard)
        with self.transaction() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            binding = (config.key, config.alias, config.port)
            if version == 0:
                db.execute("""
                    CREATE TABLE attempts (
                        id TEXT PRIMARY KEY, repo TEXT NOT NULL, ref TEXT NOT NULL,
                        sha TEXT NOT NULL, parent TEXT REFERENCES attempts(id),
                        job TEXT NOT NULL, detected REAL NOT NULL, admitted REAL,
                        status TEXT NOT NULL DEFAULT 'unknown', url TEXT, result TEXT
                    )
                """)
                db.execute("CREATE TABLE control (path TEXT, alias TEXT, port INTEGER, stops INTEGER)")
                db.execute("INSERT INTO control VALUES (?,?,?,0)", binding)
            elif version not in (4, 5) or tuple(db.execute("SELECT path,alias,port FROM control").fetchone()) != binding:
                raise ValueError("Unsupported database or changed installation")
            if version == 4:
                check_legacy_archives(config.state.parent / "builds", db)
            if version < 5:
                db.execute("ALTER TABLE attempts ADD COLUMN pipeline TEXT NOT NULL DEFAULT '026'")
                db.execute("ALTER TABLE attempts ADD COLUMN target_ref TEXT NOT NULL DEFAULT ''")
                db.execute("ALTER TABLE attempts ADD COLUMN target_sha TEXT NOT NULL DEFAULT ''")
                if version == 4:
                    db.execute("DROP INDEX automatic")
                db.execute("""
                    CREATE UNIQUE INDEX automatic ON attempts(repo, ref, sha, target_ref, target_sha)
                    WHERE parent IS NULL
                """)
                db.execute("PRAGMA user_version=5")
            self.generation = self.stops(db)

    @contextmanager
    def transaction(self, write=True):
        with closing(sqlite3.connect(self.config.state)) as db, db:
            db.row_factory = sqlite3.Row
            if write:
                db.execute("BEGIN IMMEDIATE")
            yield db

    @staticmethod
    def stops(db):
        return db.execute("SELECT stops FROM control").fetchone()[0]

    def stop(self):
        with self.transaction() as db:
            db.execute("UPDATE control SET stops=stops+1")

    def stopping(self):
        with self.transaction(False) as db:
            return self.stops(db) != self.generation

    @contextmanager
    def post_guard(self):
        """Serialize the final generation check and socket write with stop()."""
        with self.transaction() as db:
            yield self.stops(db) == self.generation

    @contextmanager
    def exclusive(self):
        with closing(sqlite3.connect(self.config.state.with_suffix(".lock"), timeout=0)) as lock:
            lock.execute("BEGIN EXCLUSIVE")
            yield

    def history(self):
        with self.transaction(False) as db:
            return db.execute("SELECT * FROM attempts ORDER BY rowid").fetchall()

    def admit(self, ref, sha, parent=None):
        job = self.config.job(ref)
        if not valid_sha(sha):
            raise ValueError("Invalid SHA")
        observed = self.config.target_tip() if parent is None else None
        with self.transaction() as db:
            if self.stops(db) != self.generation:
                return None
            if observed is not None:
                target, tip = observed
            else:
                previous = db.execute("""
                    SELECT target_ref,target_sha FROM attempts WHERE id=? AND repo=? AND ref=? AND sha=? AND job=?
                """, (parent, self.config.alias, ref, sha, job)).fetchone()
                if not previous:
                    raise ValueError("Unknown parent")
                target, tip = previous
            if not valid_target(ref, sha, target, tip):
                raise ValueError("Invalid target reference or incompatible target SHA")
            row = db.execute("""
                INSERT INTO attempts(id,repo,ref,sha,parent,job,detected,pipeline,target_ref,target_sha)
                VALUES(?,?,?,?,?,?,?,'027',?,?)
                ON CONFLICT(repo,ref,sha,target_ref,target_sha) WHERE parent IS NULL DO NOTHING RETURNING *
            """, (uuid.uuid4().hex, self.config.alias, ref, sha, parent, job, time.time(), target, tip)).fetchone()
        if not row:
            return None
        try:
            status, url = ("stopped", None) if self.stopping() else self.client.submit(row)
        except OSError:
            status, url = "unknown", None
        self.record(row, status, url)
        return row["id"], status

    def retry(self, parent):
        with self.transaction(False) as db:
            row = db.execute("SELECT * FROM attempts WHERE id=?", (parent,)).fetchone()
        if not row:
            raise ValueError("Unknown attempt")
        return self.admit(row["ref"], row["sha"], parent)

    def record(self, row, status, url, result=None):
        admitted = time.time() if status in ("queued", "running", "finished") else None
        with self.transaction() as db:
            db.execute("""
                UPDATE attempts SET status=?,url=?,result=?,admitted=coalesce(admitted,?)
                WHERE id=? AND status=? AND status NOT IN ('finished','rejected','stopped')
            """, (status, url, result, admitted, row["id"], row["status"]))

    def reconcile(self):
        with self.transaction(False) as db:
            pending = db.execute("""
                SELECT * FROM attempts WHERE status NOT IN ('finished','rejected','stopped')
            """).fetchall()
        if pending:
            for observation in self.client.lookup(pending):
                self.record(*observation)


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Check an offline v4 installation before migration")
    parser.add_argument("--config", type=Path, required=True)
    options = parser.parse_args()
    try:
        preflight(Config.read(options.config, offline=True))
    except ValueError as error:
        raise SystemExit(str(error)) from None
    except (OSError, sqlite3.Error):
        raise SystemExit("Cannot read the offline v4 installation") from None
    print("No incomplete initial archive detected. Registry unchanged.")
