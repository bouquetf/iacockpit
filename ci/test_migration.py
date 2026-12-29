"""Synthetic migration rehearsals. No Docker daemon, Jenkins credentials or published refs."""

import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import tarfile
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

from . import deployment, evidence, migration, promotion
from .client import parameters
from .measure import fixture, git
from .migration_backup import archived_pipeline, bundle, history, ledger, tree_hash
from .migration_inventory import (Controller, JENKINS, LEGACY, NETWORKS, PERMANENT, SERVICES, TARGETS,
                                  VOLUMES, digest, observers, pipeline)
from .migration_receipt import acceptance, check_restart
from .registry import Registry
from .source import Config, MASTER
from .test_broker import CLIENT, PromotionFixture, SOURCE
from .test_python_checks import proof
from .test_qualification import squash, stage_results


def job_xml(name, mode="build", disabled=False, *, template=None):
    if name in LEGACY:
        text = (JENKINS.parent / "fixtures/metadata.Jenkinsfile").read_text()
        text = text.replace("@REF@", "refs/heads/" + name)
    elif name in TARGETS.values():
        role, = [role for role, value in TARGETS.items() if value == name]
        text = (template or (JENKINS / "Jenkinsfile").read_text()).replace("@ROLE@", role).replace("@JOB@", name)
    else:
        text = "echo 'private-marker'"
    text = (text.replace("@REPO@", "iacockpit").replace("@MODE@", mode)
            .replace("@TIMEOUT@", "1800").replace("@HOLD@", "0"))
    job = ET.Element("flow-definition")
    ET.SubElement(job, "properties")
    definition = ET.SubElement(job, "definition", {"class": "org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition"})
    ET.SubElement(definition, "script").text = text
    ET.SubElement(definition, "sandbox").text = "true"
    ET.SubElement(job, "disabled").text = str(disabled).lower()
    return ET.tostring(job)


def resources(home, project, legacy=False):
    items = {}
    volumes = VOLUMES - {"mail1", "mail2"} if legacy else VOLUMES
    for kind, roles in (("volume", volumes), ("network", NETWORKS), ("container", SERVICES)):
        for role in roles:
            identity = project + "_" + role
            item = dict(kind=kind, id=identity, role=role, project=project, name=identity)
            items[identity] = item
            if kind == "network":
                item["attached"] = sorted(project + "_" + name for name in SERVICES
                                          if name == "controller" or role == "lane" + name[-1])
            if kind == "container":
                controller = role == "controller"
                bindings = [] if legacy or not controller else [digest(str(home) + ".authorizations")]
                names = NETWORKS if controller else {"lane" + role[-1]}
                ports = {"8080/tcp": [dict(HostIp="127.0.0.1", HostPort="18080")]} if controller else {}
                mounts = {"state", "key1", "key2"} if controller else {s for s in volumes if s.endswith(role[-1])}
                item.update(status="running", image="image", ports=ports, bindings=bindings, compose="source",
                            directory="trusted", networks=sorted(project + "_" + n for n in names),
                            destinations={project + "_state": "/var/jenkins_home"}, mountCount=len(mounts) + len(bindings),
                            volumes=sorted(project + "_" + n for n in mounts))
    return items


def inventory(names, mode="build"):
    jobs = {name: dict(pipeline(name, job_xml(name, mode)), builds=[]) for name in names}
    return dict(jobs=jobs, queue=[], version="2.580.3",
                nodes=[["Built-In Node", 0, False], ["agent1", 1, False], ["agent2", 1, False]])


def run_log(build):
    return f"Started by test\nFinished: {build['result']}\n".encode()


def write_export(root, report, changes=None, marker="METADATA ONLY test", descriptions=None):
    def description(name, build):
        return (descriptions or {}).get((name, build["number"]), marker if build["metadata"] else "test")

    for name, job in report["controller"]["jobs"].items():
        for build in job["builds"]:
            build["logSha256"] = hashlib.sha256(run_log(build)).hexdigest()
            build["descriptionDigest"] = digest(description(name, build))
    (root / "inventory.json").write_text(json.dumps(report))
    with tarfile.open(root / "state.tar", "w") as archive:
        files = {"config.xml": b"<hudson/>", "queue.xml": b"<queue><items/></queue>"}
        for name in report["controller"]["jobs"]:
            files[f"jobs/{name}/config.xml"] = job_xml(name)
            for build in report["controller"]["jobs"][name]["builds"]:
                base = f"jobs/{name}/builds/{build['number']}/"
                text = description(name, build)
                files[base + "build.xml"] = (f"<flow-build><result>{build['result']}</result>"
                                             f"<description>{text}</description></flow-build>").encode()
                files[base + "log"] = run_log(build)
        files.update(changes or {})
        for name, content in files.items():
            if content is None:
                continue
            entry = tarfile.TarInfo(name)
            entry.size = len(content)
            archive.addfile(entry, io.BytesIO(content))
    return report


