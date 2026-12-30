"""Exercise recovery with synthetic data only. Requires the local postgres:17 image."""
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import recovery
import recovery_postgres as pg
import recovery_store as store
from recovery_store import require

sys.path.insert(0, str(recovery.ROOT))
from ci import deployment_runtime as runtime


VERSION = dict(image="sha256:" + "1" * 64, revision="a" * 40, package="2" * 64)
P1, P2, ACTION = (str(uuid4()) for _ in range(3))
MARKER = "synthetic-private-" + uuid4().hex
REAL_DUMP = pg.dump


def populate(db):
    migrations = recovery.ROOT / "src/main/resources/db/migration"
    require({path.name for path in migrations.glob("*.sql")} == set(pg.MIGRATIONS), "Migration drift")
    # Apply the real SQL files and provide a synthetic Flyway installation ledger.
    pg.sql(db, """CREATE TABLE flyway_schema_history (
        installed_rank integer PRIMARY KEY, version text, script text, checksum integer, success boolean
    )""")
    for rank, (name, checksum) in enumerate(pg.MIGRATIONS.items(), 1):
        body = (migrations / name).read_bytes()
        require(recovery.checksum(body) == checksum, "Migration checksum drift")
        pg.sql(db, body.decode() + f"""
            INSERT INTO flyway_schema_history VALUES ({rank},'{name[1:6]}','{name}',{checksum},true);
        """)
    pg.sql(db, f"""
        INSERT INTO projects(id,name,status,owner_id,profile) VALUES
            ('{P1}','One','ACTIVE','local','{{"name":"sample"}}'), ('{P2}','Two','ACTIVE','local',NULL);
        INSERT INTO actions(id,title,state,primary_project_id,revision,owner_id)
            VALUES ('{ACTION}','{MARKER}','IN_PROGRESS','{P1}',2,'local');
        INSERT INTO action_project_links(action_id,project_id)
            VALUES ('{ACTION}','{P1}'), ('{ACTION}','{P2}');
        INSERT INTO action_planning(action_id,planned_date,timezone,precision,status)
            VALUES ('{ACTION}','2027-01-02','Europe/Paris','DAY','PLANNED');
        INSERT INTO mutation_events(resource_kind, resource_id, revision, operation)
            VALUES ('ACTION','{ACTION}',1,'CREATE'), ('ACTION','{ACTION}',2,'UPDATE');
        INSERT INTO audit_log(actor_id,action,resource) VALUES ('local','UPDATE','{ACTION}');
        INSERT INTO model_drafts VALUES (gen_random_uuid(),'{P2}','{{"draft":1}}');
        INSERT INTO idempotency_keys(key,method,path,response_status,actor_id)
            VALUES ('k','POST','/example',201,'local');
    """)
    pg.docker("exec", "-i", db, "sh", "-ec",
              "mkdir -p /catalog/.git/refs/heads; cat > /catalog/profile; "
              "echo ref: refs/heads/main > /catalog/.git/HEAD; "
              "echo aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa > /catalog/.git/refs/heads/main",
              input=MARKER.encode())


def check_sample(db):
    count = pg.sql(db, f"""
        SELECT count(*) FROM actions a JOIN action_planning p ON p.action_id=a.id
        JOIN action_project_links l ON l.action_id=a.id JOIN projects j ON j.id=l.project_id
        JOIN mutation_events h ON h.resource_id=a.id AND h.resource_kind='ACTION'
        WHERE a.id='{ACTION}' AND a.state='IN_PROGRESS' AND a.title='{MARKER}'
          AND a.revision=2 AND a.primary_project_id='{P1}' AND j.id IN ('{P1}','{P2}')
          AND p.planned_date='2027-01-02' AND h.revision IN (1,2)
    """)
    require(count == "4" and pg.docker("exec", db, "cat", "/catalog/profile") == MARKER,
            "Shared action or profile mismatch")


def concurrent_dump(db, path):
    # A second PostgreSQL session must time out on the live SHARE lock.
    pg.sql(db, """
        SET lock_timeout = '300ms';
        DO $$
        BEGIN
            UPDATE actions SET state='DONE';
            RAISE EXCEPTION 'Unexpected concurrent write';
        EXCEPTION WHEN lock_not_available THEN
            RETURN;
        END $$;
    """)
    print("Concurrent mutation blocked")
    REAL_DUMP(db, path)


def interrupted_dump(db, path):
    REAL_DUMP(db, path)
    raise KeyboardInterrupt


class Trial(runtime.Runtime):
    def __init__(self):
        self.prefix = "iac064"


def clean_trial(root):
    trial = Trial()
    candidate = SimpleNamespace(attempt=uuid4().hex, package_sha256=VERSION["package"])
    owner = trial.name(candidate)
    name = owner + "-app"
    require(runtime.local_host() == pg.endpoint(), "Docker endpoint changed")
    target = pg.Target(name, pg.image_id(), trial_labels={
        runtime.OWNER: owner, runtime.OWNER + ".package": candidate.package_sha256,
    })
    marker = root / "synthetic-probe"
    store.write_json(marker, MARKER)
    probe = marker.as_posix()
    if marker.drive:
        probe = "/run/desktop/mnt/host/" + marker.drive[0].lower() + probe[2:]
    with target.managed():
        identifier = target.create(
            "--tmpfs", pg.DATA + ":size=4m", "--memory", "128m", "--pids-limit", "32", "--cpus", "1",
            "--user", "1000:1000", "--cap-drop", "ALL", "--read-only",
            "--entrypoint", "sleep", target.image, "300")
        pg.docker("start", identifier)
        pg.docker("exec", identifier, "sh", "-ec",
                  'if cat "$1" >/dev/null 2>&1 || rm "$1" 2>/dev/null; then exit 1; fi',
                  "probe", probe)
        target.verify(identifier)
        trial.remove(candidate)
        pg.unused(name)
        require(MARKER in marker.read_text(), "TEST changed the private probe")
        print("TEST read and deletion denied, branch cleanup verified")


def run():
    with tempfile.TemporaryDirectory(prefix="iac064-") as temp:
        root = Path(temp).resolve() / "recovery"
        store.initialize(root, [recovery.ROOT])
        with pg.fresh() as source:
            populate(source)
            check_sample(source)
            original = pg.snapshot(source)
            with patch.object(pg, "dump", concurrent_dump):
                generation = recovery.capture(root, source, source, VERSION)
            require(pg.snapshot(source) == original, "Source changed during verification")
            print("Generation A verified after restart", generation)
            pg.sql(source, "UPDATE actions SET state='DONE'")
            with patch.object(pg, "dump", interrupted_dump):
                try:
                    recovery.capture(root, source, source, VERSION)
                except KeyboardInterrupt:
                    print("Generation B interrupted after dump")
                else:
                    raise ValueError("Unexpected publication")
        clean_trial(root)
        directory, data = store.latest(root)
        require(directory.name == generation and data["database"] == original, "Lost generation A")
        with pg.restored(directory, data) as target:
            check_sample(target)
            require(pg.snapshot(target) == original, "Changed recovered data")
        print("Recovered A without source, all owned resources removed")


if __name__ == "__main__":
    run()
