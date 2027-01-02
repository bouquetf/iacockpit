"""Synthetic, Docker-free tests for the local recovery boundary."""
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
import unittest
import zipfile
from contextlib import ExitStack, nullcontext, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import call, mock_open, patch

import recovery
import recovery_drill as drill
import recovery_postgres as pg
import recovery_store as store

SECRET = "synthetic-private-value"


def database_snapshot(sequence):
    return dict(sequence=sequence, tables={name: dict(rows=1, sha256="d" * 64) for name in pg.TABLES})


def add_file(archive, name, content):
    item = tarfile.TarInfo(name)
    item.size = len(content)
    archive.addfile(item, io.BytesIO(content))


def catalog(app, path):
    with store.create_file(path) as output, tarfile.open(fileobj=output, mode="w") as archive:
        root = tarfile.TarInfo(".")
        root.type = tarfile.DIRTYPE
        archive.addfile(root)
        add_file(archive, "./.git/HEAD", b"ref: refs/heads/main")
        add_file(archive, "./profile", SECRET.encode())
    return store.inventory(path)


class DockerInventory:
    """Model accepted requests independently of the client's response."""

    def __init__(self):
        self.volumes = {"foreign": {}, "retained": {}}
        self.containers = {"foreign": {"Id": "a" * 64}, "retained": {"Id": "b" * 64}}
        self.removed = []
        self.interrupt = lambda stage: None
        self.unavailable = False
        self.refuse = None

    def snapshot(self):
        return json.dumps([self.volumes, self.containers], sort_keys=True)

    def __call__(self, *args, **kwargs):
        if self.unavailable:
            raise OSError(SECRET)
        if args[:2] in (("volume", "ls"), ("container", "ls")):
            key, pattern = args[-1].split("=", 1)
            if args[0] == "volume":
                return "\n".join(name for name in self.volumes if re.search(pattern, name))
            if key == "volume":
                return "\n".join(item["Id"] for item in self.containers.values()
                                 if any(m.get("Name") == pattern for m in item.get("Mounts", [])))
            if key == "id":
                return next((item["Id"] for item in self.containers.values() if item["Id"] == pattern), "")
            return "\n".join(item["Id"] for name, item in self.containers.items() if re.search(pattern, "/" + name))
        labels = dict(args[i + 1].split("=", 1) for i, arg in enumerate(args) if arg == "--label")
        if args[:2] == ("volume", "create"):
            name = args[-1]
            self.volumes[name] = dict(Name=name, Labels=labels, Driver="local")
            self.interrupt("volume")
            return name
        if args[0] == "create":
            name = args[args.index("--name") + 1]
            mounts = ([dict(Type="volume", Name=name, Destination=pg.DATA)] if "--mount" in args
                      else [dict(Type="tmpfs", Destination=pg.DATA)])
            item = dict(Id=f"{len(self.containers):064x}", Name="/" + name, Config=dict(Labels=labels),
                        Image="image", HostConfig=dict(NetworkMode=args[args.index("--network") + 1]), Mounts=mounts)
            self.containers[name] = item
            self.interrupt("container")
            return item["Id"]
        if args[:2] == ("volume", "inspect"):
            return json.dumps([self.volumes[args[-1]]])
        if args[:2] == ("container", "inspect"):
            return json.dumps([item for item in self.containers.values() if item["Id"] == args[-1]])
        if args[0] == "rm":
            if self.refuse == "container":
                raise OSError(SECRET)
            name = next(name for name, item in self.containers.items() if item["Id"] == args[-1])
            del self.containers[name]
            self.removed.append(("container", name))
            return args[-1]
        if args[:2] == ("volume", "rm"):
            if self.refuse == "volume" or args[-1] in self.containers:
                raise OSError(SECRET)
            del self.volumes[args[-1]]
            self.removed.append(("volume", args[-1]))
            return args[-1]
        if args[0] in ("start", "exec", "restart"):
            return ""
        raise AssertionError(args)