class MigrationTests(unittest.TestCase):
    def test_previous_active_pipeline_is_recognized_but_requires_upgrade(self):
        previous = (JENKINS.parent / "fixtures/070.Jenkinsfile").read_text(encoding="utf-8")
        for job in TARGETS.values():
            for mode in ("build", "metadata"):
                with self.subTest(job=job, mode=mode):
                    xml = job_xml(job, mode, template=previous)
                    old = pipeline(job, xml)
                    self.assertEqual(old["mode"], mode)
                    self.assertNotEqual(old["script"], old["expected"])
                    edited = job_xml(job, mode, template=previous + "// changed")
                    self.assertEqual(pipeline(job, edited)["mode"], "unknown")
                    self.assertEqual(pipeline(job, xml.replace(b"true", b"false"))["mode"], "unknown")

    def test_only_original_probes_allow_empty_actions_inserted_by_jenkins(self):
        for name in ("main", "master", "review", TARGETS["master"], "foreign"):
            disk = job_xml(name).replace(b"<properties", b"<keepDependencies>false</keepDependencies><properties")
            loaded = disk.replace(b"<keepDependencies>", b"<actions/><keepDependencies>")
            expected = pipeline(name, loaded)["config"]
            with self.subTest(name=name):
                matched = archived_pipeline(name, disk, expected)["config"] == expected
                self.assertEqual(matched, name in LEGACY)
                for extra in (b"<actions><entry/></actions>", b"<actions id='1'/>", b"<!-- changed -->"):
                    changed = loaded.replace(b"<actions/>", extra)
                    self.assertNotEqual(archived_pipeline(name, changed, expected)["config"], expected)

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.source = self.root / "source"
        self.source.mkdir()
        (self.source / "authorizations").mkdir()
        self.home = self.source / "home"
        self.home.mkdir()
        self.repo, path = fixture(self.home)
        self.config = Config.read(path)
        self.registry = Registry(self.config)
        self.registry.client.submit = Mock(return_value=("queued", None))
        self.qualification = "ci025-abcd"
        self.items = {**resources(self.home, PERMANENT, True), **resources(self.home, "closure026"),
                      **resources(self.home, self.qualification), "app": dict(project="foreign")}
        self.enterContext(patch("ci.migration.docker_resources", return_value=self.items))
        self.observers = self.enterContext(patch("ci.migration.observers", return_value=0))
        self.live = self.enterContext(patch.object(Controller, "inventory", return_value=inventory(LEGACY)))

    def inspect(self, project=PERMANENT):
        approved = migration.resources()[project]["fingerprint"]
        return migration.inspect(self.config, project, approved)[0]

    def admit(self):
        git(self.repo, "commit", "--allow-empty", "-m", "Published")
        sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "update-ref", self.config.refs[0], sha)
        return self.registry.admit(self.config.refs[0], sha)[0]

    def test_inventory_does_not_reconcile_a_pending_attempt(self):
        attempt = self.admit()
        before = tree_hash(self.home)
        with patch.object(Registry, "reconcile", side_effect=AssertionError):
            report = self.inspect()
            self.assertTrue(report["metadataOnly"])
            self.assertEqual(len(report["stack"]["volume"]), 7)
            self.assertEqual(report["registry"]["pending"], [attempt])
            self.assertEqual(set(report["controller"]["jobs"]), set(LEGACY))
            self.assertEqual(set(report["projects"]), {PERMANENT, "closure026", self.qualification, "foreign"})
            self.assertEqual(tree_hash(self.home), before)
            with self.assertRaises(ValueError):
                migration.inspect(self.config, "closure026", report["fingerprint"])
            self.assertEqual(self.live.call_count, 1)

    def test_rejects_spoofed_provenance_port_and_mount(self):
        item = self.items["closure026_controller"]
        for change in (dict(directory="other"), dict(ports={}), dict(volumes=["other_state"])):
            with patch.dict(item, change), self.assertRaises(ValueError):
                self.inspect("closure026")
        with self.assertRaises(ValueError):
            self.inspect("foreign")
        self.assertEqual(migration.run([])["foreign"]["decision"], "keep")

    def test_observer_matching_rejects_an_ambiguous_path(self):
        invocation = f'python -B -m ci --config "{self.home / "monitor.json"}" watch\n'.encode()
        with patch("subprocess.check_output", return_value=invocation * 2):
            self.assertEqual(observers(self.home), 2)
        with patch("subprocess.check_output", return_value=b"python -m ci --config monitor.json watch"):
            with self.assertRaises(ValueError):
                observers(self.home)

    def export(self, project, changes=None, marker="METADATA ONLY test"):
        report = self.inspect(project)
        return write_export(self.source, report, changes, marker)

    def test_controller_history_requires_exact_completed_runs_and_logs(self):
        self.live.return_value = inventory(["foreign"])
        self.live.return_value["jobs"]["foreign"]["builds"] = [
            dict(number=1, building=False, result="SUCCESS", metadata=False)]
        base = "jobs/foreign/builds/"
        self.export(PERMANENT)
        bundle(self.source)
        for path, content in (("1/build.xml", b""), ("1/build.xml", b"<build/>"),
                              ("1/build.xml", b"<flow-build><result>FAILURE</result></flow-build>"),
                              ("2/build.xml", b"<flow-build><result>SUCCESS</result></flow-build>"),
                              ("1/log", None), ("1/log", b""), ("1/log", b"Finished: FAILURE"),
                              ("1/log", b"Finished: SUCCESS\n"), ("1/log", b"Altered by test\nFinished: SUCCESS\n"),
                              ("2/log", b"Finished: SUCCESS")):
            with self.subTest(path=path, content=content):
                self.export(PERMANENT, {base + path: content})
                with self.assertRaises(ValueError):
                    bundle(self.source)

    def test_log_already_reduced_to_result_at_inventory_is_incomplete(self):
        self.live.return_value = inventory(["foreign"])
        self.live.return_value["jobs"]["foreign"]["builds"] = [
            dict(number=1, building=False, result="SUCCESS", metadata=False)]
        with patch("ci.test_migration.run_log", return_value=b"Finished: SUCCESS\n"):
            self.export(PERMANENT)
        with self.assertRaisesRegex(ValueError, "Incomplete build log"):
            bundle(self.source)

    def test_legacy_job_mode_cannot_replace_a_run_proof(self):
        attempt = self.admit()
        with self.registry.transaction() as db:
            db.execute("UPDATE attempts SET job='main', pipeline='026' WHERE id=?", (attempt,))
        self.registry.record(self.registry.history()[0], "finished", "http://127.0.0.1:18080/job/main/1/", "SUCCESS")
        self.live.return_value["jobs"]["main"]["builds"] = [
            dict(number=1, building=False, result="SUCCESS", metadata=False)]
        report = self.export("closure026")
        with self.assertRaisesRegex(ValueError, "Missing build proof"):
            bundle(self.source)
        with self.assertRaisesRegex(ValueError, "Missing build proof"):
            migration.simulate(self.source, tree_hash(self.source), report, ledger(self.home))

    def legacy_runs(self, retry=False):
        attempt = self.admit()
        if retry:
            self.registry.retry(attempt)
        with self.registry.transaction() as db:
            db.execute("UPDATE attempts SET job='master', ref=?, pipeline='026'", (MASTER,))
        job = self.live.return_value["jobs"]["master"]
        self.assertEqual(job["mode"], "legacy-metadata")
        self.assertEqual(LEGACY["master"][job["script"]]["revision"], "bec5aea")
        for number, row in enumerate(self.registry.history(), 1):
            self.registry.record(row, "finished", f"http://127.0.0.1:18080/job/master/{number}/", "SUCCESS")
            job["builds"].append(dict(number=number, building=False, result="SUCCESS", metadata=False))

    def export_legacy(self, project=PERMANENT, change=None):
        files = {}
        descriptions = {}
        for number, row in enumerate(self.registry.history(), 1):
            run = ET.Element("flow-build")
            ET.SubElement(run, "result").text = row["result"]
            ET.SubElement(run, "description").text = (
                f"{row['repo']} {row['ref']} {row['sha']} {row['id']} {row['parent'] or ''}")
            execution = ET.SubElement(run, "execution", {
                "class": "org.jenkinsci.plugins.workflow.cps.CpsFlowExecution"})
            ET.SubElement(execution, "sandbox").text = "true"
            ET.SubElement(execution, "script").text = ET.fromstring(job_xml("master")).findtext("definition/script")
            ET.SubElement(execution, "result").text = row["result"]
            ET.SubElement(execution, "done").text = "true"
            ET.SubElement(execution, "loadedScripts", {"class": "linked-hash-map"})
            if change:
                change(run)
            descriptions["master", number] = run.findtext("description")
            files[f"jobs/master/builds/{number}/build.xml"] = ET.tostring(run)
        return write_export(self.source, self.inspect(project), files, descriptions=descriptions)

    def test_permanent_legacy_metadata_restores_without_a_pass(self):
        self.legacy_runs(retry=True)
        report = self.export_legacy()
        backup, restored = self.root / "backup", self.root / "restored"
        fingerprint = migration.copy_bundle(self.source, backup)
        self.assertEqual(migration.copy_bundle(backup, restored, fingerprint), fingerprint)
        self.assertEqual(bundle(restored), (fingerprint, report))
        self.assertEqual(len(report["registry"]["attempts"]), 2)
        for entry in report["registry"]["attempts"]:
            self.assertIsNone(entry["proof"])
            self.assertIsNone(entry["verdict"])

        def omit_parent(run):
            description = run.find("description")
            description.text = description.text.rsplit(" ", 1)[0] + " "

        self.export_legacy(change=omit_parent)
        with self.assertRaisesRegex(ValueError, "Missing build proof"):
            migration.copy_bundle(self.source, self.root / "invalid")
        self.assertFalse((self.root / "invalid").exists())

    def test_legacy_metadata_requires_exact_execution_and_description(self):
        self.legacy_runs()
        changes = {
            "wrong root": lambda run: setattr(run, "tag", "build"),
            "missing execution": lambda run: run.remove(run.find("execution")),
            "duplicate execution": lambda run: run.append(copy.deepcopy(run.find("execution"))),
            "wrong class": lambda run: run.find("execution").set("class", "other"),
            "missing script": lambda run: run.find("execution").remove(run.find("execution/script")),
            "duplicate script": lambda run: run.find("execution").append(copy.deepcopy(run.find("execution/script"))),
            "nested script content": lambda run: ET.SubElement(run.find("execution/script"), "other"),
            "changed script": lambda run: setattr(run.find("execution/script"), "text", "echo 'other'"),
            "unsafe": lambda run: setattr(run.find("execution/sandbox"), "text", "false"),
            "incomplete": lambda run: setattr(run.find("execution/done"), "text", "false"),
            "failed": lambda run: setattr(run.find("execution/result"), "text", "FAILURE"),
            "loaded script": lambda run: ET.SubElement(run.find("execution/loadedScripts"), "entry"),
            "indirect scripts": lambda run: run.find("execution/loadedScripts").set("reference", "../other"),
            "indirect script": lambda run: run.find("execution/script").set("reference", "../other"),
            "missing loadedScripts": lambda run: run.find("execution").remove(run.find("execution/loadedScripts")),
            "duplicate loadedScripts": lambda run: ET.SubElement(run.find("execution"), "loadedScripts"),
            "loadedScripts text": lambda run: setattr(run.find("execution/loadedScripts"), "text", "other"),
            "duplicate description": lambda run: run.append(copy.deepcopy(run.find("description"))),
            "nested description": lambda run: ET.SubElement(run.find("description"), "extra"),
            "wrong description": lambda run: setattr(run.find("description"), "text", "other"),
            "trimmed": lambda run: setattr(run.find("description"), "text", run.findtext("description").rstrip()),
        }
        for label, change in changes.items():
            with self.subTest(label=label):
                self.export_legacy(change=change)
                with self.assertRaises(ValueError):
                    bundle(self.source)

    def test_legacy_metadata_is_scoped_to_permanent_master_026(self):
        self.legacy_runs()
        self.export_legacy("closure026")
        with self.assertRaises(ValueError):
            bundle(self.source)
        for repo, ref, pipeline_id in (("other", MASTER, "026"), ("iacockpit", "refs/heads/main", "026"),
                                       ("iacockpit", MASTER, "027")):
            with self.subTest(repo=repo, ref=ref, pipeline=pipeline_id):
                with self.registry.transaction() as db:
                    db.execute("UPDATE attempts SET repo=?, ref=?, pipeline=?", (repo, ref, pipeline_id))
                self.export_legacy()
                with self.assertRaises(ValueError):
                    bundle(self.source)

    def export_run(self, result, *, interrupted=False, metadata=False):
        self.admit()
        row, = self.registry.history()
        self.assertEqual(row["pipeline"], "027")
        self.registry.record(row, "finished", f"http://127.0.0.1:18080/job/{row['job']}/1/", result)
        row, = self.registry.history()
        if interrupted:
            folder = self.home / "builds" / row["id"]
            folder.mkdir(parents=True)
            evidence.write_json(folder / "manifest.json", evidence.interrupted_source(row))
        self.live.return_value = inventory(TARGETS.values())
        self.live.return_value["jobs"][row["job"]]["builds"] = [
            dict(number=1, building=False, result=result, metadata=metadata)]
        marker = f"METADATA ONLY {row['repo']} {row['ref']} {row['sha']} {row['id']} "
        return self.export(self.qualification, marker=marker)

    def assert_rejected_run(self, report, reason):
        before = tree_hash(self.source)
        with self.subTest(operation="backup"), self.assertRaisesRegex(ValueError, reason):
            migration.copy_bundle(self.source, self.root / "backup")
        with self.subTest(operation="simulate"), self.assertRaisesRegex(ValueError, reason):
            migration.simulate(self.source, before, report, ledger(self.home))
        self.assertFalse((self.root / "backup").exists())
        self.assertEqual(tree_hash(self.source), before)

    def test_finished_027_without_evidence_before_inventory_blocks_backup(self):
        self.assert_rejected_run(self.export_run("SUCCESS"), "Missing build proof")

    def test_interrupted_source_cannot_prove_success(self):
        self.assert_rejected_run(self.export_run("SUCCESS", interrupted=True), "Missing final PASS")

    def test_interrupted_failure_is_preserved(self):
        report = self.export_run("FAILURE", interrupted=True)
        self.assertEqual(report["registry"]["attempts"][0]["verdict"], "BLOCKED")
        fingerprint = migration.copy_bundle(self.source, self.root / "backup")
        self.assertEqual(migration.simulate(self.source, fingerprint, report, ledger(self.home))["decision"],
                         "simulation-only")

    def test_identified_metadata_probe_needs_no_pass(self):
        report = self.export_run("SUCCESS", metadata=True)
        self.assertIsNone(report["registry"]["attempts"][0]["proof"])
        self.assertIsNone(report["registry"]["attempts"][0]["verdict"])
        fingerprint = migration.copy_bundle(self.source, self.root / "backup")
        self.assertEqual(migration.simulate(self.source, fingerprint, report, ledger(self.home))["decision"],
                         "simulation-only")

    def test_missing_waiting_review_blocks_inventory_without_reconciliation(self):
        attempt = self.admit()
        row, = self.registry.history()
        self.registry.record(row, "finished", f"http://127.0.0.1:18080/job/{row['job']}/1/", "SUCCESS")
        self.live.return_value = inventory(TARGETS.values())
        self.live.return_value["jobs"][row["job"]]["builds"] = [
            dict(number=1, building=False, result="SUCCESS", metadata=True)]
        wrong = self.export("closure026")
        with self.assertRaisesRegex(ValueError, "Missing build proof"):
            migration.simulate(self.source, tree_hash(self.source), wrong, ledger(self.home))
        marker = f"METADATA ONLY {row['repo']} {row['ref']} {row['sha']} {attempt} "
        report = self.export("closure026", marker=marker)
        self.assertEqual(migration.simulate(self.source, tree_hash(self.source), report, ledger(self.home))["decision"],
                         "simulation-only")
        with self.registry.transaction() as db:
            deployment.bind_review(db, attempt, "a" * 64)
        before = tree_hash(self.home)
        with patch.object(Registry, "reconcile", side_effect=AssertionError), self.assertRaisesRegex(
                ValueError, "Invalid TEST review file"):
            self.inspect("closure026")
        with self.assertRaisesRegex(ValueError, "Invalid TEST review file"):
            bundle(self.source)
        self.assertEqual(tree_hash(self.home), before)

    def test_full_job_configuration_is_verified_without_exposing_xml(self):
        self.live.return_value = inventory(["main", "foreign"])
        for name in ("main", "foreign"):
            path = f"jobs/{name}/config.xml"
            original = job_xml(name)
            self.export(PERMANENT, {path: b"<?xml version='1.0' encoding='UTF-8'?>" + original + b"\n"})
            bundle(self.source)
            for change in (original.replace(b"<script>", b"<script>changed"),
                           job_xml(name, disabled=True),
                           original.replace(b"<properties", b'<properties marker="private-marker"')):
                self.export(PERMANENT, {path: change})
                with self.assertRaisesRegex(ValueError, "Changed pipeline") as error:
                    bundle(self.source)
                self.assertNotIn("private-marker", str(error.exception))
                self.assertNotIn(name, str(error.exception))

    def test_compare_reports_test_only_changes(self):
        self.live.return_value = inventory(TARGETS.values())
        report = self.inspect()
        changed = copy.deepcopy(report)
        changed["registry"]["tests"] = digest(["updated"])
        self.assertIn("tests", migration.compare(report, changed)["registry"])

    def test_foreign_job_history_is_preserved_and_protects_the_stack(self):
        self.live.return_value = inventory(["foreign"])
        self.live.return_value["jobs"]["foreign"]["builds"] = [
            dict(number=3, building=False, result="SUCCESS", metadata=False)]
        report = self.export("closure026")
        before = tree_hash(self.source)
        backup = self.root / "backup"
        self.assertEqual(migration.copy_bundle(self.source, backup), before)
        self.assertEqual(bundle(backup), (before, report))
        with self.assertRaisesRegex(ValueError, "Unattributed job"):
            migration.simulate(backup, before, report, ledger(self.home))
        self.assertEqual(tree_hash(self.source), before)

    def test_interrupted_backup_and_configuration_cutover_restore_twice(self):
        attempt = self.admit()
        row, = self.registry.history()
        self.registry.record(row, "finished", f"http://127.0.0.1:18080/job/{row['job']}/1/", "FAILURE")
        (self.home / "builds").mkdir()
        record = evidence.Evidence(self.home / "builds" / attempt, self.registry.history()[0],
                                   "agent1", 1, "sha256:" + "1" * 64)
        record.data.update(SOURCE, testedSha=row["sha"], clientSha256=CLIENT)
        record.record("quick", "FAIL", 2, "command failed", dict(exitCode=1))
        self.live.return_value = inventory(TARGETS.values())
        self.live.return_value["jobs"][row["job"]]["builds"] = [
            dict(number=1, building=False, result="FAILURE", metadata=False)]
        self.export(PERMANENT)
        backup = self.root / "backup"
        original = migration.run(["backup", str(self.source), str(backup)])["sha256"]
        self.assertEqual(original, tree_hash(self.source))
        previous = ledger(self.home)
        reports = {width: evidence.summary(record.path, previous["attempts"][0], width) for width in (80, 120)}
        for index in range(2):
            self.source.rename(self.root / f"interrupted-{index}")
            migration.run(["restore", str(backup), str(self.source), original])
            self.assertEqual(bundle(self.source), bundle(backup))
            restored = Registry(Config.read(self.home / "monitor.json"))
            with patch.object(restored.client, "submit", side_effect=AssertionError):
                self.assertIsNone(restored.admit(row["ref"], row["sha"]))
            self.assertEqual(ledger(self.home), previous)
            for width, expected in reports.items():
                self.assertEqual(evidence.summary(record.path, restored.history()[0], width), expected)
            (self.home / "monitor.json").write_text("interrupted configuration")
            self.assertNotEqual(tree_hash(self.source), original)
            with self.assertRaises(FileExistsError):
                migration.run(["restore", str(backup), str(self.source), original])
        (backup / "home/builds" / attempt / "quick.json").write_text("{}")
        with self.assertRaises(ValueError):
            bundle(backup)

    def test_capture_is_limited_to_the_previous_stopped_controller(self):
        self.items[PERMANENT + "_controller"]["id"] = "a" * 64
        self.items[PERMANENT + "_controller"]["bindings"] = []
        for item in self.items.values():
            if item.get("kind") == "network" and item["project"] == PERMANENT:
                item["attached"] = sorted("a" * 64 if name.endswith("_controller") else name
                                          for name in item["attached"])
        self.export(PERMANENT)
        stopped = copy.deepcopy(self.items)
        target = self.root / "captured"
        args = ["capture", str(self.home), str(self.source / "inventory.json"), str(target)]

        def copy_archive(command, **options):
            self.assertEqual(command[-2], "a" * 64 + ":/var/jenkins_home/.")
            options["stdout"].write((self.source / "state.tar").read_bytes())

        with patch("ci.migration_backup.docker_resources", return_value=stopped), \
                patch("ci.migration_backup.observers", return_value=0), \
                patch("ci.migration_backup.deployment_runtime.local_host", return_value="unix:///synthetic"), \
                patch("ci.migration_backup.subprocess.run", side_effect=copy_archive):
            with self.assertRaisesRegex(ValueError, "running|occupied"):
                migration.run(args)
            for item in stopped.values():
                if item.get("kind") == "container":
                    item["status"] = "exited"
                if item.get("kind") == "network":
                    item["attached"] = []
            self.assertEqual(migration.run(args)["sha256"], tree_hash(target))

    def test_simulation_blocks_when_activity_resumes_or_evidence_disappears(self):
        first = self.export("closure026")
        fingerprint = tree_hash(self.source)
        data = ledger(self.home)
        result = migration.simulate(self.source, fingerprint, first, data)
        self.assertEqual(result["decision"], "simulation-only")
        self.assertEqual(tree_hash(self.source), fingerprint)
        self.observers.side_effect = [0, 1]
        with self.assertRaisesRegex(ValueError, "Activity resumed"):
            migration.run(["simulate", str(self.home), "closure026", first["fingerprint"],
                           str(self.source), fingerprint])
        self.observers.side_effect = None
        self.observers.return_value = 1
        with self.assertRaises(ValueError):
            migration.simulate(self.source, fingerprint, self.inspect(self.qualification), data)
        with self.assertRaises(ValueError):
            migration.simulate(self.source, fingerprint, self.inspect("closure026"), data)
        self.observers.return_value = 0
        self.live.return_value["queue"] = [42]
        with self.assertRaises(ValueError):
            migration.simulate(self.source, fingerprint, self.inspect("closure026"), data)
        (self.source / "state.tar").unlink()
        with self.assertRaises(OSError):
            migration.simulate(self.source, fingerprint, first, data)

    def test_recreation_checks_admissions_and_foreign_history(self):
        self.live.return_value = inventory([*LEGACY, "foreign"])
        old = copy.deepcopy(self.inspect())
        self.items.update(resources(self.home, PERMANENT))
        self.observers.return_value = 1
        self.live.return_value["jobs"].update(inventory(TARGETS.values())["jobs"])
        for name in LEGACY:
            self.live.return_value["jobs"][name]["disabled"] = True
        before = self.inspect()
        self.assertEqual(migration.compare(old, before)["volume"], ["mail1", "mail2"])
        args = ["rest", str(self.home), PERMANENT, before["fingerprint"]]
        with self.assertRaisesRegex(ValueError, "residue"):
            migration.run(args)
        remaining = {k: v for k, v in self.items.items() if v["project"] in ("foreign", PERMANENT)}
        with patch.dict(self.items, remaining, clear=True):
            self.assertEqual(migration.run(args)["stack"], before["stack"])
        after = copy.deepcopy(before)
        after["stack"]["container"]["controller"]["id"] = "recreated"
        check_restart(before, after)
        for key, value in (("observers", 2), ("registry", dict(after["registry"], attempts=[dict(id="extra")]))):
            with patch.dict(after, {key: value}), self.assertRaises(ValueError):
                check_restart(before, after)
        after["controller"]["jobs"]["foreign"]["disabled"] = True
        with self.assertRaises(ValueError):
            migration.compare(old, after)
        before["controller"]["nodes"][0][1] = 1
        with self.assertRaises(ValueError):
            check_restart(before, after)


