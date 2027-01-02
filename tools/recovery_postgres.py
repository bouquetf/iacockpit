"""Local Docker operations for a consistent PostgreSQL 17 and profile snapshot."""
import json
import os
import re
import subprocess
import tempfile
import time
from contextlib import contextmanager
from functools import cache
from uuid import uuid4

from recovery_store import RecoveryError, create_file, inventory, matches, require, same_json

DATA = "/var/lib/postgresql/data"
IMAGE = "postgres:17"
OWNER = "io.iacockpit.recovery"
# A libpq service or host address can redirect even a client with an explicit host.
REDIRECTS = ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE")
CONNECTION_OVERRIDES = {*REDIRECTS, "PGHOST", "PGPORT", "PGUSER", "PGDATABASE"}
CLIENT_ENV = ("env", *(arg for key in REDIRECTS for arg in ("-u", key)))
LOCAL_DATABASE = ("-h", "/var/run/postgresql", "-p", "5432", "-U", "iacockpit", "-d", "iacockpit")
PSQL = (*CLIENT_ENV, "psql", "-XqAt", "-v", "ON_ERROR_STOP=1", *LOCAL_DATABASE)
TIMES = "created_at:timestamptz updated_at:timestamptz"
COLUMNS_16 = {
    "actions": "id:uuid title:varchar description:text state:varchar primary_project_id:uuid "
               "revision:int8 owner_id:varchar " + TIMES,
    "action_planning": "action_id:uuid planned_date:date timezone:varchar precision:varchar status:varchar " + TIMES,
    "action_project_links": "action_id:uuid project_id:uuid created_at:timestamptz",
    "audit_log": "id:int4 timestamp:timestamptz actor_id:varchar action:varchar resource:varchar details:text",
    "idempotency_keys": "key:varchar method:varchar path:varchar request_hash:varchar response_status:int4 "
                        "response_body:text response_headers:text created_at:timestamptz actor_id:varchar",
    "model_drafts": "id:uuid project_id:uuid document:jsonb",
    "mutation_events": "resource_kind:varchar resource_id:uuid revision:int8 operation:varchar occurred_at:timestamptz",
    "projects": "id:uuid name:varchar description:text status:varchar revision:int8 owner_id:varchar "
                + TIMES + " profile:jsonb",
}
COLUMNS = {**COLUMNS_16, "instruction_journal": "project_id:uuid attempt_id:uuid journal:jsonb"}
TABLES_16 = (*COLUMNS_16, "flyway_schema_history")
TABLES = (*COLUMNS, "flyway_schema_history")
# Flyway versions and signed CRC32 checksums, in installation order.
MIGRATIONS_16 = {
    "V1.0.0__Initial_Setup.sql": 398936059,
    "V1.1.0__projects.sql": -484500740,
    "V1.2.0__actions.sql": -1529024846,
    "V1.3.0__idempotency_actor.sql": -1198043660,
    "V1.4.0__mutation_events.sql": -632674073,
    "V1.5.0__project_profile.sql": -1987714810,
    "V1.6.0__model_drafts.sql": 573404098,
}
MIGRATIONS = {**MIGRATIONS_16, "V1.7.0__instruction_journal.sql": -278747253}


def tables_for(migrations):
    # Only the previous installed schema and the complete current schema are restorable.
    if same_json(migrations, MIGRATIONS_16):
        return TABLES_16
    require(same_json(migrations, MIGRATIONS), "Incompatible schema")
    return TABLES


