"""Synthetic recovery contracts. All Docker operations stay in memory."""
import hashlib
import io
import json
import subprocess
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from unittest.mock import patch

import deploy_local as deploy
import recovery
import recovery_postgres as pg
import recovery_store as store
import test_recovery as fixtures


def digest(content):
    return hashlib.sha256(content).hexdigest()


VERSION = dict(image="sha256:" + "a" * 64, revision="b" * 40, package="c" * 64)
COMPOSE = dict(source="compose", image=VERSION["image"])
SCHEMA = dict(postgres="170001", migrations=pg.MIGRATIONS)
DATABASE = dict(tables={name: dict(rows=1, sha256=digest(name.encode())) for name in pg.TABLES},
                sequence="1|t")


class RecoveryCase(fixtures.TemporaryCase):
    def setUp(self):
        super().setUp()
        # StorageTests covers host ACLs separately, including the Windows subprocess.
        self.enterContext(patch.object(store, "private"))
        self.enterContext(patch.object(recovery, "identity", return_value=("name", "image", "started")))
        self.enterContext(patch.object(pg, "locked", return_value=nullcontext()))
        self.enterContext(patch.object(pg, "schema", return_value=deepcopy(SCHEMA)))
        self.enterContext(patch.object(pg, "snapshot", return_value=deepcopy(DATABASE)))
        self.enterContext(patch.object(pg, "catalog", side_effect=fixtures.catalog))
        self.enterContext(patch.object(pg, "dump", side_effect=fixtures.GenerationTests.dump))
        self.enterContext(patch.object(pg, "image_id", return_value="image"))
        self.inventory = fixtures.DockerInventory()
        self.docker.side_effect = self.inventory
        self.before = self.inventory.snapshot()
        self.pointer = self.root / "verified.json"
        self.state = self.temp / "local"

    def capture(self):
        generation = recovery.capture(self.root, "db", "app", VERSION.copy())
        self.assertEqual(self.inventory.snapshot(), self.before)
        return self.root / generation

    def assert_json(self, actual, expected):
        # JSON serialization distinguishes true, 1 and 1.0, unlike dict equality.
        self.assertEqual(json.dumps(actual, sort_keys=True), json.dumps(expected, sort_keys=True))