class CreationTests(unittest.TestCase):
    def setUp(self):
        self.docker = self.enterContext(patch.object(pg, "docker"))
        for method in ("image_id", "schema", "ready", "endpoint"):
            self.enterContext(patch.object(pg, method, return_value="image"))
        self.enterContext(patch.object(drill.runtime, "local_host", return_value="image"))
        self.enterContext(patch.object(store, "write_json"))
        self.trial_remove = self.enterContext(patch.object(drill.Trial, "remove", side_effect=AssertionError))
        self.inventory = DockerInventory()
        self.docker.side_effect = self.inventory
        self.data = dict(schema=dict(migrations=pg.MIGRATIONS, postgres="170001"),
                         database=database_snapshot("1|t"), catalog={})

    def test_lost_create_response(self):
        for stage in ("volume", "container", "trial"):
            for failure in (KeyboardInterrupt(), subprocess.TimeoutExpired(SECRET, 1)):
                with self.subTest(stage=stage, error=type(failure).__name__):
                    inventory = DockerInventory()
                    self.docker.side_effect = inventory
                    before = inventory.snapshot()

                    def interrupt(step):
                        if step == stage or stage == "trial":
                            raise failure

                    inventory.interrupt = interrupt
                    with self.assertRaises(type(failure)) as caught:
                        if stage == "trial":
                            drill.clean_trial(Path("synthetic"))
                        else:
                            with pg.fresh(keep=True):
                                self.fail("Interrupted creation completed")
                    self.assertIs(caught.exception, failure)
                    self.assertEqual(inventory.snapshot(), before)
                    expected = {"volume": ["volume"], "container": ["container", "volume"], "trial": ["container"]}
                    self.assertEqual([kind for kind, _ in inventory.removed], expected[stage])

    def test_explicit_restore_survives_temporary_restore_and_name_collision(self):
        operation = "d" * 32
        name = "iac064-" + operation
        self.enterContext(patch.object(Path, "open", mock_open()))
        self.enterContext(patch.object(Path, "unlink"))
        self.enterContext(patch.object(pg, "snapshot", return_value=database_snapshot("1|t")))
        self.enterContext(patch.object(pg, "catalog", return_value={}))
        directory = Path("synthetic")
        db = pg.restore(directory, self.data, keep=True, operation=operation)
        item = self.inventory.containers[name]
        self.assertEqual(item["Id"], db)
        self.assertEqual(item["HostConfig"]["NetworkMode"], "none")
        labels = self.inventory.volumes[name]["Labels"]
        self.assertEqual(labels, item["Config"]["Labels"])
        self.assertEqual(labels[pg.OWNER], name)
        self.assertNotEqual(labels[pg.OWNER + ".attempt"], operation)
        before = self.inventory.snapshot()
        with self.assertRaisesRegex(store.RecoveryError, "exists"), pg.fresh(operation=operation):
            self.fail("Existing target reused")
        pg.restore(directory, self.data)
        self.assertEqual(before, self.inventory.snapshot())
        self.assertEqual([kind for kind, _ in self.inventory.removed], ["container", "volume"])

    def test_trial_checks_probe_and_removes_only_its_container(self):
        before = self.inventory.snapshot()

        def remove(candidate):
            item = self.inventory.containers["iac064-" + candidate.attempt + "-app"]
            self.inventory("rm", "-f", item["Id"])

        self.trial_remove.side_effect = remove
        with patch.object(Path, "read_text", return_value=drill.MARKER), redirect_stdout(io.StringIO()):
            drill.clean_trial(Path("synthetic"))
        self.trial_remove.assert_called_once()
        self.assertEqual(before, self.inventory.snapshot())

    def test_trial_with_changed_ownership_is_preserved(self):
        def interrupt(stage):
            item = list(self.inventory.containers.values())[-1]
            item["Config"]["Labels"][pg.OWNER + ".attempt"] = "other"
            raise KeyboardInterrupt

        self.inventory.interrupt = interrupt
        with self.assertRaises(KeyboardInterrupt) as caught:
            drill.clean_trial(Path("synthetic"))
        self.assertIn("Cleanup unconfirmed", recovery.diagnostic(caught.exception))
        self.trial_remove.assert_not_called()
        self.assertEqual([], self.inventory.removed)

    def test_changed_identity_or_attachment_prevents_either_removal(self):
        operation = "c" * 32
        name = "iac064-" + operation
        for change in ("volume", "container", "name", "id", "mount", "shared"):
            with self.subTest(change=change):
                inventory = DockerInventory()
                self.docker.side_effect = inventory
                with self.assertRaisesRegex(store.RecoveryError, "Cleanup unconfirmed"), pg.fresh(operation=operation):
                    item = inventory.containers[name]
                    if change == "volume":
                        inventory.volumes[name]["Labels"][pg.OWNER + ".attempt"] = "other"
                    elif change == "container":
                        item["Config"]["Labels"][pg.OWNER + ".attempt"] = "other"
                    elif change == "name":
                        item["Name"] = "/other"
                    elif change == "id":
                        item["Id"] = "e" * 64
                    elif change == "mount":
                        item["Mounts"][0]["Name"] = "foreign"
                    else:
                        inventory.containers["foreign"]["Mounts"] = item["Mounts"]
                    before = inventory.snapshot()
                self.assertEqual(before, inventory.snapshot())
                self.assertEqual([], inventory.removed)

    def test_cli_retains_primary_diagnostic_and_correlates_pending_cleanup(self):
        self.enterContext(patch.object(recovery, "operator", return_value=nullcontext()))
        self.enterContext(patch.object(recovery, "storage"))
        self.enterContext(patch.object(store, "latest", return_value=(Path("synthetic"), self.data)))
        self.enterContext(patch.object(recovery.sys, "argv", ["recovery.py", "restore"]))
        for refusal in ("offline", "container", "volume"):
            with self.subTest(refusal=refusal):
                inventory = DockerInventory()
                self.docker.side_effect = inventory
                before = inventory.snapshot()
                output = io.StringIO()

                def interrupt(stage):
                    if stage == "container":
                        inventory.unavailable = refusal == "offline"
                        inventory.refuse = refusal
                        if inventory.unavailable:
                            raise KeyboardInterrupt
                        raise subprocess.TimeoutExpired(SECRET, 1)

                inventory.interrupt = interrupt
                targets = []
                factory = pg.Target

                def track(*args):
                    targets.append(factory(*args))
                    return targets[-1]

                with patch.object(pg, "Target", side_effect=track), redirect_stdout(output), redirect_stderr(output):
                    self.assertEqual(recovery.main(), 1)
                target, = targets
                report = output.getvalue()
                self.assertEqual(target.name, "iac064-" + report.split()[0])
                self.assertIn("Interrupted" if inventory.unavailable else "Local command failed", report)
                self.assertIn("Cleanup unconfirmed for " + target.name + ", attempt " + target.attempt, report)
                self.assertIn("Restore Docker access", report)
                self.assertNotIn(SECRET, report)
                self.assertIn(target.name, inventory.volumes)
                self.assertEqual(target.name in inventory.containers, refusal != "volume")
                inventory.unavailable = False
                inventory.refuse = None
                target.cleanup()
                self.assertEqual(before, inventory.snapshot())


