"""Back up the installed local app or recover the latest verified copy in isolation."""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import zipfile
import zlib
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import recovery_postgres as pg
import recovery_store as store
from recovery_store import require

ROOT = Path(__file__).resolve().parents[1]
STATE = Path.home() / ".iacockpit" / "local"
DB_VOLUME = "iacockpit_db-data"
CATALOG_VOLUME = "iacockpit_profile-catalog"
APP_SETTINGS = {"QUARKUS_DATASOURCE_JDBC_URL": "jdbc:postgresql://db:5432/iacockpit",
                "QUARKUS_DATASOURCE_USERNAME": "iacockpit",
                "IACOCKPIT_PROFILES_REPOSITORY": "/catalog"}
APP_ENV = APP_SETTINGS.keys() | {"QUARKUS_DATASOURCE_PASSWORD", "IACOCKPIT_CHAT_ENABLED",
                                 "IACOCKPIT_CHAT_MODEL", "IACOCKPIT_CHAT_DOCKER", "IACOCKPIT_PROFILES_REVISIONS"}
RUNTIME_ENV = {"PATH", "JAVA_HOME", "JAVA_VERSION", "LANG", "LANGUAGE", "LC_ALL"}
JAVA_OPTIONS = ["-Dquarkus.http.host=0.0.0.0", "-Djava.util.logging.manager=org.jboss.logmanager.LogManager"]
LOCAL_ENTRYPOINT = ["java", *JAVA_OPTIONS, "-jar", "quarkus-run.jar"]
COMPOSE_ENTRYPOINT = ["sh", "-c", "java $JAVA_OPTS -jar /app/quarkus-run.jar"]
PACKAGED_SETTINGS = {
    "quarkus.datasource.db-kind": "postgresql",
    "quarkus.datasource.username": "${QUARKUS_DATASOURCE_USERNAME:iacockpit}",
    "quarkus.datasource.password": "${QUARKUS_DATASOURCE_PASSWORD:iacockpit}",
    "quarkus.hibernate-orm.schema-management.strategy": "none",
    "quarkus.hibernate-orm.mapping.format.global": "ignore",
    "quarkus.flyway.locations": "db/migration",
    "quarkus.flyway.migrate-at-start": "true",
}
OTHER_PROPERTIES = {"quarkus.application.name", "quarkus.http.host", "quarkus.http.port",
                    "quarkus.smallrye-openapi.store-schema-directory", "iacockpit.local-actor.id",
                    "iacockpit.local-actor.name", "quarkus.log.console.format"}
EXCLUDED = ["runtime environment", "images", "logs", "CI and TEST", "cluster roles"]


@contextmanager
def operator(state):
    store.separate(state, [ROOT])
    state.mkdir(parents=True, mode=0o700, exist_ok=True)
    lock = state / "deploy.lock"
    lock.mkdir(mode=0o700)
    try:
        yield
    finally:
        lock.rmdir()


def host_path(source):
    # Docker Desktop can report the Linux VM path instead of the drive letter.
    if os.name == "nt":
        source = re.sub(r"^/(?:run/desktop/mnt/host|host_mnt)/([a-zA-Z])/", r"\1:/", source)
    path = Path(source)
    require(path.is_absolute(), "Unknown host mount")
    return path.resolve()


def storage(state, extra=()):
    root = state.parent / "recovery"
    locations = [ROOT, state, *extra]
    if os.getenv("WORKSPACE"):
        locations.append(os.environ["WORKSPACE"])
    # Never place personal data in a bind mount, including stopped TEST or CI services.
    ids = pg.docker("container", "ls", "-aq", "--no-trunc").splitlines()
    if ids:
        mounts = pg.docker("container", "inspect", "--format", "{{json .Mounts}}", *ids)
        for line in mounts.splitlines():
            for mount in json.loads(line):
                if mount["Type"] == "bind":
                    source = mount["Source"]
                    if os.name != "nt" or not source.startswith("/") or source.startswith(
                            ("/run/desktop/mnt/host/", "/host_mnt/")):
                        locations.append(host_path(source))
    store.initialize(root, locations)
    return root


def local_state():
    require(not os.getenv("COMPOSE_REMOVE_ORPHANS") and os.getenv("IACOCKPIT_PORT", "8080") == "8080",
            "Unexpected environment override")
    db = pg.inspect("iacockpit-db-1")
    require(db["State"]["Health"]["Status"] == "healthy" and any(
        m.get("Name") == DB_VOLUME and m["Destination"] == pg.DATA for m in db["Mounts"]),
        "Existing healthy database required")
    ids = pg.docker("ps", "-aq", "--filter", "name=^/iacockpit-app-1$")
    app = pg.inspect("iacockpit-app-1") if ids else None
    if app:
        labels = app["Config"]["Labels"]
        require(labels.get("com.docker.compose.project") == "iacockpit"
                and labels.get("com.docker.compose.service") == "app", "Unexpected app owner")
    return db["Id"], app


