"""Exercise recovery with synthetic data only. Requires host Git and the local postgres:17 image."""
import json
import os
import subprocess
import sys
import tarfile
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
AGENT = dict(resource="project", model="local-chat", harness="local")
MANIFEST = dict(
    name="Local modeling", projectId=P1, steps=["proposal", "verification", "publication"],
    review="required", decision="human-approval",
    proposer=dict(AGENT, id="model-designer", capability="propose", input="brief",
                  output="proposal", skill="modeling"),
    verifier=dict(AGENT, id="model-reviewer", capability="verify", input="proposal",
                  output="review", skill="verification"),
)
# JSON is valid YAML and lets the database and Git share one project-scoped definition.
PROFILE = json.dumps(MANIFEST).encode()


def git(repo, *args, data=b""):
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="",
               GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", "--no-replace-objects", "--git-dir=" + str(repo),
                           "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
                          cwd=repo, env=env, input=data, capture_output=True, timeout=5, check=True).stdout


def object_path(oid):
    require(store.matches("[0-9a-f]{40}", oid), "Invalid synthetic Git object ID")
    return f"objects/{oid[:2]}/{oid[2:]}"


def install_catalog(db):
    with tempfile.TemporaryDirectory(prefix="iac064-git-") as temp:
        repo = Path(temp).resolve()
        git(repo, "init", "--bare", "--template=", "--object-format=sha1", "-b", "main")
        blob = git(repo, "hash-object", "-w", "--stdin", data=PROFILE).decode().strip()
        tree = git(repo, "mktree", "-z", data=f"100644 blob {blob}\tprofile.yaml\0".encode()).decode().strip()
        revision = git(repo, "commit-tree", tree, "-m", "Synthetic profile").decode().strip()
        git(repo, "update-ref", "HEAD", revision)
        # Keep the independent file marker used by recovery_capture_probe.
        (repo / "profile").write_bytes(MARKER.encode())
        paths = ("HEAD", "refs/heads/main", object_path(revision), object_path(tree), object_path(blob))
        with tempfile.TemporaryFile() as stream:
            with tarfile.open(fileobj=stream, mode="w") as archive:
                for name in (*paths, "profile"):
                    archive.add(repo / name, arcname=name)
            stream.seek(0)
            pg.docker("exec", db, "mkdir", "/catalog")
            pg.docker("exec", "-i", db, "tar", "-C", "/catalog", "-xf", "-", stdin=stream)
        return revision, paths


def check_restored_catalog(db, revision, paths):
    profile = json.loads(pg.sql(db, f"SELECT profile FROM projects WHERE id='{P1}'"))
    require(profile == dict(revision=revision, manifest=MANIFEST), "Recovered project profile mismatch")
    with tempfile.TemporaryDirectory(prefix="iac064-git-") as temp:
        repo = Path(temp).resolve()
        snapshot = repo / "restored.tar"
        pg.catalog(db, snapshot)
        # Read only the expected loose objects and refs, never Git configuration or hooks.
        with tarfile.open(snapshot, "r:") as archive:
            for name in paths:
                item = archive.getmember("./" + name)
                require(item.isfile() and item.size <= 16384, "Unexpected Git entry")
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(item) as source:
                    path.write_bytes(source.read())
        require(git(repo, "rev-parse", "HEAD").decode().strip() == revision
                and git(repo, "cat-file", "-t", revision) == b"commit\n", "Recovered Git revision mismatch")
        request = ("cat-file", "blob", revision + ":profile.yaml")
        require(git(repo, *request) == PROFILE, "Recovered Git profile mismatch")
        print("Recovered project profile from Git after restart")
        # Damage only the disposable host copy. The commit and its tree still exist.
        blob = git(repo, "rev-parse", revision + ":profile.yaml").decode().strip()
        (repo / object_path(blob)).unlink()
        status = git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype)",
                     data=f"{revision}\n{blob}\n".encode())
        require(status == f"{revision} commit\n{blob} missing\n".encode(),
                "Expected a readable commit and a missing profile blob")
        try:
            git(repo, *request)
        except subprocess.CalledProcessError:
            print("Missing Git profile object rejected")
        else:
            raise ValueError("Missing Git profile object accepted")


def migrate(db, versions, *, installed=0):
    migrations = recovery.ROOT / "src/main/resources/db/migration"
    require({path.name for path in migrations.glob("*.sql")} == set(pg.MIGRATIONS), "Migration drift")
    for rank, (name, checksum) in enumerate(versions.items(), 1):
        if rank <= installed:
            continue
        body = (migrations / name).read_bytes()
        require(recovery.checksum(body) == checksum, "Migration checksum drift")
        pg.sql(db, body.decode() + f"""
            INSERT INTO flyway_schema_history VALUES ({rank},'{name[1:6]}','{name}',{checksum},true);
        """)


def populate(db, versions=pg.MIGRATIONS):
    # Apply the real SQL files and provide a synthetic Flyway installation ledger.
    pg.sql(db, """CREATE TABLE flyway_schema_history (
        installed_rank integer PRIMARY KEY, version text, script text, checksum integer, success boolean
    )""")
    migrate(db, versions)
    revision, paths = install_catalog(db)
    profile = json.dumps(dict(revision=revision, manifest=MANIFEST))
    pg.sql(db, f"""
        INSERT INTO projects(id,name,status,owner_id,profile) VALUES
            ('{P1}','One','ACTIVE','local','{profile}'), ('{P2}','Two','ACTIVE','local',NULL);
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
    return revision, paths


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
            revision, paths = populate(source, pg.MIGRATIONS_16)
            recovery.capture(root, source, source, VERSION)
            _, legacy = store.latest(root)
            require(legacy["schema"]["migrations"] == pg.MIGRATIONS_16, "Legacy backup mismatch")
            print("Pre-upgrade 1.6 backup restored and verified after restart")
            migrate(source, pg.MIGRATIONS, installed=len(pg.MIGRATIONS_16))
            journal = json.dumps(dict(revision=revision, step="proposal", agent="model-designer",
                                      skill="modeling", reads=["skills/modeling/SKILL.md"]))
            pg.sql(source, f"INSERT INTO instruction_journal VALUES ('{P1}', gen_random_uuid(), '{journal}')")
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
            restored = pg.sql(target, f"SELECT journal FROM instruction_journal WHERE project_id='{P1}'")
            require(json.loads(restored) == json.loads(journal), "Instruction journal mismatch")
            check_restored_catalog(target, revision, paths)
            require(pg.snapshot(target) == original, "Changed recovered data")
        print("Recovered A without source, all owned resources removed")


if __name__ == "__main__":
    run()
