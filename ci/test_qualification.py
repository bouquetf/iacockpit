"""Qualify two real Jenkins jobs and TEST on a synthetic fork and squash."""

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import uuid

from . import deployment, evidence, probe_deployment, promotion, qualification_metrics as metrics, service, test_build
from .broker import Broker
from .deployment_runtime import Runtime, docker, request
from .measure import fixture, git
from .probe_deployment import FaultRuntime, create_project
from .qualify_probe import compatible_pair
from .registry import Registry
from .runner import browser
from .snapshot import MergeConflict, candidate
from .source import Config, MASTER
from .test_broker import PromotionFixture, check_disclosure, copy_fixture, simulate_review
from .test_cluster import BRANCH_JOB, MASTER_JOB, Cluster, graph_labels
from .test_runner import browser_proof


BRANCH = "refs/heads/story/070"
RED_TEST = "src/test/java/org/jaalon/iacockpit/action/ActionStateTest.java"


def publish(home, port, revision, marker):
    """Send only synthetic refs to the observer. The source checkout stays read-only."""
    repo, config = fixture(home, port)
    origin = home / "published"
    origin.mkdir()
    git(origin, "init", "--template=", "-b", "master")
    copy_fixture(origin, revision)
    git(origin, "read-tree", revision)
    (origin / "Jenkinsfile").write_text(f"error '{marker}'\n", encoding="ascii")
    git(origin, "add", "Jenkinsfile")
    root = git(origin, "commit-tree", git(origin, "write-tree"), "-m", "Witness")
    target, source = compatible_pair(origin, root)
    git(origin, "update-ref", MASTER, target)
    git(origin, "update-ref", BRANCH, source)
    config.write_text(json.dumps(dict(repository=str(repo), origin=str(origin), refs=[BRANCH, MASTER], port=port)))
    return config, origin, target, source


def defect(origin, source, kind):
    git(origin, "read-tree", source)
    if kind == "red":
        path = RED_TEST
        data = subprocess.check_output(["git", "show", source + ":" + path], cwd=origin, timeout=10)
        if b"assertTrue(" not in data:
            raise ValueError("Missing assertion for the red fixture")
        data = data.replace(b"assertTrue(", b"assertFalse(", 1)
    elif kind == "conflict":
        path, data = "probe-target.md", b"conflicting addition\n"
    else:
        raise ValueError("Unknown fault")
    (origin / path).parent.mkdir(parents=True, exist_ok=True)
    (origin / path).write_bytes(data)
    git(origin, "add", path)
    return git(origin, "commit-tree", git(origin, "write-tree"), "-p", source, "-m", kind)


def squash(origin, target, source):
    tree = git(origin, "merge-tree", "--write-tree", target, source)
    return git(origin, "commit-tree", tree, "-p", target, "-m", "Integrated")


def stage_results(source, combined):
    return [(prefix + step["id"], step["status"], step["durationMs"])
            for prefix, manifest in (("", source), ("combined-", combined)) if manifest
            for step in manifest["stages"] if step["report"]]


def retain(folder, destination, row, markers):
    """Keep verified artifacts, never the controller, Git clone or credentials."""
    phases = evidence.verified_passes(folder, row)
    for index, manifest in enumerate(phases):
        if not manifest:
            continue
        path = folder / "combined" if index else folder
        output = destination / "combined" if index else destination
        output.mkdir(mode=0o700)
        files = ["manifest.json", *(s["report"] for s in manifest["stages"] if s["report"])]
        files.extend(c["path"] for c in manifest["components"])
        for name in files:
            payload = (path / name).read_bytes()
            check_disclosure(payload, markers)
            (output / name).write_bytes(payload)
    evidence.verified_passes(destination, row)
    evidence.write_json(destination / "history.json", dict(row))
    return phases


def audit_findings(ui):
    browser.validate_report(ui["results"])
    return [dict(suite=case["suite"], caseId=case["id"], state=audit["state"], rules=audit["rules"])
            for case in ui["results"]["cases"] for audit in case["audits"] if audit["incomplete"]]