class ManifestTests(RecoveryCase):
    def setUp(self):
        super().setUp()
        self.start = datetime.now(timezone.utc)
        self.directory = self.capture()
        self.end = datetime.now(timezone.utc)
        self.path = self.directory / "manifest.json"
        self.manifest = json.loads(self.path.read_bytes())
        self.reference = json.loads(self.pointer.read_bytes())
        self.witness = self.temp / "witness"
        self.witness.write_bytes(fixtures.SECRET.encode())
        self.docker.reset_mock()

    def test_published_inventory_and_verified_reference(self):
        directory, data = store.latest(self.root)
        self.assertEqual(directory, self.directory)
        self.assertRegex(directory.name, r"^[0-9a-f]{32}$")
        self.assert_json(self.reference, dict(generation=directory.name, sha256=digest(self.path.read_bytes())))
        created = datetime.fromisoformat(data["created"])
        self.assertEqual(created.tzinfo, timezone.utc)
        self.assertLessEqual(self.start, created)
        self.assertLessEqual(created, self.end)
        contents = {".git/HEAD": b"ref: refs/heads/main", "profile": fixtures.SECRET.encode()}
        catalog = {name: dict(mode=0o644, directory=False, size=len(body), sha256=digest(body))
                   for name, body in contents.items()}
        catalog["."] = dict(mode=0o644, directory=True)
        files = {name: digest((directory / name).read_bytes()) for name in ("postgres.dump", "catalog.tar")}
        expected = dict(format=1, generation=directory.name, created=data["created"], application=VERSION,
                        database=DATABASE, schema=SCHEMA, catalog=catalog, files=files,
                        excluded=["runtime environment", "images", "logs", "CI and TEST", "cluster roles"])
        self.assert_json(data, expected)
        self.assert_json(self.manifest, expected)
        self.assertEqual({p.name for p in directory.iterdir()}, {*files, "manifest.json"})

    def restore(self, output):
        with patch.object(recovery, "STATE", self.state), patch.object(recovery, "storage", return_value=self.root), \
                patch.object(recovery.sys, "argv", ["recovery.py", "restore"]), \
                redirect_stdout(output), redirect_stderr(output):
            return recovery.main()

    def copy_contents(self):
        return {p: p.read_bytes() for p in (*self.directory.iterdir(), self.pointer, self.witness)}

    def assert_restore_refused(self, reason, *, before_creation=True):
        before = self.copy_contents()
        start = self.docker.call_count
        output = io.StringIO()
        self.assertEqual(self.restore(output), 1)
        report = output.getvalue()
        self.assertIn("restore failed: " + reason, report)
        self.assertRegex(report, r"restore failed: \S")
        self.assertNotIn("Restored generation", report)
        self.assertNotIn(fixtures.SECRET, report)
        self.assertEqual(self.inventory.snapshot(), self.before)
        self.assertEqual(self.copy_contents(), before)
        calls = self.docker.call_args_list[start:]
        self.assertEqual(any(c.args[:2] == ("volume", "create") for c in calls), not before_creation)
        self.assertEqual(any(c.args[:1] == ("create",) for c in calls), not before_creation)

    def rewrite(self, data):
        self.path.write_bytes(json.dumps(data).encode())
        reference = dict(self.reference, sha256=digest(self.path.read_bytes()))
        self.pointer.write_bytes(json.dumps(reference).encode())

    def test_restore_keeps_a_restarted_target_for_each_provenance(self):
        for application in (VERSION, COMPOSE):
            with self.subTest(application=application):
                self.rewrite(dict(self.manifest, application=application))
                before = self.copy_contents()
                self.docker.reset_mock()
                containers = set(self.inventory.containers)
                output = io.StringIO()
                self.assertEqual(self.restore(output), 0)
                self.assertIn("Restored generation " + self.directory.name, output.getvalue())
                self.assertNotIn(fixtures.SECRET, output.getvalue())
                name, = set(self.inventory.containers) - containers
                self.assertIn(name, self.inventory.volumes)
                self.docker.assert_any_call("restart", self.inventory.containers[name]["Id"])
                self.assertEqual(self.copy_contents(), before)

    def test_catalog_drift_only_after_restart_prevents_publication(self):
        before = self.copy_contents()
        self.inventory.removed.clear()
        pg.snapshot.reset_mock()

        def catalog_after_restart(container, path):
            files = fixtures.catalog(container, path)
            if any(command.args == ("restart", container) for command in self.docker.call_args_list):
                del files["profile"]
            return files

        pg.catalog.side_effect = catalog_after_restart
        with self.assertRaisesRegex(store.RecoveryError, "Restored catalog mismatch"):
            self.capture()
        self.assertEqual(pg.snapshot.call_count, 4)
        self.assertEqual(self.inventory.snapshot(), self.before)
        self.assertEqual([kind for kind, _ in self.inventory.removed], ["container", "volume"])
        self.assertEqual(self.copy_contents(), before)
        self.assertEqual(store.latest(self.root)[0], self.directory)

    def test_missing_manifest_fields_refused_before_creation(self):
        def omissions(item):
            for key, value in item.items():
                yield (key,), {k: v for k, v in item.items() if k != key}
                if isinstance(value, dict):
                    for path, partial in omissions(value):
                        yield (key, *path), {**item, key: partial}

        for path, partial in omissions(self.manifest):
            with self.subTest(path=path):
                self.rewrite(partial)
                self.assert_restore_refused("")
        for path, partial in omissions(COMPOSE):
            with self.subTest(compose=path):
                self.rewrite(dict(self.manifest, application=partial))
                self.assert_restore_refused("")

    def test_reference_fields_are_required_and_checked(self):
        cases = [
            ("generation", None, "Invalid data or configuration"),
            ("generation", fixtures.SECRET, "Invalid generation"),
            ("generation", 42, "Invalid data or configuration"),
            ("sha256", None, "Invalid data or configuration"),
            ("sha256", "0" * 64, "Changed manifest"),
            ("sha256", 42, "Changed manifest"),
        ]
        for field, value, reason in cases:
            with self.subTest(field=field, value=value):
                reference = self.reference.copy()
                if value is None:
                    del reference[field]
                else:
                    reference[field] = value
                self.pointer.write_bytes(json.dumps(reference).encode())
                self.assert_restore_refused(reason)
        self.docker.assert_not_called()

    def test_any_single_manifest_field_change_breaks_the_verified_digest(self):
        for field in self.manifest:
            for mutation in ("removed", "wrong type"):
                with self.subTest(field=field, mutation=mutation):
                    data = self.manifest.copy()
                    if mutation == "removed":
                        del data[field]
                    else:
                        data[field] = None
                    self.path.write_bytes(json.dumps(data, sort_keys=True, indent=2).encode())
                    self.assert_restore_refused("Changed manifest")
        self.docker.assert_not_called()

    def test_restore_consistency_checks_beyond_the_manifest_digest(self):
        # Recompute the pointer to isolate checks on data used during restore.
        # The digest cannot authenticate a coordinated rewrite of both documents.
        cases = [
            (("format",), 2, "Incompatible generation"),
            (("format",), True, "Incompatible generation"),
            (("format",), 1.0, "Incompatible generation"),
            (("generation",), "f" * 32, "Incompatible generation"),
            # Only the standard restore failure prefix is specified for metadata errors.
            (("created",), 42, ""),
            (("application",), VERSION["image"], ""),
            (("excluded",), "logs", ""),
            (("created",), "2026-02-30T12:00:00+00:00", "Invalid UTC creation time"),
            (("created",), "2026-12-30T12:00:00+01:00", "Invalid UTC creation time"),
            (("created",), "2026-12-30T12:00:00", "Invalid UTC creation time"),
            (("application",), dict(VERSION, source="compose"), "Invalid Compose provenance"),
            (("application",), dict(COMPOSE, source="other"), "Invalid Compose provenance"),
            (("application", "image"), fixtures.SECRET, "Invalid application image"),
            (("application", "revision"), "g" * 40, "Invalid promotion provenance"),
            (("application", "package"), 123, "Invalid promotion provenance"),
            (("excluded",), [fixtures.SECRET], "Invalid recovery exclusions"),
            (("files", "postgres.dump"), "0" * 64, "Changed recovery file"),
            (("files", "catalog.tar"), "0" * 64, "Changed recovery file"),
            (("catalog", "profile", "size"), 0, "Changed catalog"),
            (("catalog", "profile", "sha256"), "0" * 64, "Changed catalog"),
            (("catalog", ".", "mode"), 0o777, "Changed catalog"),
            (("catalog", ".", "directory"), 1, "Changed catalog"),
            (("catalog", "profile", "mode"), float(0o644), "Changed catalog"),
            (("schema", "postgres"), "160001", "Incompatible schema"),
            (("schema", "postgres"), 170001, "Incompatible schema"),
            (("schema", "migrations", next(iter(pg.MIGRATIONS))), 0, "Incompatible schema"),
            (("schema", "migrations"), {k: float(v) for k, v in pg.MIGRATIONS.items()}, "Incompatible schema"),
            (("database", "sequence"), 1, "Restored database mismatch"),
            (("database", "tables", "actions", "rows"), 1.0, "Restored database mismatch"),
            (("database", "tables", "actions", "rows"), -1, "Restored database mismatch"),
            (("database", "tables", "actions", "sha256"), fixtures.SECRET, "Restored database mismatch"),
            (("database", "tables", "actions", "rows"), True, "Restored database mismatch"),
        ]
        # Well-formed snapshot differences can only be detected on the restored database.
        after_creation = [
            (("database", "sequence"), "2|t", "Restored database mismatch"),
            (("database", "tables", "actions", "rows"), 2, "Restored database mismatch"),
            (("database", "tables", "actions", "sha256"), "0" * 64, "Restored database mismatch"),
        ]
        self.check_substitutions(cases, before_creation=True)
        self.check_substitutions(after_creation, before_creation=False)

    def check_substitutions(self, cases, *, before_creation):
        for path, value, reason in cases:
            with self.subTest(path=path, value=value):
                self.inventory = fixtures.DockerInventory()
                self.docker.side_effect = self.inventory
                data = deepcopy(self.manifest)
                item = data
                for key in path[:-1]:
                    item = item[key]
                item[path[-1]] = value
                self.rewrite(data)
                self.assert_restore_refused(reason, before_creation=before_creation)