class ControllerTests(unittest.TestCase):
    def test_controller_output_redacts_an_unknown_job(self):
        controller = Controller(Path("unused"), 18080)
        build = dict(number=7, building=False, result="SUCCESS")
        controller.query = Mock(side_effect=[dict(jobs=[dict(name="private-marker")]), dict(allBuilds=[build]),
                                             dict(computer=[]), dict(items=[])])
        controller.get = Mock(return_value=job_xml("foreign"))
        logs = "b" * 64 + "  /var/jenkins_home/jobs/private-marker/builds/7/log\0"
        with patch("ci.migration_inventory.deployment_runtime.docker", return_value=logs):
            result = controller.inventory("a" * 64)
        self.assertEqual(next(iter(result["jobs"].values()))["builds"][0]["logSha256"], "b" * 64)
        self.assertNotIn("private-marker", json.dumps(result))
        self.assertEqual(next(iter(result["jobs"].values()))["mode"], "unknown")
        self.assertEqual(pipeline("main", job_xml("foreign"))["mode"], "unknown")


class AcceptanceTests(PromotionFixture, unittest.TestCase):
    def export_success(self, root, snapshot):
        source = root / "export"
        shutil.copytree(self.home, source / "home")
        (source / "authorizations").mkdir()
        controller = inventory(TARGETS.values())
        controller["jobs"][self.row["job"]]["builds"] = [
            dict(number=42, building=False, metadata=False, result="SUCCESS")]
        report = write_export(source, dict(controller=controller, registry=snapshot, observers=0,
                                          project="closure026", stack={}, fingerprint="fixture",
                                          url=self.registry.client.url))
        return source, report

    def test_source_pass_cannot_replace_blocked_combination(self):
        self.create()
        source = evidence.verify_source(self.folder, self.row)
        blocked = evidence.initial_manifest(self.row, source["agent"], source["build"], source["tools"]["image"],
                                            evidence.manifest_hash(self.folder))
        evidence.write_json(self.selected / "manifest.json", blocked)
        data = ledger(self.home)
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        export, report = self.export_success(root, history(self.home, data))
        with self.subTest(operation="backup"), self.assertRaisesRegex(ValueError, "Missing final PASS"):
            migration.copy_bundle(export, root / "backup")
        with self.subTest(operation="simulate"), self.assertRaisesRegex(ValueError, "Missing final PASS"):
            migration.simulate(export, tree_hash(export), report, data)

    def test_retired_test_reviews_survive_offline_restore_and_block_when_substituted(self):
        self.create()
        attempt = self.row["id"]
        with self.registry.transaction() as db:
            deployment.bind_review(db, attempt, self.approved)
        waiting = history(self.home, ledger(self.home))
        self.assertEqual(waiting["pending"], [attempt])
        verdict, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(verdict, "PASS")
        deployment.enqueue_pass(self.registry, self.row, details)
        with self.registry.transaction() as db:
            db.execute("UPDATE deployments SET status='RETIRED'")
        data = ledger(self.home)
        snapshot = history(self.home, data)
        self.assertFalse(snapshot["pending"])
        self.assertEqual(snapshot["attempts"][0]["verdict"], "PASS")
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source, report = self.export_success(root, snapshot)
        backup, restored = root / "backup", root / "restored"
        fingerprint = migration.copy_bundle(source, backup)
        self.assertEqual(migration.copy_bundle(backup, restored, fingerprint), fingerprint)
        self.assertEqual(bundle(restored), (fingerprint, report))
        for width in (80, 120):
            expected = evidence.summary(self.folder, self.row, width)
            self.assertEqual(evidence.summary(restored / "home/builds" / attempt, self.row, width), expected)
        self.assertEqual(migration.simulate(restored, fingerprint, report, data)["decision"], "simulation-only")
        for field in ("attempt", "requested_sha", "review_sha256", "manifest_sha256", "package_sha256"):
            with patch.dict(data["tests"][0], {field: "wrong"}), self.assertRaises(ValueError):
                history(self.home, data)
        with patch.dict(data, reviews=[]), self.assertRaisesRegex(ValueError, "Missing TEST review"):
            history(self.home, data)
        with patch.dict(data, tests=[]), patch.dict(data["reviews"][0], status="FAIL"):
            self.assertFalse(history(self.home, data)["pending"])
        file = restored / "home/reviews" / self.file.name
        file.unlink()
        for content in (None, b"{}"):
            if content:
                file.write_bytes(content)
            before = tree_hash(restored)
            with self.assertRaisesRegex(ValueError, "Invalid TEST review file"):
                migration.copy_bundle(restored, root / "invalid")
            with self.assertRaisesRegex(ValueError, "Invalid TEST review file"):
                migration.simulate(restored, before, report, data)
            self.assertEqual(tree_hash(restored), before)
        self.document["context"]["attempt"] = "0" * 32
        substituted = self.save()
        with patch.dict(data["reviews"][0], review_sha256=substituted), self.assertRaisesRegex(
                ValueError, "TEST review identity mismatch"):
            history(self.home, data)

    def remember(self, row, build):
        number = build["number"]
        build["displayName"] = "Admitted " + row["id"]
        self.owners.setdefault(row["job"], []).append(build)
        path = f"/job/{row['job']}/{number}/"
        self.runs[path] = build
        folder = self.home / "builds" / row["id"]
        steps = stage_results(*evidence.verified_passes(folder, row))
        lines = ["[Pipeline] { (Admission)"]
        for name, result, ms in steps:
            lines.extend([f"[Pipeline] {{ ({name})", f"{name} {result} {ms}ms"])
        lines.append("[Pipeline] { (Verify evidence)" if row["result"] == "SUCCESS"
                     else "Unverified stage: java - check failed")
        self.consoles[path + "consoleText"] = "\n".join(lines).encode()

    def record_active(self):
        verdict, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(verdict, "PASS")
        deployment.enqueue_pass(self.registry, self.row, details)
        with self.registry.transaction() as db:
            url = "http://127.0.0.1:" + str(19000 + self.build["number"])
            db.execute("UPDATE deployments SET status='ACTIVE',url=? WHERE attempt=?", (url, self.row["id"]))
        self.remember(self.row, self.build)

    def record_failure(self, branch):
        red = git(self.origin, "commit-tree", branch["sha"] + "^{tree}", "-p", branch["sha"], "-m", "Red")
        git(self.origin, "update-ref", branch["ref"], red)
        attempt, _ = self.registry.admit(branch["ref"], red)
        job = branch["job"]
        self.registry.record(self.registry.history()[-1], "finished",
                             self.registry.client.url + f"/job/{job}/43/", "FAILURE")
        row = self.registry.history()[-1]
        record = evidence.Evidence(self.home / "builds" / attempt, row, "agent2", 43, "sha256:" + "1" * 64)
        record.data.update(SOURCE, testedSha=red, clientSha256=CLIENT)
        record.record("quick", "PASS", 600, "verified", dict(exitCode=0, failed=[], notices=dict(react=0),
                                                             python=proof()))
        record.record("java", "FAIL", 600, "failed task :test", dict(exitCode=1, failed=[":test"]))
        action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(row).items()])
        self.remember(row, dict(number=43, building=False, result="FAILURE", duration=1400, actions=[action],
                                description=f"027 agent2 {job} 43 {attempt} java {red}"))
        return red

    @patch("ci.migration_receipt.deployment_runtime.Runtime")
    def test_exact_green_red_master_receipt_and_negative_controls(self, runtime):
        self.owners, self.runs, self.consoles = {}, {}, {}
        self.create(synchronized=True)
        branch = self.row
        self.record_active()
        red = self.record_failure(branch)
        integrated = squash(self.origin, branch["target_sha"], branch["sha"])
        git(self.origin, "update-ref", MASTER, integrated)
        self.qualify(MASTER, integrated, number=44)
        self.record_active()
        config = self.registry.config
        controller = Controller(self.home, config.port)

        def query(path):
            if "allBuilds" in path:
                return dict(allBuilds=self.owners[path.split("/")[2]])
            return self.runs[path.split("api/json")[0]]

        controller.query = query
        controller.get = self.consoles.__getitem__
        data = ledger(self.home, config)
        self.assertEqual(data["tests"], deployment.history(self.registry))
        snapshot = history(self.home, data)
        self.assertEqual(len(snapshot["deployments"]), 2)
        self.assertEqual(len(snapshot["approvals"]), 2)
        sample = dict(project=PERMANENT, registry=snapshot, controller=inventory(TARGETS.values()),
                      projects={}, stack=dict(volume=dict(state="state"), container={}, network={}))
        for key in ("deployments", "approvals"):
            altered = copy.deepcopy(sample)
            altered["registry"][key][branch["id"]] = digest("substituted")
            with self.assertRaisesRegex(ValueError, "TEST evidence"):
                migration.compare(sample, altered)
        self.assertEqual(len(data["attempts"]), 3)
        revisions = [branch["sha"], red, integrated]

        def verify():
            return acceptance(config, controller, data, revisions)

        receipts = verify()
        self.assertEqual([item["build"] for item in receipts], [42, 43, 44])
        self.assertEqual(runtime.return_value.health.call_count, 2)
        self.assertNotIn("test", receipts[1])
        with patch.dict(data["tests"][0], requested_sha=red), self.assertRaises(ValueError):
            verify()
        with patch.dict(data["attempts"][1], result="SUCCESS"), self.assertRaises(ValueError):
            verify()
        with patch.dict(self.build, description="METADATA ONLY"), self.assertRaises(ValueError):
            verify()
        with patch.dict(self.consoles, {next(iter(self.consoles)): b""}), self.assertRaises(ValueError):
            verify()
        runtime.return_value.version.return_value = False
        with self.assertRaises(ValueError):
            verify()