class TemporaryCase(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.dict(os.environ, {"JENKINS_HOME": "", "JENKINS_URL": "",
                                                         "IACOCKPIT_TEST_ATTEMPT": "", "WORKSPACE": ""}))
        self.temp = Path(self.stack.enter_context(tempfile.TemporaryDirectory(prefix="iac064-"))).resolve()
        self.root = self.temp / "recovery"
        self.root.mkdir(mode=0o700)
        self.docker = self.stack.enter_context(patch.object(pg, "docker", side_effect=AssertionError))


class StorageTests(TemporaryCase):
    def test_private_generation_and_shared_operator_lock(self):
        store.initialize(self.root, [recovery.ROOT])
        directory = store.generation(self.root)
        store.write_json(directory / "file", {})
        store.private(directory, directory / "file")
        with recovery.operator(self.temp / "local"):
            with self.assertRaises(FileExistsError), recovery.operator(self.temp / "local"):
                self.fail("Overlapping operation")

    def test_rejects_non_private_store(self):
        if os.name == "nt":
            with patch.object(store.subprocess, "run") as acl:
                acl.return_value.returncode = 1
                with self.assertRaisesRegex(ValueError, "Private Windows"):
                    store.private(self.root)
        else:
            self.root.chmod(0o755)
            with self.assertRaisesRegex(ValueError, "Private access"):
                store.private(self.root)

    def test_shared_location_ci_and_test_forbidden(self):
        for location in (self.temp, self.root, self.root / "shared"):
            with self.assertRaisesRegex(ValueError, "overlaps"):
                store.initialize(self.root, [location])
        for key in ("IACOCKPIT_TEST_ATTEMPT", "JENKINS_HOME", "JENKINS_URL"):
            with patch.dict(os.environ, {key: "synthetic"}), self.assertRaisesRegex(ValueError, "CI"):
                store.initialize(self.root, [])

    def test_bind_mount_excludes_private_storage(self):
        self.docker.side_effect = ["id", json.dumps([dict(Type="bind", Source=str(self.temp))])]
        with self.assertRaisesRegex(ValueError, "overlaps"):
            recovery.storage(self.temp / "local")

    def test_links_and_parent_traversal_refused(self):
        archive = self.root / "catalog.tar"
        for kind, name in [(tarfile.SYMTYPE, "link"), (tarfile.REGTYPE, "../outside")]:
            with tarfile.open(archive, "w") as tar:
                item = tarfile.TarInfo(name)
                item.type = kind
                tar.addfile(item)
            with self.assertRaisesRegex(ValueError, "Unsupported catalog"):
                store.inventory(archive)

    def test_private_diagnostics(self):
        output = io.StringIO()
        with patch.object(recovery, "STATE", self.temp / "local"), \
                patch.object(recovery, "local_state", return_value=("db", {"secret": SECRET})), \
                patch.object(recovery, "backup", side_effect=["verified", ValueError(SECRET)]), \
                patch.object(recovery.sys, "argv", ["recovery.py", "backup"]), \
                redirect_stdout(output), redirect_stderr(output):
            self.assertEqual(recovery.main(), 0)
            self.assertEqual(recovery.main(), 1)
        self.assertIn("Verified generation", output.getvalue())
        self.assertIn("backup failed", output.getvalue())
        self.assertNotIn(SECRET, output.getvalue())