class QualificationFixtureTests(PromotionFixture, unittest.TestCase):
    def test_graph_labels_handle_compact_and_multiline_nodes(self):
        cluster = Mock()
        cluster.compose.return_value = ("<displayName>Admission</displayName><name>combined-quick</name>\n"
                                        "<displayName>Verify evidence</displayName>")
        self.assertEqual(graph_labels(cluster, BRANCH_JOB, 1), ["Admission", "Verify evidence", "combined-quick"])
        with self.assertRaises(ValueError):
            graph_labels(cluster, "../outside", 1)
        cluster.compose.assert_called_once()

    def test_revision_and_squash_reach_the_isolated_clone(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        head = git(promotion.CONTROL_ROOT, "rev-parse", "HEAD")
        path, origin, target, source = publish(home, Cluster().port, head, "synthetic")
        registry = Registry(Config.read(path))
        repo = registry.config.repository
        registry.client.submit = Mock(return_value=("queued", None))
        registry.admit(BRANCH, source)
        row, = registry.history()
        self.assertEqual(row["target_sha"], target)
        _, combined = candidate(repo, source, target, True)
        self.assertEqual(combined["parents"], [target, source])
        self.assertEqual(git(repo, "show", source + ":Jenkinsfile"), "error 'synthetic'")
        red = defect(origin, source, "red")
        self.assertEqual(git(origin, "diff", "--name-only", source, red), RED_TEST)
        conflict = defect(origin, source, "conflict")
        with self.assertRaises(MergeConflict):
            candidate(origin, conflict, target, True)
        integrated = squash(origin, target, source)
        git(origin, "update-ref", MASTER, integrated, target)
        registry.admit(MASTER, integrated)
        self.assertNotEqual(integrated, combined["testedSha"])
        self.assertEqual(git(repo, "rev-parse", integrated + "^{tree}"), combined["tree"])
        self.assertEqual(git(repo, "show", integrated + ":Jenkinsfile"), "error 'synthetic'")
        with self.assertRaises(ValueError):
            promotion.local_tips(registry.config, row)

    def test_master_requires_its_own_receipt_and_complete_audit_inventory(self):
        ui = browser_proof(b"package")
        broker = Mock(browser=ui["image"])
        row = dict(ref=MASTER, sha="a" * 40, target_ref="", target_sha="", result="SUCCESS")
        manifest = dict(status="PASS", phase="source", mode="source", testedSha=row["sha"],
                        components=[dict(sha256=ui["packageSha256"])])
        receipt = manifest, "b" * 64, ui, 1000
        with patch.object(promotion, "terminal", return_value=1010):
            metrics.check_package(broker, row, row["sha"], "", receipt, 1010, self)
            self.assertCountEqual(
                [(item["caseId"], item["suite"], item["state"]) for item in audit_findings(ui)],
                [(key, suite, state) for key, (suite, states) in browser.EXPECTED.items() for state in states],
            )
            for change in (dict(phase="combined"), dict(testedSha="c" * 40)):
                with patch.dict(manifest, change), self.assertRaises(AssertionError):
                    metrics.check_package(broker, row, row["sha"], "", receipt, 1010, self)
            case = next(case for case in ui["results"]["cases"] if case["audits"])
            case["audits"].clear()
            with self.assertRaises(AssertionError):
                metrics.check_package(broker, row, row["sha"], "", receipt, 1010, self)

    def test_retained_archive_rejects_marker_and_substitution(self):
        self.create()
        with self.assertRaisesRegex(AssertionError, "Private marker disclosed"):
            retain(self.folder, self.home / "rejected", self.row, [self.row["id"].encode()])
        self.assertFalse(any((self.home / "rejected").iterdir()))
        output = self.home / self.row["id"]
        retain(self.folder, output, self.row, [b"private-marker"])
        record = evidence.read_json(output / "history.json")
        self.assertEqual(evidence.summary(output, record, 80), evidence.summary(self.folder, self.row, 80))
        (output / "combined/package.tar").write_bytes((output / "package.tar").read_bytes())
        with self.assertRaisesRegex(ValueError, "Archive hash mismatch"):
            evidence.summary(output, record, 80)

    def test_guide_commands_on_a_branch_and_its_squash(self):
        self.create(synchronized=True)
        cli = QualificationTests()
        cli.config = self.home / "monitor.json"
        cli.markers = [b"private-marker"]
        branch = self.row
        integrated = squash(self.origin, branch["target_sha"], branch["sha"])
        git(self.origin, "update-ref", MASTER, integrated)
        self.qualify(MASTER, integrated, number=43)
        rows = [json.loads(line) for line in cli.cli("ci", "status").splitlines()]
        self.assertEqual(rows, [dict(branch), dict(self.row)])
        self.assertEqual([row["job"] for row in rows], [BRANCH_JOB, MASTER_JOB])
        for row in rows:
            folder = self.home / "builds" / row["id"]
            for width in (80, 120):
                result = cli.cli("ci.evidence", "--width", str(width), row["id"])
                self.assertEqual(result, evidence.summary(folder, row, width)[1])
        (self.folder / "package.tar").write_bytes(b"damaged")
        self.assertEqual(cli.cli("ci.evidence", "--width", "120", self.row["id"], code=1), "")


class QualificationTests(unittest.TestCase):
    def cli(self, module, *args, code=0):
        result = subprocess.run([sys.executable, "-B", "-m", module, "--config", str(self.config), *args],
                                capture_output=True, timeout=120)
        check_disclosure(result.stdout + result.stderr, self.markers)
        self.assertEqual(result.returncode, code, f"Unexpected {module} exit code")
        return result.stdout.decode().replace("\r\n", "\n").strip()

    def build(self, ref, sha, target, *, parent=None, failure=None):
        if parent:
            state, attempt = self.cli("ci", "retry", parent).split()
        else:
            attempt, state = self.registry.admit(ref, sha)
        self.assertEqual(state, "queued")
        job = MASTER_JOB if ref == MASTER else BRANCH_JOB
        row = self.checks.wait_batch(self.registry, {attempt: (job, sha)}, 1800)[attempt]
        self.assertEqual((row["ref"], row["job"], row["parent"], row["target_sha"]), (ref, job, parent, target))
        folder = self.broker.root / attempt
        output = self.output / attempt
        source, combined = retain(folder, output, row, self.markers)
        selected = combined or source
        report = output / "combined" if combined else output
        package = selected["stages"][-1]
        if package["report"]:
            info = evidence.read_json(report / package["report"], expected=package["sha256"])
            if "browser" in info:
                findings = audit_findings(info["browser"])
                evidence.write_json(output / "incomplete-axe.json", findings)
                print("Incomplete axe rules requiring review", Counter(
                    rule for finding in findings for rule in finding["rules"]), flush=True)
        self.checks.assert_clean(self.broker.owner)
        self.checks.check_outputs(self.cluster, folder, row, self.markers)
        self.assertEqual([json.loads(line) for line in self.cli("ci", "status").splitlines()],
                         [dict(item) for item in self.registry.history()])
        path = row["url"].removeprefix(self.cluster.url)
        elapsed = metrics.build_timing(self.registry, row, path, source["build"], self)
        errors = []
        receipt = metrics.archive(folder, row, errors, self.markers)
        self.assertEqual(row["result"], "FAILURE" if failure else "SUCCESS")
        self.check_stages(output, row, source, combined, path, elapsed, failure)
        expected = failure[0] if failure else "PASS"
        for width in (80, 120):
            display = self.cli("ci.evidence", "--width", str(width), attempt, code=int(bool(failure)))
            self.assertIn("Build " + expected, display)
            self.assertEqual(display, evidence.summary(output, row, width)[1])
            (output / f"summary-{width}.txt").write_text(display, encoding="utf-8")
        if failure:
            self.assertEqual(errors, [failure[1]])
            self.assertEqual(promotion.decision(self.registry, row, None)[0], expected)
            self.confirm_active()
            return row, selected
        self.assertFalse(errors)
        metrics.check_package(self.broker, row, sha, target, receipt, elapsed, self)
        cases = receipt[2]["results"]["cases"]
        self.assertCountEqual([case["id"] for case in cases], browser.EXPECTED.keys())
        self.assertCountEqual(
            [(case["id"], audit["state"]) for case in cases for audit in case["audits"]],
            [(key, state) for key, (_, states) in browser.EXPECTED.items() for state in states],
        )
        self.assertEqual(promotion.decision(self.registry, row, None)[0], "BLOCKED")
        return row, selected

    def check_stages(self, output, row, source, combined, path, elapsed, failure):
        status, _, console = self.cluster.request(path + "consoleText")
        self.assertEqual(status, 200)
        check_disclosure(console.encode(), self.markers)
        graph = graph_labels(self.cluster, row["job"], source["build"])
        steps = stage_results(source, combined)
        names = ["Admission", *(step for step, _, _ in steps)]
        if failure:
            names_and_reasons = {
                "FAIL": ("java", "check failed"),
                "BLOCKED": ("combined-quick", "merge conflict"),
            }
            stage, reason = names_and_reasons[failure[0]]
            self.assertEqual(steps[-1][:2], (stage, failure[0]))
            self.assertIn(f"Unverified stage: {stage} - {reason}", console)
        else:
            names.append("Verify evidence")
            for manifest, directory in ((source, output), (combined, output / "combined")):
                if manifest:
                    self.assertEqual(manifest["tools"]["image"], self.broker.image)
                    quick = evidence.read_json(directory / "quick.json")
                    self.assertTrue({":compileJava", ":compileTestJava", ":verifyModules", ":checkstyleMain",
                                     ":checkstyleTest"} <= set(quick["tasks"]))
                    promotion.stage_proofs(directory, manifest)
        self.assertEqual(graph, sorted(names))
        labels = re.findall(r"^\[Pipeline\] \{ \(([^)]+)\)\s*$", console, re.MULTILINE)
        self.assertEqual(labels, names)
        replies = re.findall(r"^([a-z-]+) ([A-Z]+) (\d+)ms\s*$", console, re.MULTILINE)
        self.assertEqual([(name, result, int(ms)) for name, result, ms in replies], steps)
        attempt = row["id"]
        begin, = re.findall(rf"Started {attempt} on {source['agent']} at (\d+)", console)
        end, = re.findall(rf"Exited {attempt} at (\d+)", console)
        self.assertTrue(0 < int(end) - int(begin) <= 1800000)
        self.assertLessEqual(sum(ms for _, _, ms in steps), elapsed)
        evidence.write_json(output / "pipeline.json", dict(graph=graph, consoleStages=labels, replies=steps,
                            startMs=int(begin), exitMs=int(end), jenkinsMs=elapsed,
                            consoleSha256=hashlib.sha256(console.encode()).hexdigest()))
        print("Verified stages", row["id"], names, flush=True)

    def confirm_active(self):
        current = [item for item in deployment.history(self.registry) if item["status"] == "ACTIVE"]
        self.assertEqual(current, self.active)
        for item in current:
            instance = deployment.Candidate.from_record(item)
            url = item["url"]
            self.assertTrue(self.runtime.health(instance, url))
            self.assertTrue(self.runtime.version(instance, url))
            projects = json.loads(request(url, "/api/v1/projects"))
            self.assertEqual([project["name"] for project in projects], [instance.attempt])

    def approve(self, row, manifest, *, unhealthy=False):
        attempt = row["id"]
        document = json.loads(self.cli("ci.evidence", "--requirements", attempt))
        self.assertEqual(document["context"]["testedSha"], manifest["testedSha"])
        # Exercise the genuine approval channel with a synthetic reviewer, never a delivery decision.
        simulate_review(document, self.cluster.home)
        content = json.dumps(document, sort_keys=True).encode()
        digest = hashlib.sha256(content).hexdigest()
        reviews = self.cluster.home / "reviews"
        reviews.mkdir(exist_ok=True)
        (reviews / (attempt + ".json")).write_bytes(content)
        decision, details = promotion.decision(self.registry, row, digest)
        self.assertEqual(decision, "PASS")
        instance = deployment.Candidate.from_pass(row, details)
        self.assertEqual(instance.package_sha256, manifest["components"][0]["sha256"])
        self.assertEqual(instance.tested_sha, manifest["testedSha"])
        self.addCleanup(self.runtime.remove, instance)
        before = deployment.history(self.registry)
        result = self.cli("ci.evidence", "--approve-test", "--review-sha256", digest, attempt)
        self.assertIn("TEST review recorded", result)
        self.assertEqual(deployment.history(self.registry), before)
        runtime = self.runtime
        if unhealthy:
            runtime = FaultRuntime(self.registry.config)
            runtime.fault = "Health"
        self.assertEqual(service.deploy_pending(self.registry, runtime), int(unhealthy))
        item = deployment.history(self.registry)[-1]
        self.assertEqual(deployment.Candidate.from_record(item), instance)
        if unhealthy:
            self.assertEqual((item["status"], item["reason"], item["cleanup"]), ("FAILED", "Health check failed", 0))
        else:
            self.assertEqual(item["status"], "ACTIVE")
            self.assertNotIn(int(item["url"].split(":")[-1]), (8080, 15432, 18080, self.cluster.port))
            self.assertNotIn(item["url"], [entry["url"] for entry in self.active])
            self.check_networks(instance)
            self.active.append(item)
            create_project(item["url"], attempt)
            reply = self.cli("ci.evidence", "--promotion", "--review-sha256", digest, attempt)
            self.assertIn("Promotion PASS", reply)
            self.assertIn(instance.package_sha256, "".join(reply.split()))
        self.confirm_active()
        evidence.write_json(self.output / attempt / "test.json",
                            dict(syntheticReview=True, **{k: v for k, v in item.items() if k != "url"}))
        print("Synthetic review only", attempt, instance.tested_sha, instance.package_sha256,
              item["status"], item["reason"], flush=True)
        return digest

    def check_networks(self, instance):
        name = self.runtime.name(instance)
        app, db, proxy = json.loads(docker("inspect", name + "-app", name + "-db", name + "-proxy"))
        network = name + "-private"
        self.assertTrue(json.loads(docker("network", "inspect", network))[0]["Internal"])
        self.assertFalse(proxy["Mounts"])
        for node in (app, db):
            self.assertEqual(set(node["NetworkSettings"]["Networks"]), {network})
            self.assertFalse(node["HostConfig"]["PortBindings"] or node["Mounts"])
        self.assertIn("/var/lib/postgresql/data", db["HostConfig"]["Tmpfs"])
        self.assertEqual(set(proxy["NetworkSettings"]["Networks"]), {network, name + "-front"})

    def reject_damaged(self, row, digest):
        folder = self.broker.root / row["id"]
        selected = folder / "combined"
        for name in ("package.json", "manifest.json", "quick.json"):
            path = selected / name
            original = path.read_bytes()
            try:
                path.unlink()
                self.assertEqual(promotion.decision(self.registry, row, digest)[0], "BLOCKED")
                path.write_bytes((folder / name).read_bytes())
                self.assertEqual(promotion.decision(self.registry, row, digest)[0], "BLOCKED")
            finally:
                path.write_bytes(original)
        self.assertEqual(promotion.decision(self.registry, row, digest)[0], "PASS")
        self.confirm_active()

    def reject_metadata_only(self, master, approved):
        # Restart only this project's controller and agents, with the broker already stopped.
        self.cluster.env["CI_MODE"] = "metadata"
        self.cluster.compose("up", "-d", "--force-recreate")
        self.cluster.wait_ready()
        state, attempt = self.cli("ci", "retry", master["id"]).split()
        self.assertEqual(state, "queued")
        row = self.checks.wait_batch(self.registry, {attempt: (MASTER_JOB, master["sha"])}, 90)[attempt]
        self.assertEqual((row["result"], row["parent"]), ("SUCCESS", master["id"]))
        path = row["url"].removeprefix(self.cluster.url)
        build = self.cluster.get(path + "api/json?tree=number,description")
        self.assertTrue(build["description"].startswith("METADATA ONLY "))
        self.assertEqual(graph_labels(self.cluster, MASTER_JOB, build["number"]), ["Admission"])
        status, _, console = self.cluster.request(path + "consoleText")
        self.assertEqual(status, 200)
        check_disclosure(console.encode(), self.markers)
        self.assertIn("Accepted " + master["sha"], console)
        self.assertFalse((self.broker.root / attempt).exists())
        self.assertEqual(promotion.decision(self.registry, row, approved)[0], "BLOCKED")
        self.assertEqual(self.cli("ci.evidence", "--approve-test", "--review-sha256", approved,
                                  attempt, code=2), "TEST review BLOCKED")
        self.assertEqual(service.deploy_pending(self.registry, self.runtime), 0)
        self.confirm_active()
        evidence.write_json(self.output / "metadata.json", dict(row, promotion="BLOCKED", stages=["Admission"]))

    def test_branch_then_squashed_master(self):
        revision = os.environ["CI_CANDIDATE_SHA"]
        self.assertEqual(revision, git(promotion.CONTROL_ROOT, "rev-parse", "HEAD"))
        settings = dict(image=os.environ["CI_RUNNER_IMAGE"], pool=os.environ["CI_TEST_POOL"])
        image = os.environ["CI_BROWSER_IMAGE"]
        self.output = Path("build/070") / ("qualification-" + uuid.uuid4().hex)
        self.output.mkdir(mode=0o700, parents=True)
        print("Qualification evidence", self.output, "HEAD", revision, "synthetic approval only", flush=True)
        self.checks = test_build.BuildTests()
        self.active = []
        with Cluster(mode="build") as cluster:
            self.cluster = cluster
            marker = secrets.token_hex()
            self.markers = [marker.encode()]
            self.markers.extend((cluster.home / item).read_bytes() for item in ("admin.password", "adapter.token"))
            self.config, origin, target, source = publish(cluster.home, cluster.port, revision, marker)
            self.registry = Registry(Config.read(self.config))
            self.broker = Broker(self.registry, cluster.project, settings["image"], browser=image)
            evidence.write_json(cluster.home / "test-runtime.json", settings)
            self.runtime = Runtime(self.registry.config)
            self.probe = probe_deployment.DeploymentProbe()
            self.probe.runtime = self.runtime
            before = self.probe.inventory()
            self.assertFalse(any(before.values()))
            evidence.write_json(self.output / "before.json", dict(head=revision, runner=settings["image"],
                                browser=image, resources=before, syntheticReview=True))
            self.addCleanup(self.verify_cleanup, before)
            with test_build.serving(self.broker):
                branch, combined = self.build(BRANCH, source, target)
                self.assertEqual(combined["phase"], "combined")
                digest = self.approve(branch, combined)
                self.reject_damaged(branch, digest)

                for kind, failure in (("red", ("FAIL", "failed task :test")),
                                      ("conflict", ("BLOCKED", "merge conflict"))):
                    revision = defect(origin, source, kind)
                    git(origin, "update-ref", BRANCH, revision)
                    self.build(BRANCH, revision, target, failure=failure)

                integrated = squash(origin, target, source)
                self.assertNotIn(integrated, (target, source, combined["testedSha"]))
                git(origin, "update-ref", BRANCH, source)
                git(origin, "update-ref", MASTER, integrated, target)
                self.assertEqual(promotion.decision(self.registry, branch, digest)[0], "BLOCKED")
                self.confirm_active()
                master, manifest = self.build(MASTER, integrated, "")
                self.assertEqual((manifest["tree"], manifest["parents"]), (combined["tree"], [target]))
                self.assertEqual(promotion.decision(self.registry, master, digest)[0], "BLOCKED")
                approved = self.approve(master, manifest)
                retry, repeated = self.build(MASTER, integrated, "", parent=master["id"])
                self.approve(retry, repeated, unhealthy=True)
                self.assertEqual(len(self.registry.history()), 5)
                self.assertEqual(len(self.active), 2)
            self.reject_metadata_only(master, approved)
        self.verify_offline()

    def verify_offline(self):
        histories = list(self.output.glob("*/history.json"))
        self.assertEqual(len(histories), 5)
        for folder in histories:
            row = evidence.read_json(folder)
            for width in (80, 120):
                expected = (folder.parent / f"summary-{width}.txt").read_text(encoding="utf-8")
                _, text = evidence.summary(folder.parent, row, width)
                self.assertEqual(text, expected)
                self.assertLessEqual(max(map(len, text.splitlines())), width)
                check_disclosure(text.encode(), self.markers)
        print("Verified offline archives", self.output, flush=True)

    def verify_cleanup(self, before):
        after = self.probe.inventory()
        evidence.write_json(self.output / "after.json", after)
        self.assertEqual(after, before)
        self.checks.assert_clean(self.broker.owner)
        self.cluster.check_empty_project()
        print("TEST, runners and Jenkins removed", after, flush=True)