class DeploymentReceiptTests(fixtures.InstalledContainers, RecoveryCase):
    revision = "d" * 40
    package = digest(b"synthetic release")
    image = "sha256:" + "e" * 64

    def setUp(self):
        super().setUp()
        self.db, self.app = self.installed_containers()
        self.network_members = self.members.keys()
        self.entrypoint = recovery.LOCAL_ENTRYPOINT
        self.labels = {"org.opencontainers.image.revision": VERSION["revision"],
                       "io.iacockpit.package": VERSION["package"]}
        self.app["Config"]["Labels"].update(self.labels)
        self.config = fixtures.configuration()
        self.config["services"]["app"]["image"] = self.image
        self.docker.side_effect = self.command
        self.enterContext(patch.object(deploy, "STATE", self.state))
        self.enterContext(patch.object(deploy, "local_state", return_value=(self.db["Id"], self.app)))
        self.enterContext(patch.object(deploy, "deployment_plan",
                                       return_value=dict(environment="local", trigger="after-merge")))
        self.enterContext(patch.object(deploy, "verify", return_value=(self.package, self.temp / "package.tar")))
        self.enterContext(patch.object(deploy, "tip", return_value=self.revision))
        self.enterContext(patch.object(deploy, "prepare", return_value=self.image))
        self.enterContext(patch.object(recovery, "check_package"))
        self.enterContext(patch.object(deploy, "inspect", return_value={"Image": self.image}))
        self.check = self.enterContext(patch.object(deploy, "check_app"))
        self.rollout = self.enterContext(patch.object(deploy, "run"))
        self.enterContext(redirect_stdout(io.StringIO()))

    def command(self, *args, **kwargs):
        if args == ("network", "inspect", "--format", "{{json .Containers}}", "shared"):
            return json.dumps(dict.fromkeys(self.network_members, {}))
        if args == ("exec", "app", "getent", "ahosts", "db"):
            if isinstance(self.resolution, subprocess.CalledProcessError):
                raise self.resolution
            return self.resolution
        if args[0] == "compose" and args[-3:] == ("config", "--format", "json"):
            return json.dumps(self.config)
        if args == ("container", "ls", "-aq", "--no-trunc"):
            return ""
        if args == ("image", "inspect", VERSION["image"]):
            return json.dumps([dict(Id=VERSION["image"], Config=dict(Labels=self.labels,
                                                                     Entrypoint=self.entrypoint))])
        return self.inventory(*args, **kwargs)

    def apply(self):
        self.start = datetime.now(timezone.utc)
        deploy.deploy(self.temp, self.revision, self.package)

    def assert_receipt(self, status, *, backed_up, application=VERSION):
        path, = self.state.glob("*/receipt.json")
        record = json.loads(path.read_bytes())
        stamp = datetime.strptime(path.parent.name, "%Y%m%dT%H%M%S.%fZ").replace(tzinfo=timezone.utc)
        self.assertLessEqual(self.start, stamp)
        self.assertLessEqual(stamp, datetime.now(timezone.utc))
        expected = dict(revision=self.revision, package=self.package, previous=VERSION["image"],
                        image=self.image, url="http://127.0.0.1:8080", time=path.parent.name, status=status,
                        environment="local", trigger="after-merge", functional="pending")
        if backed_up:
            directory, data = store.latest(self.root)
            self.assert_json(data["application"], application)
            self.assertEqual(data["generation"], directory.name)
            self.assertEqual(json.loads(self.pointer.read_bytes())["generation"], directory.name)
            expected["backup"] = directory.name
        self.assert_json(record, expected)
        self.assertEqual(self.inventory.snapshot(), self.before)

    def test_replacement_records_new_verified_generation_and_previous_application(self):
        previous = self.capture()
        self.apply()
        self.docker.assert_any_call("exec", self.app["Id"], "getent", "ahosts", "db")
        self.rollout.assert_called_once()
        self.check.assert_called_once()
        self.assert_receipt("healthy", backed_up=True)
        self.assertNotEqual(store.latest(self.root)[0], previous)

    def test_replacement_records_compose_image_without_promotion_metadata(self):
        config = self.app["Config"]
        for key in self.labels:
            del config["Labels"][key]
        self.labels = {}
        self.entrypoint = recovery.COMPOSE_ENTRYPOINT
        config["Entrypoint"] = self.entrypoint
        config["Env"].append("JAVA_OPTS=" + " ".join(recovery.JAVA_OPTIONS))
        self.apply()
        self.rollout.assert_called_once()
        self.check.assert_called_once()
        self.assert_receipt("healthy", backed_up=True, application=dict(source="compose", image=VERSION["image"]))

    def test_failed_health_check_still_identifies_verified_generation(self):
        self.check.side_effect = ValueError("Wrong or unhealthy app")
        with self.assertRaisesRegex(ValueError, "Wrong or unhealthy app"):
            self.apply()
        self.rollout.assert_called_once()
        self.assert_receipt("failed", backed_up=True)

    def test_installed_database_redirect_blocks_capture_and_replacement(self):
        self.db["Config"]["Env"].append("PGHOST=other")
        self.assert_redirect_rejected("database connection")

    def test_installed_host_override_blocks_capture_and_replacement(self):
        self.app["HostConfig"]["ExtraHosts"] = ["DB:192.0.2.10"]
        self.assert_redirect_rejected("database host")

    def test_missing_app_network_blocks_capture_and_replacement(self):
        self.app["NetworkSettings"]["Networks"].clear()
        self.assert_redirect_rejected("database network")

    def test_database_absent_from_network_inventory_blocks_capture_and_replacement(self):
        self.network_members = [self.app["Id"]]
        self.assert_redirect_rejected("database network")

    def test_failed_getent_blocks_capture_and_replacement_without_disclosing_details(self):
        self.resolution = subprocess.CalledProcessError(2, ["getent", "private-marker"], stderr=b"private-marker")
        self.assert_redirect_rejected("^Unverified database network identity$")

    def test_second_app_network_blocks_capture_and_replacement(self):
        self.app["NetworkSettings"]["Networks"]["other"] = dict(NetworkID="second")
        self.assert_redirect_rejected("database network")

    def add_peer(self, alias):
        peer = deepcopy(self.db)
        peer.update(Id="other", Name="/other")
        peer["NetworkSettings"]["Networks"]["iacockpit_default"].update(IPAddress="192.0.2.3", Aliases=[alias])
        self.members["other"] = peer

    def test_unrelated_network_member_allows_replacement(self):
        self.add_peer("other")
        self.apply()
        self.rollout.assert_called_once()

    def test_disjoint_database_and_another_db_alias_block_capture_and_replacement(self):
        self.add_peer("db")
        self.db["NetworkSettings"]["Networks"]["iacockpit_default"]["NetworkID"] = "disjoint"
        self.resolution = "192.0.2.3 STREAM db"
        self.assert_redirect_rejected("database network")

    def test_disjoint_database_blocks_even_if_the_address_is_reused(self):
        self.db["NetworkSettings"]["Networks"]["iacockpit_default"]["NetworkID"] = "disjoint"
        self.assert_redirect_rejected("database network")

    def test_missing_db_alias_blocks_capture_and_replacement(self):
        self.db["NetworkSettings"]["Networks"]["iacockpit_default"]["Aliases"] = ["other"]
        self.assert_redirect_rejected("database network")

    def test_competing_alias_blocks_even_if_lookup_returns_only_the_expected_address(self):
        self.add_peer("DB")
        self.assert_redirect_rejected("database network")

    def test_wrong_address_blocks_capture_and_replacement(self):
        self.resolution = "192.0.2.3 STREAM db"
        self.assert_redirect_rejected("database network")

    def test_multiple_addresses_block_capture_and_replacement(self):
        self.resolution += "\n192.0.2.3 STREAM db"
        self.assert_redirect_rejected("database network")

    def test_missing_address_blocks_capture_and_replacement(self):
        self.resolution = ""
        self.assert_redirect_rejected("database network")

    def test_candidate_host_mapping_blocks_capture_and_replacement(self):
        self.config["services"]["app"]["extra_hosts"] = {"db": "192.0.2.10"}
        self.assert_redirect_rejected("database host")

    def test_unrelated_hosts_allow_replacement(self):
        self.app["HostConfig"]["ExtraHosts"] = ["other:192.0.2.10"]
        self.config["services"]["app"]["extra_hosts"] = {"other": "192.0.2.10"}
        self.apply()
        self.rollout.assert_called_once()

    def test_candidate_host_override_blocks_capture_and_replacement(self):
        self.config["services"]["app"]["extra_hosts"] = ["db=192.0.2.10"]
        self.assert_redirect_rejected("database host")

    def assert_redirect_rejected(self, reason):
        previous = self.capture()
        reference = self.pointer.read_bytes()
        with patch.object(recovery, "capture", wraps=recovery.capture) as capture, \
                self.assertRaisesRegex(store.RecoveryError, reason):
            self.apply()
        capture.assert_not_called()
        self.rollout.assert_not_called()
        self.check.assert_not_called()
        self.assert_receipt("failed", backed_up=False)
        self.assertEqual(self.pointer.read_bytes(), reference)
        self.assertEqual(store.latest(self.root)[0], previous)

    def test_mismatched_installed_package_blocks_replacement_and_preserves_previous_copy(self):
        previous = self.capture()
        reference = self.pointer.read_bytes()
        self.labels["io.iacockpit.package"] = "0" * 64
        with self.assertRaisesRegex(store.RecoveryError, "Invalid installed promotion labels"):
            self.apply()
        self.rollout.assert_not_called()
        self.check.assert_not_called()
        self.assert_receipt("failed", backed_up=False)
        self.assertEqual(self.pointer.read_bytes(), reference)
        self.assertEqual(store.latest(self.root)[0], previous)