class InstalledContainers:
    resolution = "192.0.2.2 STREAM db\n192.0.2.2 DGRAM\n192.0.2.2 RAW"

    def installed_containers(self):
        database = {"Config": {"Labels": {"com.docker.compose.project": "iacockpit",
                                          "com.docker.compose.service": "db"},
                               "Env": ["PGDATA=" + pg.DATA, "PG_MAJOR=17", "POSTGRES_USER=iacockpit",
                                       "POSTGRES_DB=iacockpit"]},
                    "HostConfig": {"Mounts": [dict(Type="volume", Target=pg.DATA, VolumeOptions={})]},
                    "Mounts": [dict(Type="volume", Name=recovery.DB_VOLUME, Destination=pg.DATA, RW=True)]}
        app = {"Config": {"Env": [f"{key}={value}" for key, value in recovery.APP_SETTINGS.items()],
                          "Entrypoint": recovery.LOCAL_ENTRYPOINT},
               "HostConfig": {"Mounts": [dict(Type="volume", Target="/catalog", VolumeOptions={})]},
               "Mounts": [dict(Type="volume", Name=recovery.CATALOG_VOLUME, Destination="/catalog", RW=False)]}
        database.update(Id="db", State={"Health": {"Status": "healthy"}})
        app.update(Id="app", Image="sha256:" + "a" * 64, State={"Health": {"Status": "healthy"}})
        app["Config"]["Labels"] = {"com.docker.compose.project": "iacockpit", "com.docker.compose.service": "app"}
        self.members = {"app": app, "db": database}
        for index, (service, container) in enumerate(self.members.items(), 1):
            name = "iacockpit-" + service + "-1"
            endpoint = dict(NetworkID="shared", IPAddress=f"192.0.2.{index}", Aliases=[name, service])
            container.update(Name="/" + name, NetworkSettings={"Networks": {"iacockpit_default": endpoint}})
        self.enterContext(patch.object(pg, "inspect", side_effect=lambda name: self.members.get(name) or
                                       {"iacockpit-app-1": app, "iacockpit-db-1": database}[name]))
        self.enterContext(patch.object(recovery, "check_volume"))
        return database, app


class GenerationTests(InstalledContainers, TemporaryCase):
    def setUp(self):
        super().setUp()
        self.stack.enter_context(patch.object(pg, "locked", return_value=nullcontext()))
        self.stack.enter_context(patch.object(pg, "schema", return_value=dict(postgres="170001",
                                                                             migrations=pg.MIGRATIONS)))
        self.stack.enter_context(patch.object(recovery, "identity", return_value=("name", "image", "started")))
        self.snapshot = self.stack.enter_context(patch.object(pg, "snapshot", return_value=database_snapshot("1|t")))
        self.catalog = self.stack.enter_context(patch.object(pg, "catalog", side_effect=catalog))
        self.stack.enter_context(patch.object(pg, "dump", side_effect=self.dump))
        self.restore = self.stack.enter_context(patch.object(pg, "restore"))

    @staticmethod
    def dump(db, path):
        with store.create_file(path) as output:
            output.write(b"synthetic-dump")

    def capture(self):
        return recovery.capture(self.root, "db", "app", drill.VERSION.copy())

    def installed_backup(self, app, labels):
        image = dict(Id=app["Image"], Config=dict(Labels=labels, Entrypoint=app["Config"]["Entrypoint"]))
        self.docker.side_effect = ["app", json.dumps([image]), json.dumps(dict.fromkeys(self.members, {})),
                                   self.resolution, ""]
        with patch.dict(os.environ, COMPOSE_REMOVE_ORPHANS="", IACOCKPIT_PORT="8080"):
            generation = recovery.backup(self.temp / "local", *recovery.local_state())
        self.docker.assert_any_call("image", "inspect", app["Image"])
        self.docker.assert_any_call("exec", app["Id"], "getent", "ahosts", "db")
        directory, manifest = store.latest(self.root)
        self.assertEqual(directory.name, generation)
        self.restore.assert_called_once()
        return manifest["application"]

    def test_backup_identifies_compose_build(self):
        _, app = self.installed_containers()
        app["Config"]["Entrypoint"] = ["sh", "-c", "java $JAVA_OPTS -jar /app/quarkus-run.jar"]
        app["Config"]["Env"].append("JAVA_OPTS=" + " ".join(recovery.JAVA_OPTIONS))
        self.assertEqual(self.installed_backup(app, {}), dict(source="compose", image=app["Image"]))

    def test_backup_identifies_promoted_package(self):
        _, app = self.installed_containers()
        labels = {"org.opencontainers.image.revision": "b" * 40, "io.iacockpit.package": "c" * 64}
        app["Config"]["Labels"].update(labels)
        self.assertEqual(self.installed_backup(app, labels),
                         dict(revision="b" * 40, package="c" * 64, image=app["Image"]))

    def test_missing_corrupt_or_swapped_parts_refused(self):
        directory = self.root / self.capture()
        self.restore.assert_called_once()
        manifest = (directory / "manifest.json").read_text()
        self.assertNotIn(SECRET, manifest)
        self.assertIn(".git/HEAD", manifest)
        for name in ("catalog.tar", "postgres.dump", "manifest.json"):
            path = directory / name
            with self.subTest(name=name):
                original = path.read_bytes()
                path.write_bytes(original + b"x")
                with self.assertRaisesRegex(ValueError, "Changed"):
                    store.latest(self.root)
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    store.latest(self.root)
                with store.create_file(path) as output:
                    output.write(original)

    def test_interruption_and_failed_restore_keep_previous_reference(self):
        first = self.capture()
        self.restore.side_effect = [KeyboardInterrupt, ValueError("Restore failed")]
        for error in (KeyboardInterrupt, ValueError):
            with self.assertRaises(error):
                self.capture()
            self.assertEqual(store.latest(self.root)[0].name, first)

    def test_atomic_publication_failure_keeps_previous_reference(self):
        first = self.capture()
        with patch.object(Path, "replace", side_effect=OSError), self.assertRaises(OSError):
            self.capture()
        self.assertEqual(store.latest(self.root)[0].name, first)

    def test_unstable_catalog_or_sequence_never_published(self):
        self.catalog.side_effect = [{"v": 1}, {"v": 2}, {"v": 1}]
        with self.assertRaisesRegex(ValueError, "Catalog changed"):
            self.capture()
        self.catalog.side_effect = catalog
        self.snapshot.side_effect = [database_snapshot("1|t"), database_snapshot("2|t")]
        with self.assertRaisesRegex(ValueError, "Database changed"):
            self.capture()
        self.restore.assert_not_called()
        self.assertFalse((self.root / "verified.json").exists())


