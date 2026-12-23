"""Persist admission identity before POST. Jenkins owns scheduling and execution."""

from contextlib import closing, contextmanager
import sqlite3
import time
import uuid

from .client import Jenkins
from .source import valid_sha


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
                db.execute("""
                    CREATE UNIQUE INDEX automatic ON attempts(repo, ref, sha)
                    WHERE parent IS NULL
                """)
                db.execute("CREATE TABLE control (path TEXT, alias TEXT, port INTEGER, stops INTEGER)")
                db.execute("INSERT INTO control VALUES (?,?,?,0)", binding)
                db.execute("PRAGMA user_version=4")
            elif version != 4 or tuple(db.execute("SELECT path,alias,port FROM control").fetchone()) != binding:
                raise ValueError("Unsupported database or changed installation")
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
        with self.transaction() as db:
            if self.stops(db) != self.generation:
                return None
            if parent is not None and not db.execute("""
                SELECT 1 FROM attempts WHERE id=? AND repo=? AND ref=? AND sha=? AND job=?
            """, (parent, self.config.alias, ref, sha, job)).fetchone():
                raise ValueError("Unknown parent")
            row = db.execute("""
                INSERT INTO attempts(id,repo,ref,sha,parent,job,detected) VALUES(?,?,?,?,?,?,?)
                ON CONFLICT(repo,ref,sha) WHERE parent IS NULL DO NOTHING RETURNING *
            """, (uuid.uuid4().hex, self.config.alias, ref, sha, parent, job, time.time())).fetchone()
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