def catalog_source(kind, source):
    if kind == "bind":
        return host_path(source)
    require(kind == "volume" and source == CATALOG_VOLUME, "Unknown catalog volume")
    return CATALOG_VOLUME


def check_volume(name):
    volume, = json.loads(pg.docker("volume", "inspect", name))
    require(volume.get("Name") == name and volume.get("Driver") == "local"
            and "Options" in volume and volume["Options"] in (None, {}),
            "Expected a local application volume")


def require_volume_root(subpath):
    require(not subpath, "Volume subpaths are not supported")


def check_installed_mounts(container):
    # Docker reports the volume name in Mounts but its subpath in HostConfig.
    for mount in container["HostConfig"].get("Mounts") or ():
        require_volume_root((mount.get("VolumeOptions") or {}).get("Subpath"))


def check_database_environment(environment):
    reason = "Unknown installed database connection"
    require(isinstance(environment, list) and environment, reason)
    seen = set()
    for pair in environment:
        require(isinstance(pair, str), reason)
        key, separator, value = pair.partition("=")
        require(separator and re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", key) and key not in seen
                and key not in pg.CONNECTION_OVERRIDES and (key != "PGDATA" or value == pg.DATA), reason)
        seen.add(key)


def check_database_host(extra_hosts):
    # Docker uses host:address, Compose also accepts host=address and mappings.
    for entry in extra_hosts or ():
        host = re.split(r"[:=]", entry, maxsplit=1)[0]
        require(host.lower().rstrip(".") != "db" and not re.search(r"\s", host),
                "Unexpected database host override")


def check_database_network(db, app):
    """Match the installed app's db lookup to the selected container on its Compose network."""
    reason = "Unverified database network identity"
    application = pg.inspect(app)
    networks = application.get("NetworkSettings", {}).get("Networks")
    require(networks and len(networks) == 1, reason)
    name, = networks
    network = networks[name].get("NetworkID")
    require(network, reason)
    members = json.loads(pg.docker("network", "inspect", "--format", "{{json .Containers}}", network))
    require(isinstance(members, dict) and {app, db} <= members.keys(), reason)

    # A single DNS response need not expose every container claiming the alias.
    address = None
    for identifier in members:
        item = application if identifier == app else pg.inspect(identifier)
        endpoint = item["NetworkSettings"]["Networks"].get(name)
        require(item["Id"] == identifier and endpoint and endpoint.get("NetworkID") == network, reason)
        names = [item["Name"].lstrip("/"), *(endpoint.get("Aliases") or ()), *(endpoint.get("DNSNames") or ())]
        owns_alias = any(alias.lower().rstrip(".") == "db" for alias in names)
        require(owns_alias == (identifier == db), reason)
        if identifier == db:
            address = endpoint.get("IPAddress")

    # getent repeats the same address for different socket types.
    try:
        lookup = pg.docker("exec", app, "getent", "ahosts", "db")
    except subprocess.CalledProcessError:
        raise store.RecoveryError(reason) from None
    require(address and {line.split()[0] for line in lookup.splitlines() if line.strip()} == {address}, reason)


def installed(db, app):
    item = pg.inspect(db)
    check_database_environment(item["Config"].get("Env"))
    check_installed_mounts(item)
    mount, = item["Mounts"]
    labels = item["Config"]["Labels"]
    require(labels.get("com.docker.compose.project") == "iacockpit"
            and labels.get("com.docker.compose.service") == "db"
            and mount.get("Name") == DB_VOLUME and mount["Destination"] == pg.DATA
            and mount["Type"] == "volume" and mount["RW"], "Unknown database mount")
    check_volume(DB_VOLUME)
    if not app:
        return None
    check_database_host(app["HostConfig"].get("ExtraHosts"))
    check_installed_mounts(app)
    mount, = app["Mounts"]
    require(mount["Destination"] == "/catalog" and not mount["RW"], "Expected read-only catalog")
    config = app["Config"]
    env = dict(pair.split("=", 1) for pair in config["Env"])
    require(len(env) == len(config["Env"]) and APP_SETTINGS.items() <= env.items()
            and env.keys() <= APP_ENV | RUNTIME_ENV | {"JAVA_OPTS"}
            and env.get("JAVA_OPTS") in (None, " ".join(JAVA_OPTIONS)),
            "Unknown installed data sources")
    require(not config.get("Cmd") and config.get("Entrypoint") in (LOCAL_ENTRYPOINT, COMPOSE_ENTRYPOINT),
        "Unknown installed application command")
    source = catalog_source(mount["Type"], mount.get("Name") or mount["Source"])
    if source == CATALOG_VOLUME:
        check_volume(CATALOG_VOLUME)
    return source