def configuration():
    return {
        "services": {
            "db": {"image": pg.IMAGE, "volumes": [dict(type="volume", target=pg.DATA, source="db-data")],
                   "environment": dict(POSTGRES_USER="iacockpit", POSTGRES_PASSWORD=SECRET, POSTGRES_DB="iacockpit")},
            "app": {"image": "image", "environment": dict(recovery.APP_SETTINGS),
                    "volumes": [dict(type="volume", target="/catalog", source="profile-catalog",
                                     read_only=True)]},
        },
        "volumes": {"db-data": dict(name=recovery.DB_VOLUME),
                    "profile-catalog": dict(name=recovery.CATALOG_VOLUME)},
    }


class MountTests(InstalledContainers, unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(pg, "docker", side_effect=AssertionError))

    def test_installed_image_requires_immutable_id(self):
        _, app = self.installed_containers()
        for value in (None, "iacockpit-app:latest", "sha256:abc"):
            with self.subTest(value=value), patch.dict(app, Image=value), self.assertRaisesRegex(ValueError, "image ID"):
                recovery.application(app)
        pg.docker.assert_not_called()

    def test_promotion_metadata_cannot_be_downgraded(self):
        _, app = self.installed_containers()
        revision, package = "org.opencontainers.image.revision", "io.iacockpit.package"
        valid = {revision: "a" * 40, package: "b" * 64}
        promoted, compose = recovery.LOCAL_ENTRYPOINT, recovery.COMPOSE_ENTRYPOINT
        for entrypoint, container_labels, image_labels in (
                (promoted, {}, {}), (promoted, valid, {}), (promoted, {}, valid),
                (promoted, valid, {**valid, revision: "c" * 40}),
                (promoted, {revision: "bad", package: "b" * 64}, {revision: "bad", package: "b" * 64}),
                (compose, {revision: ""}, {}), (compose, {}, {package: "b" * 64}), (compose, valid, valid)):
            image = dict(Id=app["Image"], Config=dict(Labels=image_labels, Entrypoint=entrypoint))
            pg.docker.side_effect = [json.dumps([image])]
            with self.subTest(entrypoint=entrypoint, container=container_labels, image=image_labels), \
                    patch.dict(app["Config"], Entrypoint=entrypoint), \
                    patch.dict(app["Config"]["Labels"], container_labels), \
                    self.assertRaisesRegex(ValueError, "promotion labels"):
                recovery.application(app)

    def test_candidate_rejects_unknown_writable_or_extra_storage(self):
        self.assertEqual(recovery.candidate(configuration(), "image"), recovery.CATALOG_VOLUME)
        for change in (dict(read_only=False), dict(target="/other"), dict(type="tmpfs")):
            config = configuration()
            config["services"]["app"]["volumes"][0].update(change)
            with self.assertRaises(ValueError):
                recovery.candidate(config, "image")
        config = configuration()
        config["services"]["db"]["volumes"].append(dict(type="volume", target="/new"))
        with self.assertRaises(ValueError):
            recovery.candidate(config, "image")

    def test_installed_mount_must_be_read_only(self):
        _, app = self.installed_containers()
        app["Mounts"][0]["RW"] = True
        with self.assertRaisesRegex(ValueError, "read-only"):
            recovery.installed("db", app)

    def test_database_redirects_rejected_with_or_without_an_installed_app(self):
        database, app = self.installed_containers()
        env = database["Config"]["Env"]
        for key in ("PGHOST", "PGHOSTADDR", "PGPORT", "PGSERVICE", "PGSERVICEFILE", "PGDATABASE", "PGUSER"):
            with self.subTest(key=key), patch.dict(database["Config"], Env=[*env, key + "=" + SECRET]):
                for installed_app in (app, None):
                    with self.assertRaisesRegex(store.RecoveryError, "database connection") as caught:
                        recovery.installed("db", installed_app)
                    self.assertNotIn(SECRET, recovery.diagnostic(caught.exception))
        pg.docker.assert_not_called()

    def test_installed_database_requires_unambiguous_environment_and_data_path(self):
        database, app = self.installed_containers()
        config = database["Config"]
        del config["Env"]
        with self.assertRaisesRegex(store.RecoveryError, "database connection"):
            recovery.installed("db", app)
        for env in (None, {}, [], [None], ["PGHOST"], ["=invalid"], [" PGHOST=other"],
                    ["PGDATA=/other"], ["PGDATA="], ["PGDATA=" + pg.DATA] * 2):
            with self.subTest(env=env), patch.dict(config, Env=env), \
                    self.assertRaisesRegex(store.RecoveryError, "database connection"):
                recovery.installed("db", app)
        with patch.dict(config, Env=["POSTGRES_USER=iacockpit"]):
            self.assertEqual(recovery.installed("db", app), recovery.CATALOG_VOLUME)

    def test_installed_overrides_must_be_covered(self):
        _, app = self.installed_containers()
        env = app["Config"]["Env"]
        env.extend(["JAVA_HOME=/opt/java", "PATH=/bin", "IACOCKPIT_CHAT_ENABLED=true"])
        self.assertEqual(recovery.installed("db", app), recovery.CATALOG_VOLUME)
        with patch.dict(app["Config"], Cmd=["-Dquarkus.flyway.locations=db/extra"]), self.assertRaises(ValueError):
            recovery.installed("db", app)
        for override in ("QUARKUS_DATASOURCE__OTHER__JDBC_URL=other", "QUARKUS_FLYWAY_LOCATIONS=db/extra",
                         "JAVA_TOOL_OPTIONS=-Dquarkus.config.locations=other", env[0]):
            with self.subTest(override=override), patch.dict(app["Config"], Env=[*env, override]), \
                    self.assertRaises(ValueError):
                recovery.installed("db", app)

    def test_volume_roots_required_for_installed_and_candidate_sources(self):
        database, app = self.installed_containers()
        self.assertEqual(recovery.installed("db", app), recovery.candidate(configuration(), "image"))
        for service, container in (("db", database), ("app", app)):
            options = container["HostConfig"]["Mounts"][0]["VolumeOptions"]
            with self.subTest(installed=service), patch.dict(options, Subpath="nested"), \
                    self.assertRaisesRegex(ValueError, "Volume subpaths"):
                recovery.installed("db", app)
            config = configuration()
            config["services"][service]["volumes"][0]["volume"] = {"subpath": "nested"}
            with self.subTest(candidate=service), self.assertRaisesRegex(ValueError, "Volume subpaths"):
                recovery.candidate(config, "image")