@cache
def endpoint():
    require(not os.getenv("DOCKER_CONTEXT") and not os.getenv("DOCKER_HOST"), "Unexpected Docker override")
    host = subprocess.check_output(["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
                                   stderr=subprocess.DEVNULL, timeout=15).decode().strip()
    require(host.startswith(("unix:///", "npipe:////./pipe/")), "Local Docker required")
    return host


def docker(*args, timeout=60, **kwargs):
    kwargs.setdefault("stdout", subprocess.PIPE)
    command = ["docker", "--host", endpoint(), *args]
    if args[0] == "create":
        # Do not inject a desktop user's proxy configuration into disposable containers.
        with tempfile.TemporaryDirectory(prefix="iac064-") as directory:
            result = subprocess.run(command, stderr=subprocess.DEVNULL, check=True, timeout=timeout,
                                    env=dict(os.environ, DOCKER_CONFIG=directory), **kwargs)
    else:
        result = subprocess.run(command, stderr=subprocess.DEVNULL, check=True, timeout=timeout, **kwargs)
    return result.stdout.decode().strip() if result.stdout else ""


def inspect(identifier):
    return json.loads(docker("container", "inspect", identifier))[0]


def sql(db, query):
    return docker("exec", "-i", db, *PSQL, input=query.encode())


def schema(db, *, first=False, expected_migrations=None):
    version = sql(db, "SHOW server_version_num")
    require(int(version) // 10000 == 17, "PostgreSQL 17 required")
    require(not sql(db, """
        SELECT 1 FROM pg_namespace WHERE nspname NOT IN ('public', 'information_schema')
            AND nspname !~ '^pg_' UNION ALL SELECT 1 FROM pg_largeobject_metadata
        UNION ALL SELECT 1 FROM pg_database WHERE datname NOT IN ('template0','template1','postgres','iacockpit')
    """), "Unknown database storage")
    objects = set(sql(db, """
        SELECT relname || ':' || relkind::text || ':' || relpersistence::text
        FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind <> 'i'
    """).splitlines())
    if first:
        require(not objects, "Missing app for existing data")
        return
    legacy = "instruction_journal:r:p" not in objects
    migrations = MIGRATIONS_16 if legacy else MIGRATIONS
    names = tables_for(migrations)
    require(objects == {t + ":r:p" for t in names} | {"audit_log_id_seq:S:p"}, "Unknown relations")
    history = sql(db, """
        SELECT version,script,checksum,success FROM public.flyway_schema_history ORDER BY installed_rank
    """)
    expected = [f"{name[1:6]}|{name}|{checksum}|t" for name, checksum in migrations.items()]
    require(history.splitlines() == expected, "Incompatible Flyway history")
    if expected_migrations is not None:
        require(same_json(migrations, expected_migrations), "Incompatible schema")
    columns = sql(db, """
        SELECT c.relname, string_agg(a.attname::text || ':' || t.typname::text, ' ' ORDER BY a.attnum)
        FROM pg_class c JOIN pg_attribute a ON c.oid = a.attrelid JOIN pg_type t ON t.oid = a.atttypid
        WHERE c.relnamespace='public'::regnamespace AND c.relkind='r' AND a.attnum > 0
          AND NOT a.attisdropped AND c.relname <> 'flyway_schema_history' GROUP BY c.relname
    """)
    expected_columns = COLUMNS_16 if legacy else COLUMNS
    require(dict(row.split("|", 1) for row in columns.splitlines()) == expected_columns, "Unknown table columns")
    return dict(postgres=version, migrations=migrations)


def snapshot(db, names=TABLES):
    # Hash canonical rows in the database, including IDs, links, history and JSON.
    queries = [f"""
        SELECT '{table}',count(*),encode(sha256(convert_to(
            coalesce(string_agg(to_jsonb(t)::text, chr(10) ORDER BY to_jsonb(t)::text COLLATE "C"),''),
            'UTF8')), 'hex') FROM public.{table} AS t
    """ for table in names]
    rows = sql(db, "SET TIME ZONE 'UTC'; SET DateStyle='ISO, YMD'; " + ";".join(queries))
    tables = {}
    for row in rows.splitlines():
        table, count, digest = row.split("|")
        tables[table] = dict(rows=int(count), sha256=digest)
    require(set(tables) == set(names), "Incomplete database comparison")
    return dict(tables=tables, sequence=sql(db, "SELECT last_value,is_called FROM public.audit_log_id_seq"))


@contextmanager
def locked(db, names=TABLES):
    """Keep the same psql session alive until the last source comparison."""
    tables = ", ".join("public." + table for table in names)
    session = "iac064-" + uuid4().hex
    begin = ("BEGIN; SET LOCAL lock_timeout='10s'; SET LOCAL idle_in_transaction_session_timeout='6min'; "
             f"LOCK TABLE {tables} IN SHARE MODE;\n")
    probe = f"""
        SELECT a.pid,a.xact_start FROM pg_stat_activity a JOIN pg_locks l ON a.pid=l.pid
        WHERE a.application_name='{session}' AND a.state='idle in transaction'
          AND l.mode='ShareLock' AND l.locktype='relation' AND l.granted
        GROUP BY a.pid,a.xact_start HAVING count(*)={len(names)}
    """
    with subprocess.Popen(["docker", "--host", endpoint(), "exec", "-i", "-e", "PGAPPNAME=" + session,
                           db, *PSQL], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as process:
        try:
            process.stdin.write(begin.encode())
            process.stdin.flush()
            deadline = time.monotonic() + 15
            while not (transaction := sql(db, probe)):
                require(process.poll() is None and time.monotonic() < deadline, "Could not lock source tables")
                time.sleep(0.1)
            yield
            require(sql(db, probe) == transaction, "Source lock lost")
        finally:
            try:
                process.communicate(b"ROLLBACK;\n", timeout=15)
            finally:
                if process.poll() is None:
                    process.kill()
        require(process.returncode == 0, "Source lock lost")


def dump(db, path):
    with create_file(path) as output:
        docker("exec", db, *CLIENT_ENV, "pg_dump", "-Fc", *LOCAL_DATABASE, stdout=output, timeout=180)


def catalog(app, path):
    with create_file(path) as output:
        docker("exec", app, "tar", "-C", "/catalog", "-cf", "-", ".", stdout=output)
    return inventory(path)


def ready(db):
    # The image's initialization server accepts only Unix sockets.
    docker("exec", db, *CLIENT_ENV, "sh", "-ec",
           "until pg_isready -h 127.0.0.1 -p 5432 -U iacockpit -d iacockpit; do sleep 1; done", timeout=60)


def image_id():
    image = json.loads(docker("image", "inspect", IMAGE))[0]
    require(set(image["Config"]["Volumes"]) == {DATA}, "Unexpected PostgreSQL volumes")
    return image["Id"]


def volume_exists(name):
    names = docker("volume", "ls", "-q", "--filter", "name=" + name).splitlines()
    require(all(name in value and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", value) for value in names),
            "Recovery resource exists or listing is invalid")
    return name in names


def container_id(name):
    identifier = docker("container", "ls", "-aq", "--no-trunc", "--filter", "name=^/" + name + "$")
    require(not identifier or re.fullmatch("[0-9a-f]{64}", identifier), "Ambiguous recovery target")
    return identifier


def unused(name):
    require(not volume_exists(name) and not container_id(name), "Recovery resource exists")


class Target:
    """Track one creation attempt even when the Docker client loses its response."""

    def __init__(self, name, image, *, trial_labels=None):
        require(re.fullmatch(r"iac064-[0-9a-f]{32}(-app)?", name), "Invalid recovery name")
        self.name = name
        self.image = image
        self.identifier = None
        self.database = trial_labels is None
        self.attempt = uuid4().hex
        self.labels = {**(trial_labels or {}), OWNER: name, OWNER + ".attempt": self.attempt}
        self.options = [arg for key, value in self.labels.items() for arg in ("--label", key + "=" + value)]

    def check_volume(self):
        volume, = json.loads(docker("volume", "inspect", self.name))
        require(volume["Name"] == self.name and volume["Driver"] == "local" and not volume.get("Options")
                and self.labels.items() <= volume["Labels"].items(), "Unexpected recovery volume")

    def verify(self, identifier):
        require(re.fullmatch("[0-9a-f]{64}", identifier)
                and (self.identifier is None or identifier == self.identifier), "Changed recovery identity")
        item, = json.loads(docker("container", "inspect", identifier))
        require(item["Id"] == identifier and item["Name"] == "/" + self.name and item["Image"] == self.image
                and self.labels.items() <= item["Config"]["Labels"].items()
                and item["HostConfig"]["NetworkMode"] == "none" and not item["HostConfig"].get("PortBindings"),
                "Unexpected recovery target")
        if self.database:
            mount, = item["Mounts"]
            require(mount["Type"] == "volume" and mount["Name"] == self.name and mount["Destination"] == DATA,
                    "Unexpected recovery mount")
        else:
            require(all(m["Type"] == "tmpfs" for m in item["Mounts"]), "Unexpected TEST access")

    def create(self, *args):
        if self.database:
            require(docker("volume", "create", *self.options, self.name) == self.name, "Volume creation failed")
            self.check_volume()
        self.identifier = docker("create", "--pull=never", "--name", self.name, *self.options,
                                 "--network", "none", "--log-driver", "none", *args)
        self.verify(self.identifier)
        return self.identifier

    def attachments(self):
        return docker("container", "ls", "-aq", "--no-trunc", "--filter", "volume=" + self.name)

    def cleanup(self):
        identifier = container_id(self.name)
        if identifier:
            self.verify(identifier)
        elif self.identifier:
            require(re.fullmatch("[0-9a-f]{64}", self.identifier)
                    and not docker("container", "ls", "-aq", "--no-trunc", "--filter", "id=" + self.identifier),
                    "Missing or renamed recovery target")
        volume = self.database and volume_exists(self.name)
        if self.database:
            require(volume or not identifier, "Missing recovery volume")
            if volume:
                self.check_volume()
                require(self.attachments() == identifier, "Unexpected recovery volume attachment")
        if identifier:
            docker("rm", "-f", identifier)
        if volume:
            require(not container_id(self.name) and not self.attachments(), "Recovery volume still attached")
            self.check_volume()
            docker("volume", "rm", self.name)
        unused(self.name)

    def cleanup_hint(self):
        return RecoveryError(f"Cleanup unconfirmed for {self.name}, attempt {self.attempt}. "
                             "Restore Docker access and check ownership using the recovery guide.")

    @contextmanager
    def managed(self, *, keep=False):
        unused(self.name)
        try:
            yield
        except BaseException as error:
            try:
                self.cleanup()
            except (Exception, KeyboardInterrupt):
                error.recovery_pending = self.cleanup_hint()
                error.add_note(str(error.recovery_pending))
            raise
        if not keep:
            try:
                self.cleanup()
            except (Exception, KeyboardInterrupt):
                raise self.cleanup_hint() from None


@contextmanager
def fresh(*, keep=False, operation=None):
    """Create one owned volume and container. Keep only a successful explicit restore."""
    target = Target("iac064-" + (operation or uuid4().hex), image_id())
    with target.managed(keep=keep):
        db = target.create("--cpus", "1", "--memory", "1g", "--pids-limit", "128",
                           "--mount", f"source={target.name},target={DATA}",
                           "-e", "POSTGRES_USER=iacockpit", "-e", "POSTGRES_HOST_AUTH_METHOD=trust", target.image)
        docker("start", db)
        ready(db)
        schema(db, first=True)
        yield db


def validate_database(data):
    schema_info = data.get("schema")
    require(isinstance(schema_info, dict) and set(schema_info) == {"postgres", "migrations"}
            and matches("17[0-9]{4}", schema_info["postgres"]), "Incompatible schema")
    names = tables_for(schema_info["migrations"])
    database = data.get("database")
    reason = "Restored database mismatch"
    require(isinstance(database, dict) and set(database) == {"tables", "sequence"}
            and matches(r"[1-9][0-9]*\|[tf]", database["sequence"]), reason)
    tables = database["tables"]
    require(isinstance(tables, dict) and set(tables) == set(names), reason)
    for table in tables.values():
        require(isinstance(table, dict) and set(table) == {"rows", "sha256"}
                and type(table["rows"]) is int and table["rows"] >= 0
                and matches("[0-9a-f]{64}", table["sha256"]), reason)


@contextmanager
def restored(directory, data, *, keep=False, operation=None):
    validate_database(data)
    migrations = data["schema"]["migrations"]
    names = tables_for(migrations)
    with fresh(keep=keep, operation=operation) as db:
        with (directory / "postgres.dump").open("rb") as source:
            docker("exec", "-i", db, *CLIENT_ENV, "pg_restore", "--exit-on-error", *LOCAL_DATABASE,
                   stdin=source, timeout=180)
        docker("exec", db, "mkdir", "/catalog")
        with (directory / "catalog.tar").open("rb") as source:
            docker("exec", "-i", db, "tar", "-C", "/catalog", "--no-same-owner", "-xf", "-", stdin=source)
        for restart in (False, True):
            if restart:
                docker("restart", db)
                ready(db)
            schema(db, expected_migrations=migrations)
            require(snapshot(db, names) == data["database"], "Restored database mismatch")
            check = directory.parent / (uuid4().hex + ".tar")
            try:
                require(catalog(db, check) == data["catalog"], "Restored catalog mismatch")
            finally:
                check.unlink(missing_ok=True)
        yield db


def restore(directory, data, *, keep=False, operation=None):
    with restored(directory, data, keep=keep, operation=operation) as db:
        return db