class DockerIncidentTests(unittest.TestCase):
    operation = "d" * 32
    name = "iac064-" + operation

    def setUp(self):
        self.inventory = fixtures.DockerInventory()
        self.docker = self.enterContext(patch.object(pg, "docker", side_effect=self.inventory))
        self.enterContext(patch.object(pg, "image_id", return_value="image"))
        self.enterContext(patch.object(pg, "schema"))
        # Retain an explicit restore alongside foreign resources in the simulated inventory.
        with pg.fresh(keep=True, operation="e" * 32):
            pass
        self.before = self.inventory.snapshot()
        self.target = pg.Target(self.name, "image")
        self.timeout = subprocess.TimeoutExpired(fixtures.SECRET, 1)

    def interrupted_create(self):
        with self.assertRaises(subprocess.TimeoutExpired) as caught, self.target.managed(keep=True):
            self.target.create("--mount", f"source={self.name},target={pg.DATA}", "image")
        self.assertIs(caught.exception, self.timeout)
        report = recovery.diagnostic(caught.exception)
        self.assertIn("Local command failed", report)
        self.assertNotIn(fixtures.SECRET, report)
        return report

    def assert_pending(self, report):
        self.assertIn(f"Cleanup unconfirmed for {self.name}, attempt {self.target.attempt}", report)
        self.assertIn("Restore Docker access", report)

    def assert_targeted_cleanup(self, *resources):
        self.assertEqual(self.inventory.snapshot(), self.before)
        self.assertEqual(self.inventory.removed, [(kind, self.name) for kind in resources])

    def test_lost_response_reconciles_accepted_pair_despite_similar_retained_target(self):
        def lose_response(stage):
            if stage == "container":
                raise self.timeout

        self.inventory.interrupt = lose_response
        report = self.interrupted_create()
        self.assertNotIn("Cleanup unconfirmed", report)
        self.assert_targeted_cleanup("container", "volume")

    def test_unavailable_inventory_defers_cleanup_until_ownership_can_be_checked(self):
        def disconnect(stage):
            if stage == "container":
                self.inventory.unavailable = True
                raise self.timeout

        self.inventory.interrupt = disconnect
        self.assert_pending(self.interrupted_create())
        self.assertEqual(self.inventory.removed, [])
        self.inventory.unavailable = False
        volume = self.inventory.volumes[self.name]
        self.assertEqual(volume["Labels"], self.target.labels)
        self.assertEqual(self.inventory.containers[self.name]["Config"]["Labels"], self.target.labels)
        volume["Labels"][pg.OWNER + ".attempt"] = "0" * 32
        changed = self.inventory.snapshot()
        with self.assertRaisesRegex(store.RecoveryError, "Unexpected recovery volume"):
            self.target.cleanup()
        self.assertEqual(self.inventory.snapshot(), changed)
        self.assertEqual(self.inventory.removed, [])
        volume["Labels"] = self.target.labels.copy()
        self.target.cleanup()
        self.assert_targeted_cleanup("container", "volume")

    def test_container_created_after_name_lookup_blocks_volume_removal(self):
        delayed = []

        def late_container(*args, **kwargs):
            if args[0] == "create":
                delayed.append(args)
                raise self.timeout
            result = self.inventory(*args, **kwargs)
            if delayed and args[-1] == "name=^/" + self.name + "$":
                self.inventory(*delayed.pop())
            return result

        self.docker.side_effect = late_container
        self.assert_pending(self.interrupted_create())
        self.assertIn(self.name, self.inventory.containers)
        self.assertIn(self.name, self.inventory.volumes)
        self.assertEqual(self.inventory.removed, [])
        self.target.cleanup()
        self.assert_targeted_cleanup("container", "volume")

    def test_volume_created_after_final_inventory_requires_separate_reconciliation(self):
        delayed = []

        def late_volume(*args, **kwargs):
            if args[:2] == ("volume", "create"):
                delayed.append(args)
                raise self.timeout
            return self.inventory(*args, **kwargs)

        self.docker.side_effect = late_volume
        self.interrupted_create()
        self.assert_targeted_cleanup()
        # Docker completes the request only after the client has returned.
        self.inventory(*delayed.pop())
        self.assertEqual(self.inventory.volumes[self.name]["Labels"], self.target.labels)
        with self.assertRaisesRegex(store.RecoveryError, "Recovery resource exists"):
            with pg.fresh(operation=self.operation):
                self.fail("A retry used a late volume")
        self.assertEqual(self.inventory.removed, [])
        self.target.cleanup()
        self.assert_targeted_cleanup("volume")