class CoverageTests(TemporaryCase):
    def test_backup_schema_and_table_inventory_must_match(self):
        data = dict(schema=dict(postgres="170001", migrations=pg.MIGRATIONS_16),
                    database=database_snapshot("1|t"))
        with self.assertRaisesRegex(ValueError, "Restored database mismatch"):
            pg.validate_database(data)
        del data["database"]["tables"]["instruction_journal"]
        pg.validate_database(data)
        data["schema"]["migrations"] = pg.MIGRATIONS
        with self.assertRaisesRegex(ValueError, "Restored database mismatch"):
            pg.validate_database(data)
        with self.assertRaisesRegex(ValueError, "Incompatible schema"):
            pg.tables_for(dict(pg.MIGRATIONS_16, unknown=0))

    def test_postgres_rejects_mixed_journal_and_migration_versions(self):
        def replies(names, migrations):
            objects = "\n".join([name + ":r:p" for name in names] + ["audit_log_id_seq:S:p"])
            history = "\n".join(f"{name[1:6]}|{name}|{checksum}|t" for name, checksum in migrations.items())
            return ["170001", "", objects, history]

        for names, versions in ((pg.TABLES, pg.MIGRATIONS_16), (pg.TABLES_16, pg.MIGRATIONS)):
            with self.subTest(names=names), patch.object(pg, "sql", side_effect=replies(names, versions)), \
                    self.assertRaisesRegex(ValueError, "Flyway history"):
                pg.schema("db")
        with patch.object(pg, "sql", side_effect=replies(pg.TABLES_16, pg.MIGRATIONS_16)), \
                self.assertRaisesRegex(ValueError, "Incompatible schema"):
            pg.schema("db", expected_migrations=pg.MIGRATIONS)

    def test_postgres_clients_use_local_endpoints(self):
        self.docker.side_effect = None
        self.docker.return_value = "transaction"
        with patch.object(pg, "endpoint", return_value="local"), patch.object(pg.subprocess, "Popen") as process:
            process.return_value.__enter__.return_value.returncode = 0
            with pg.locked("db"):
                pg.dump("db", self.root / "postgres.dump")
        data = dict(schema=dict(postgres="170001", migrations=pg.MIGRATIONS),
                    database=database_snapshot("1|t"), catalog=catalog("app", self.root / "catalog.tar"))
        with patch.object(pg, "fresh", return_value=nullcontext("target")), patch.object(pg, "schema"), \
                patch.object(pg, "snapshot", return_value=data["database"]), patch.object(pg, "catalog", catalog):
            pg.restore(self.root, data)
        commands = [process.call_args.args[0], *(entry.args for entry in self.docker.call_args_list)]
        for client, count in (("psql", 3), ("pg_dump", 1), ("pg_restore", 1), ("sh", 1)):
            calls = [args for args in commands if client in args]
            self.assertEqual(len(calls), count)
            for args in calls:
                self.assertEqual(tuple(args[args.index("env"):args.index(client)]),
                                 ("env", "-u", "PGHOSTADDR", "-u", "PGSERVICE", "-u", "PGSERVICEFILE"))
                if client == "sh":
                    self.assertIn("pg_isready -h 127.0.0.1 -p 5432 -U iacockpit -d iacockpit", args[-1])
                    continue
                self.assertEqual(args[args.index("-h") + 1], "/var/run/postgresql")
                self.assertEqual(args[args.index("-p") + 1], "5432")
                self.assertEqual(args[args.index("-U") + 1], "iacockpit")
                self.assertEqual(args[args.index("-d") + 1], "iacockpit")

    def test_only_empty_database_allows_missing_app(self):
        release = (configuration(), "image", self.package())
        name = recovery.CATALOG_VOLUME
        listing = call("volume", "ls", "-q", "--filter", "name=" + name)
        inspect = call("volume", "inspect", name)
        local = json.dumps([dict(Name=name, Driver="local", Options=None)])
        for responses, expected in (([""], [listing]), ([name + "-other"], [listing]),
                                    ([name, local], [listing, inspect])):
            self.docker.reset_mock()
            self.docker.side_effect = responses * 2
            with self.subTest(responses=responses), patch.object(recovery, "installed", return_value=None), \
                    patch.object(pg, "sql", side_effect=["170001", "", "", "170001", "", "actions:r:p"]):
                self.assertEqual(recovery.backup(self.temp, "db", None, release=release), "empty-first-start")
                with self.assertRaisesRegex(ValueError, "Missing app"):
                    recovery.backup(self.temp, "db", None, release=release)
                self.assertEqual(self.docker.call_args_list, expected * 2)

    def test_unknown_first_start_volume_blocks_exemption(self):
        release = (configuration(), "image", self.package())
        name = recovery.CATALOG_VOLUME
        listing = call("volume", "ls", "-q", "--filter", "name=" + name)
        inspect = call("volume", "inspect", name)
        cases = [
            ([RuntimeError("listing failed")], RuntimeError),
            (["unexpected response"], ValueError),
            (["unknown volume " + name], ValueError),
            ([name, RuntimeError("inspection failed")], RuntimeError),
            ([name, "[]"], ValueError),
            ([name, json.dumps([dict(Name=name, Driver="local")])], ValueError),
            ([name, json.dumps([dict(Name=name, Driver="other", Options=None)])], ValueError),
            ([name, json.dumps([dict(Name=name, Driver="local", Options={"type": "other"})])], ValueError),
        ]
        for responses, error in cases:
            self.docker.reset_mock()
            self.docker.side_effect = responses
            with self.subTest(responses=responses), patch.object(recovery, "installed", return_value=None), \
                    patch.object(pg, "sql", side_effect=["170001", "", ""]):
                with self.assertRaises(error):
                    recovery.backup(self.temp, "db", None, release=release)
                self.assertEqual(self.docker.call_args_list, [listing, inspect][:len(responses)])

    def test_missing_app_requires_release(self):
        with patch.object(recovery, "installed", return_value=None), \
                self.assertRaisesRegex(ValueError, "Installed application required"):
            recovery.backup(self.temp, "db", None)
        self.docker.assert_not_called()

    def test_unknown_postgres_history_and_existing_target_rejected(self):
        objects = "\n".join([name + ":r:p" for name in pg.TABLES] + ["audit_log_id_seq:S:p"])
        with patch.object(pg, "sql", side_effect=["160001", "170001", "", objects, "unexpected"]):
            with self.assertRaisesRegex(ValueError, "PostgreSQL 17"):
                pg.schema("db")
            with self.assertRaisesRegex(ValueError, "history"):
                pg.schema("db")
        with self.assertRaisesRegex(ValueError, "schema"):
            pg.restore(self.temp, {"schema": {"migrations": {}}})
        self.docker.side_effect = ["existing"]
        with patch.object(pg, "image_id", return_value="image"), self.assertRaisesRegex(ValueError, "exists"), \
                pg.fresh():
            self.fail("Reused existing resource")
        self.docker.assert_called_once()

    def test_changed_transaction_cannot_verify_backup(self):
        with patch.object(pg, "endpoint", return_value="local"), patch.object(pg.subprocess, "Popen"), \
                patch.object(pg, "sql", side_effect=["one", "two"]), self.assertRaisesRegex(ValueError, "lock lost"):
            with pg.locked("db"):
                pass

    def test_post_restart_mismatch_is_fatal(self):
        (self.root / "postgres.dump").touch()
        data = {"schema": {"postgres": "170001", "migrations": pg.MIGRATIONS},
                "catalog": catalog("app", self.root / "catalog.tar"), "database": database_snapshot("2|t")}
        self.docker.side_effect = None
        with patch.object(pg, "fresh", return_value=nullcontext("db")), patch.object(pg, "schema"), \
                patch.object(pg, "snapshot", side_effect=[data["database"], database_snapshot("1|t")]), \
                patch.object(pg, "catalog", side_effect=catalog), patch.object(pg, "ready"), \
                self.assertRaisesRegex(ValueError, "Restored database mismatch"):
            pg.restore(self.root, data)
        self.docker.assert_any_call("restart", "db")

    def package(self, *, extra=None, module=None, altered=False):
        source = recovery.ROOT / "src/main/resources"
        app = {"db/migration/" + sql.name: sql.read_bytes() for sql in (source / "db/migration").glob("*.sql")}
        if altered:
            app[next(iter(app))] += b"SELECT 1;"
        app["application.properties"] = (source / "application.properties").read_bytes()
        app.update(extra or {})
        package = self.temp / "package.tar"
        with tarfile.open(package, "w") as archive:
            for name, entries in (("app/local.jar", app), ("lib/main/org.jaalon.workspace-1.jar", module or {})):
                data = io.BytesIO()
                with zipfile.ZipFile(data, "w") as jar:
                    for path, content in entries.items():
                        jar.writestr(path, content)
                add_file(archive, "quarkus-app/" + name, data.getvalue())
        return package

    def test_shipped_migrations_must_match_supported_inventory(self):
        recovery.check_package(self.package())
        extra = {"db/migration/V2__unsupported.sql": b"CREATE TABLE extra(id int);"}
        for change in (dict(extra=extra), dict(module=extra), dict(altered=True)):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "candidate migrations"):
                recovery.check_package(self.package(**change))
        name = next(iter(pg.MIGRATIONS))
        with self.assertRaisesRegex(ValueError, "Duplicate migration"):
            recovery.check_package(self.package(module={"db/migration/" + name: b"SELECT 1;"}))

    def test_unsupported_properties_block_first_start(self):
        properties = (recovery.ROOT / "src/main/resources/application.properties").read_bytes()
        locations = b"quarkus.flyway.locations=db/migration"
        extra = {"db/extra/V1.7.0__new.sql": b"SELECT 1;"}
        cases = {
            "locations": dict(extra={**extra, "application.properties": properties.replace(
                locations, locations + b",db/extra")}),
            "datasource": dict(extra={"application.properties": properties + b"\nquarkus.datasource.other.jdbc.url=other"}),
            "profile": dict(extra={"application.properties": properties + b"\n%prod.quarkus.flyway.locations=db/extra"}),
            "duplicate": dict(extra={"application.properties": properties + b"\n" + locations}),
            "profile file": dict(extra={"application-prod.properties": locations + b",db/extra"}),
            "module": dict(module={"META-INF/microprofile-config.properties": locations + b",db/extra"}),
        }
        for case, change in cases.items():
            with self.subTest(case=case), patch.object(recovery, "installed", return_value=None), \
                    patch.object(pg, "schema") as schema:
                release = configuration(), "image", self.package(**change)
                with self.assertRaises(ValueError):
                    recovery.backup(self.temp, "db", None, release=release)
                schema.assert_not_called()

    def test_resolved_configuration_rejects_unknown_sources(self):
        config = configuration()
        app = config["services"]["app"]
        app["environment"].update(QUARKUS_DATASOURCE_PASSWORD=SECRET, IACOCKPIT_CHAT_MODEL="local",
                                  IACOCKPIT_CHAT_DOCKER="true", IACOCKPIT_PROFILES_REVISIONS="")
        self.assertEqual(recovery.candidate(config, "image"), recovery.CATALOG_VOLUME)
        with patch.dict(config["services"]["db"]["environment"], PGDATA="/other"), self.assertRaises(ValueError):
            recovery.candidate(config, "image")
        for key in ("QUARKUS_FLYWAY_LOCATIONS", "QUARKUS_DATASOURCE__OTHER__JDBC_URL",
                    "QUARKUS_CONFIG_LOCATIONS", "JDK_JAVA_OPTIONS", "IACOCKPIT_OTHER_REPOSITORY"):
            with self.subTest(key=key), patch.dict(app["environment"], {key: "other"}), self.assertRaises(ValueError):
                recovery.candidate(config, "image")
        for key in ("command", "entrypoint"):
            with self.subTest(key=key), patch.dict(app, {key: ["-Dquarkus.flyway.locations=db/extra"]}), \
                    self.assertRaises(ValueError):
                recovery.candidate(config, "image")