def candidate(config, image):
    services = config["services"]
    require(set(services) == {"app", "db"} and not config.get("configs") and not config.get("secrets"),
            "Unknown candidate sources")
    app, db = services["app"], services["db"]
    check_database_host(app.get("extra_hosts"))
    for service in (db, app):
        require(not any(service.get(key) for key in ("volumes_from", "tmpfs", "devices")),
                "Unexpected storage configuration")
        require(all(service.get(key) is None for key in ("command", "entrypoint", "env_file")),
                "Unknown candidate overrides")
    database_env = db.get("environment", {})
    require(database_env.keys() <= {"POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB"}
            and all(database_env.get(key, "iacockpit") == "iacockpit" for key in ("POSTGRES_USER", "POSTGRES_DB")),
            "Unknown database settings")
    db_mount, = db["volumes"]
    catalog, = app["volumes"]
    for mount in (db_mount, catalog):
        require_volume_root(mount.get("volume", {}).get("subpath"))
    require(db["image"] == pg.IMAGE and db_mount["type"] == "volume" and db_mount["target"] == pg.DATA
            and db_mount["source"] == "db-data" and not db_mount.get("read_only"), "Unknown database")
    require(app["image"] == image and APP_SETTINGS.items() <= app["environment"].items()
            and app["environment"].keys() <= APP_ENV
            and catalog["target"] == "/catalog" and catalog.get("read_only"), "Unknown app storage")
    for key, volume in config["volumes"].items():
        require(key in ("profile-catalog", "db-data") and volume["name"] == "iacockpit_" + key
                and not volume.get("driver_opts") and not volume.get("external")
                and volume.get("driver", "local") == "local", "Unknown candidate volume")
    require("db-data" in config["volumes"], "Missing database declaration")
    if catalog["type"] == "volume":
        return catalog_source("volume", config["volumes"][catalog["source"]]["name"])
    return catalog_source(catalog["type"], catalog["source"])


def checksum(data):
    value = zlib.crc32(b"".join(data.splitlines()))
    return value if value < 2**31 else value - 2**32


def check_properties(data):
    """Accept only the unambiguous key=value syntax used by the local release."""
    settings = {}
    for line in data.decode("utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith(("#", "!")):
            continue
        key, separator, value = line.partition("=")
        require(separator and "\\" not in line and key not in settings
                and (key in PACKAGED_SETTINGS or key in OTHER_PROPERTIES), "Unknown packaged configuration")
        settings[key] = value
    require(PACKAGED_SETTINGS.items() <= settings.items(), "Unsupported packaged data sources")


def check_package(package):
    """Check configuration and migrations across the app and project modules."""
    found = {}
    configured = False
    with tarfile.open(package) as archive:
        for member in archive:
            path = member.name
            require(not path.startswith("quarkus-app/config/") and path != "quarkus-app/.env",
                    "External candidate configuration")
            app = path.startswith("quarkus-app/app/")
            if not (app or path.startswith("quarkus-app/lib/main/org.jaalon.")) or not path.endswith(".jar"):
                continue
            with zipfile.ZipFile(io.BytesIO(archive.extractfile(member).read())) as jar:
                for entry in jar.infolist():
                    if entry.is_dir():
                        continue
                    name = entry.filename
                    if name == "application.properties":
                        require(app and not configured, "Unexpected application configuration")
                        check_properties(jar.read(entry))
                        configured = True
                    elif re.fullmatch(r"(application|META-INF/microprofile-config)(-[^/]*)?\.(properties|ya?ml)", name):
                        raise store.RecoveryError("Additional packaged configuration")
                    elif name.startswith("db/migration/"):
                        migration = name.removeprefix("db/migration/")
                        require(migration not in found, "Duplicate migration")
                        found[migration] = checksum(jar.read(entry))
    require(configured, "Missing application configuration")
    require(found == pg.MIGRATIONS, "Unsupported candidate migrations")


def application(app):
    identifier = app.get("Image")
    require(isinstance(identifier, str) and re.fullmatch("sha256:[0-9a-f]{64}", identifier),
            "Invalid installed image ID")
    image, = json.loads(pg.docker("image", "inspect", identifier))
    config = image["Config"]
    labels = app["Config"]["Labels"]
    require(image.get("Id") == identifier and labels.get("com.docker.compose.image", identifier) == identifier
            and config["Entrypoint"] == app["Config"]["Entrypoint"], "Inconsistent installed image")
    keys = ("org.opencontainers.image.revision", "io.iacockpit.package")
    image_labels = config["Labels"] or {}
    if config["Entrypoint"] == COMPOSE_ENTRYPOINT:
        require(all(key not in labels and key not in image_labels for key in keys),
                "Unexpected promotion labels on Compose build")
        return dict(source="compose", image=identifier)
    revision, digest = (labels.get(key) for key in keys)
    require(config["Entrypoint"] == LOCAL_ENTRYPOINT
            and isinstance(revision, str) and re.fullmatch("[0-9a-f]{40}", revision)
            and isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest)
            and all(image_labels.get(key) == labels[key] for key in keys),
            "Invalid installed promotion labels")
    return dict(revision=revision, package=digest, image=identifier)


def identity(identifier):
    item = pg.inspect(identifier)
    require(item["Id"] == identifier and item["State"]["Running"], "Source unavailable")
    return item["Name"], item["Image"], item["State"]["StartedAt"]


def capture(root, db, app, version, *, operation=None):
    directory = store.generation(root)
    dump = directory / "postgres.dump"
    catalog = directory / "catalog.tar"
    migrations = pg.schema(db)["migrations"]
    names = pg.tables_for(migrations)
    with pg.locked(db, names):
        sources = identity(db), identity(app)
        schema = pg.schema(db, expected_migrations=migrations)
        before = pg.catalog(app, directory / "before.tar")
        instant = datetime.now(timezone.utc).isoformat()
        database = pg.snapshot(db, names)
        pg.dump(db, dump)
        files = pg.catalog(app, catalog)
        after = pg.catalog(app, directory / "after.tar")
        require(before == files == after, "Catalog changed during backup")
        require(pg.snapshot(db, names) == database and pg.schema(db) == schema, "Database changed during backup")
        require((identity(db), identity(app)) == sources, "Source changed during backup")
    for part in ("before.tar", "after.tar"):
        (directory / part).unlink()
    manifest = directory / "manifest.json"
    store.write_json(manifest, dict(format=1, generation=directory.name, created=instant, application=version,
                                    schema=schema, database=database, catalog=files, excluded=EXCLUDED,
                                    files={p.name: store.sha256(p) for p in (dump, catalog)}))
    digest = store.sha256(manifest)
    data = store.validate(directory, digest)
    pg.restore(directory, data, operation=operation)
    store.validate(directory, digest)
    store.publish(directory, digest)
    return directory.name


def backup(state, db, app, *, release=None, operation=None):
    source = installed(db, app)
    locations = [source] if isinstance(source, Path) else []
    if release:
        config, image, package = release
        covered = candidate(config, image)
        check_package(package)
        require(not app or covered == source, "Catalog source changed")
        if not app:
            if isinstance(covered, Path):
                store.separate(state.parent / "recovery", [covered])
            else:
                names = pg.docker("volume", "ls", "-q", "--filter", "name=" + covered).splitlines()
                require(all(covered in name and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name)
                            for name in names), "Unexpected volume listing")
                if covered in names:
                    check_volume(covered)
            pg.schema(db, first=True)
            return "empty-first-start"
    require(app, "Installed application required")
    version = application(app)
    check_database_network(db, app["Id"])
    return capture(storage(state, locations), db, app["Id"], version, operation=operation)


def diagnostic(error):
    message = failure_reason(error)
    pending = getattr(error, "recovery_pending", None)
    if isinstance(pending, store.RecoveryError):
        return message + " " + str(pending)
    return message


def failure_reason(error):
    if isinstance(error, store.RecoveryError):
        return str(error)
    if isinstance(error, KeyboardInterrupt):
        return "Interrupted. Check the last verified generation."
    if isinstance(error, FileExistsError):
        return "An operation or target already exists. Check the deployment lock."
    if isinstance(error, FileNotFoundError):
        return "Missing recovery file or executable. Check the verified copy and prerequisites."
    if isinstance(error, subprocess.SubprocessError):
        return "Local command failed. Check Docker, PostgreSQL and available resources."
    if isinstance(error, OSError):
        return "Storage unavailable. Check permissions and free space."
    return "Invalid data or configuration. Check the recovery guide."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["backup", "restore"],
                        help="backup verifies a new copy, restore keeps a new offline container")
    action = parser.parse_args().action
    operation = uuid4().hex
    print(operation, action, "started", flush=True)
    try:
        with operator(STATE):
            if action == "backup":
                generation = backup(STATE, *local_state(), operation=operation)
                print(operation, "Verified generation", generation)
            else:
                directory, data = store.latest(storage(STATE))
                db = pg.restore(directory, data, keep=True, operation=operation)
                print(operation, "Restored generation", directory.name, "in isolated container", db)
    except (Exception, KeyboardInterrupt) as error:
        # Docker diagnostics and underlying paths may contain personal data.
        print(operation, action, "failed:", diagnostic(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
