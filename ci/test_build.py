"""End-to-end builds on a disposable two-agent Jenkins installation."""

import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stdout
import dataclasses
import hashlib
import http.client
import io
from itertools import batched
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
from threading import Event
import time
import unittest
from unittest.mock import Mock, call, patch

from .broker import Broker, Lane, Mailbox, Request
from .evidence import inspect_log, summary, verify_manifest
from .isolation import Sandbox, bounded, java_reports, owned
from .measure import fixture, git, peak
from .registry import Registry
from .runner.prepare import TRUST
from .runner.probe import STAGES, command, docker
from .service import background_watch
from .source import Config, MASTER
from .test_broker import check_disclosure, copy_fixture
from .test_cluster import BRANCH_JOB, MASTER_JOB, Cluster

IMAGE = os.environ.get("CI_RUNNER_IMAGE", "sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4")

REPORT_MARKER = b"REPORT_CANARY"

MODULE_TEST = b"""
dependencies {
    testImplementation("org.junit.jupiter:junit-jupiter:6.1.3")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher:6.1.3")
}
tasks.test {
    useJUnitPlatform()
}
"""

REPORT_DEFECTS = {
    "module-missing": b"check(folder.deleteRecursively())",
    "module-masked": rb'report.writeText(report.readText().replace("skipped=\"1\"", "skipped=\"0\""))',
    "module-error": rb'report.writeText(report.readText().replace("errors=\"0\"", "errors=\"1\""))',
    "module-failure": rb'report.writeText(report.readText().replace("failures=\"0\"", "failures=\"1\""))',
    "module-link": b"""val original = folder.resolve("original")
        check(report.renameTo(original))
        Files.createSymbolicLink(report.toPath(), original.toPath())""",
}


def witness(repo, defect: str):
    git(repo, "read-tree", TRUST)

    def put(path, content):
        oid = subprocess.check_output(["git", "hash-object", "-w", "--stdin"], cwd=repo,
                                      input=content, timeout=10).decode().strip()
        git(repo, "update-index", "--add", "--cacheinfo", "100644," + oid + "," + path)

    def replace(path, before, after):
        data = subprocess.check_output(["git", "show", TRUST + ":" + path], cwd=repo, timeout=10)
        if before not in data:
            raise ValueError("Invalid fixture")
        put(path, data.replace(before, after, 1))

    test = "web/tests/components.test.tsx"
    put(test, (Path(__file__).resolve().parents[1] / test).read_bytes().replace(b"\r\n", b"\n"))
    put("Jenkinsfile", b"error 'Candidate pipeline must not execute'")
    identity = "foundation/src/main/java/org/jaalon/iacockpit/core/identity/"
    if defect == "consumer":
        replace(identity + "ActorProvider.java", b"getCurrentActor", b"currentActor")
    elif defect == "accessor":
        replace(identity + "Actor.java", b"String id", b"String identifier")
    elif defect == "foundation":
        replace(identity + "ActorProvider.java", b"Actor getCurrentActor", b"MissingType getCurrentActor")
    elif defect in ("module-green", "module-disabled") or defect in REPORT_DEFECTS:
        if defect == "module-green":
            put("web/tests/warning.test.tsx",
                b"import { expect, test } from 'vitest'\n\n"
                b"test('reports the fixture path', () => expect(import.meta.url).toContain('warning.test.tsx'))\n")
            put("web/tests/warning/.test.tsx",
                b"import { expect, test } from 'vitest'\n\n"
                b"test('reports the hidden path', () => expect(import.meta.url).toContain('warning/.test.tsx'))\n")
        disabled = b""
        script = MODULE_TEST
        if defect in ("module-disabled", "module-masked"):
            disabled = b"    @org.junit.jupiter.api.Disabled @Test void skipped() {}\n"
        if defect in REPORT_DEFECTS:
            script += b"""
tasks.test {
    doLast {
        val folder = reports.junitXml.outputLocation.get().asFile
        val report = folder.resolve("TEST-org.jaalon.iacockpit.ModuleTest.xml")
        check(report.isFile)
        """ + REPORT_DEFECTS[defect] + b"\n    }\n}\n"
        original = subprocess.check_output(["git", "show", TRUST + ":foundation/build.gradle.kts"],
                                           cwd=repo, timeout=10)
        imports = b"import java.nio.file.Files\n\n" if defect == "module-link" else b""
        put("foundation/build.gradle.kts", imports + original + script)
        put("foundation/src/test/java/org/jaalon/iacockpit/ModuleTest.java",
            b"package org.jaalon.iacockpit;\n\nimport org.junit.jupiter.api.Test;\n\n"
            b"class ModuleTest {\n    @Test void green() {}\n" + disabled + b"}\n")
    elif defect == "drift":
        put("web/src/generated/unexpected.ts", b"")
    elif defect == "compile":
        put("src/main/java/Broken.java", b"invalid")
    elif defect == "red":
        replace("src/test/java/org/jaalon/iacockpit/action/ActionStateTest.java", b"assertTrue", b"assertFalse")
    elif defect in ("report-green", "report-red"):
        assertion = b"assertTrue(ActionState.OPEN.canTransitionTo(ActionState.IN_PROGRESS));"
        statement = (b'System.out.println("' + REPORT_MARKER + b'");\n        ' + assertion
                     if defect == "report-green" else b'fail("<script>' + REPORT_MARKER + b'</script>");')
        replace("src/test/java/org/jaalon/iacockpit/action/ActionStateTest.java", assertion, statement)
    elif defect == "missing":
        replace("gradle.properties", b"3.40.2", b"3.40.999")
    elif defect in ("skipped", "gateway-green", "gateway-red"):
        replace("settings.gradle.kts", b'include("foundation")', b'include("foundation", "gateway")')
        script = subprocess.check_output(["git", "show", TRUST + ":foundation/build.gradle.kts"],
                                         cwd=repo, timeout=10)
        if defect == "skipped":
            script += b'\ntasks.named("checkstyleMain") { onlyIf { false } }\n'
        put("gateway/build.gradle.kts", script)
        source = b"public class Gateway {}\n"
        if defect == "gateway-red":
            source = b"public class Gateway { MissingType value; }\n"
        put("gateway/src/main/java/Gateway.java", source)
    elif defect in ("warning", "react", "failed-task"):
        marker = {"warning": b"warning: synthetic diagnostic", "react": b"not wrapped in act",
                  "failed-task": b"> Task :test FAILED"}[defect]
        script = subprocess.check_output(["git", "show", TRUST + ":build.gradle.kts"], cwd=repo, timeout=10)
        put("build.gradle.kts", script + b'\nprintln("' + marker + b'")\n')
    elif defect != "baseline":
        raise ValueError("Invalid defect")
    return git(repo, "commit-tree", git(repo, "write-tree"), "-p", TRUST, "-m", defect)


@contextmanager
def serving(broker: Broker):
    with ThreadPoolExecutor(max_workers=1) as pool:
        stop = Event()
        service = pool.submit(broker.serve, stop)
        try:
            yield
        finally:
            stop.set()
            service.result()


def create_broker(cluster, *, target=None):
    repo, config = fixture(cluster.home, cluster.port)
    if target:
        config.write_text(json.dumps(dict(json.loads(config.read_bytes()), target=target)))
    copy_fixture(repo)
    (repo / "untracked").touch()
    return Broker(Registry(Config.read(config)), cluster.project, IMAGE)


def targeted_revisions(repo):
    # The bootstrap pack deliberately omits history. Give the fixture a complete local ancestry.
    green = witness(repo, "module-green")
    base = git(repo, "commit-tree", TRUST + "^{tree}", "-m", "root")
    source = git(repo, "commit-tree", green + "^{tree}", "-p", base, "-m", "source")
    (repo / "target.txt").write_text("target")
    git(repo, "read-tree", base)
    git(repo, "add", "target.txt")
    target = git(repo, "commit-tree", git(repo, "write-tree"), "-p", base, "-m", "target")
    git(repo, "read-tree", green)
    git(repo, "add", "target.txt")
    tree = git(repo, "write-tree")
    review = git(repo, "commit-tree", tree, "-p", target, "-m", "review")
    successor = git(repo, "commit-tree", tree, "-p", review, "-m", "successor")
    return target, source, review, successor


@contextmanager
def installation(timeout=1800):
    with Cluster(mode="build", timeout=timeout) as cluster:
        broker = create_broker(cluster)
        with serving(broker):
            yield cluster, broker


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        message = f"027 agent1 main 42 {'a' * 32} java {int(time.time())}"
        self.request = Request.parse("agent1", message)
        self.lane = Lane(Mock(browser=None), "agent1")
        self.lane.mail.container = "agent"
        self.lane.mail.read = Mock(return_value=message)
        self.lane.mail.reply = Mock()
        data = dict(attempt=self.request.attempt, build=42, phase="source")
        self.evidence = Mock(data=data, stages=[dict(status="PASS"), dict(status="BLOCKED")])
        self.lane.session = Sandbox("owner", self.evidence)
        self.lane.session.runner = "runner"
        self.lane.session.client = "a" * 64
        self.enterContext(patch.object(Request, "active"))
        self.enterContext(patch("ci.isolation.cleanup"))
        self.enterContext(patch("ci.broker.report.collect", return_value={}))
        self.enterContext(patch("ci.broker.report.projection", return_value=b"{}"))
        self.process = self.enterContext(patch("ci.isolation.subprocess.Popen"))
        client = self.process.return_value.__enter__.return_value
        client.stdout = io.BytesIO(b"Runner started java\n")
        client.wait.return_value = 1

    def test_no_submission_on_launch_failure(self):
        self.process.side_effect = OSError()
        with patch.object(self.lane.mail, "publish") as publish:
            self.lane.handle(self.request, Event())
        publish.assert_called_once_with(self.request, b"{}")
        self.assertEqual(self.evidence.record.call_args.args[1], "BLOCKED")

    def test_docker_refusal_before_cancellation_does_not_confirm_start(self):
        stop = Event()
        client = self.process.return_value.__enter__.return_value
        client.stdout = io.BytesIO(b"Error response from daemon: container is not running\n")
        client.wait.side_effect = lambda timeout: stop.set() or 1
        with patch.object(self.lane.mail, "publish") as publish:
            self.lane.handle(self.request, stop)
        self.process.assert_called_once()
        client.wait.assert_called_once()
        self.assertEqual(self.evidence.record.call_args.args[1], "BLOCKED")
        publish.assert_called_once_with(self.request, b"{}")

    def test_only_matching_preamble_is_removed_before_enforcing_output_limit(self):
        client = self.process.return_value.__enter__.return_value
        args = command("java", self.lane.session.client)
        for prefix in (b"", b"Runner started web\n", b"legacy\nRunner started java\n", b"Runner started java\n"):
            with self.subTest(prefix=prefix):
                started = Mock()
                client.stdout = io.BytesIO(prefix + b"output")
                matches = prefix == b"Runner started java\n"
                expected = b"output" if matches else prefix + b"output"
                self.assertEqual(bounded("runner", args, len(expected), Mock(), on_started=started), (1, expected))
                self.assertEqual(started.call_count, int(matches))
        client.stdout = io.BytesIO(b"Runner started java\n" + b"x" * 33)
        with self.assertRaisesRegex(ValueError, "Output limit"):
            bounded("runner", args, 32, Mock(), on_started=Mock())

    def test_submission_is_independent_of_the_final_projection(self):
        with patch("ci.broker.docker") as send:
            self.lane.handle(self.request, Event())
        marker, projection = send.call_args_list
        self.assertEqual(marker.args[-1], f"{self.request.attempt}-42-java.started")
        self.assertEqual(json.loads(marker.kwargs["data"]), dict(
            version=1, job="main", build=42, attempt=self.request.attempt, step="java"))
        self.assertEqual(projection.args[-1], f"{self.request.attempt}-42-java")
        self.assertEqual(self.evidence.record.call_args.args[1], "FAIL")

    def test_marker_failure_does_not_change_the_verdict(self):
        self.process.return_value.__enter__.return_value.wait.return_value = 0
        with (patch("ci.broker.docker", side_effect=[OSError("REPORT_CANARY"), ""]) as send,
              patch("ci.isolation.inspect_log", return_value=("verified", {})),
              patch("ci.isolation.java_reports", return_value={"modules": {}}),
              patch("ci.broker.success_issue", return_value=None),
              redirect_stdout(io.StringIO()) as log):
            self.lane.handle(self.request, Event())
        self.assertNotIn("REPORT_CANARY", log.getvalue())
        self.assertEqual(send.call_count, 2)
        self.assertEqual(self.evidence.record.call_args.args[1], "PASS")
        self.assertEqual(self.lane.mail.reply.call_args.args[1], "PASS")


class ModuleReportTests(unittest.TestCase):
    def test_gateway_boundary_must_be_counted_in_root(self):
        root = b"Runner JUnit :test 5 /tmp/src/build/test-results/test\n"
        child = b"Runner JUnit :gateway:test 4 /tmp/src/gateway/build/test-results/test\n"
        success = b' skipped="0" failures="0" errors="0">'
        migration = b'<testsuite name="org.jaalon.iacockpit.core.db.FlywayMigrationTest" tests="1"' + success
        gateway = b'<testsuite name="org.jaalon.iacockpit.gateway.GatewayBoundaryTest" tests="4"' + success
        with patch("ci.isolation.bounded", return_value=(0, migration + b"\n" + gateway)):
            self.assertEqual(java_reports("runner", None, root, {})["gatewayBoundaryTests"], 4)
        with patch("ci.isolation.bounded", side_effect=[(0, migration), (0, gateway)]):
            output = root.replace(b" 5 ", b" 1 ") + child
            self.assertNotIn("gatewayBoundaryTests", java_reports("runner", None, output, {}))

    def test_boundary_diagnostics_are_independent(self):
        for marker, reason in [(b"Project dependency cycle:", "module dependency cycle"),
                               (b"Gateway must depend only on foundation", "forbidden module dependency"),
                               (b"Foundation must not depend on other projects", "forbidden module dependency"),
                               (b"The application must assemble gateway and foundation", "forbidden module dependency"),
                               (b"Infrastructure must depend only on foundation and gateway",
                                "forbidden module dependency"),
                               (b"Workspace must depend only on foundation and infrastructure",
                                "forbidden module dependency"),
                               (b"Legacy actions must depend only on foundation and infrastructure",
                                "forbidden module dependency"),
                               (b"The application must assemble gateway, foundation, infrastructure and workspace",
                                "forbidden module dependency"),
                               (b"The application must assemble gateway, foundation, infrastructure, workspace and legacy actions",
                                "forbidden module dependency"),
                               (b"GatewayBoundaryTest > routesCannotUsePersistence", "gateway boundary violation")]:
            with self.subTest(marker=marker, reason=reason):
                actual, facts = inspect_log("quick", 1, marker + b" SYNTHETIC_MARKER")
                self.assertEqual(actual, reason)
                self.assertNotIn("SYNTHETIC_MARKER", json.dumps(facts))

    def test_gateway_collection(self):
        root = b"Runner JUnit :test 1 /tmp/src/build/test-results/test\n"
        gateway = b"Runner JUnit :gateway:test 1 /tmp/src/gateway/build/test-results/test\n"
        header = b'<testsuite name="Example" tests="1" skipped="0" failures="0" errors="0">'
        migration = header.replace(b"Example", b"org.jaalon.iacockpit.core.db.FlywayMigrationTest")

        def collect(output, first=migration, second=header, previous=None):
            with patch("ci.isolation.bounded", side_effect=[(0, first), (0, second)]):
                return java_reports("runner", None, output, previous or {})

        suite = collect(root + gateway)
        self.assertEqual(suite["tests"], 2)
        self.assertEqual(set(suite["modules"]), {":", ":gateway"})
        self.assertIsNone(collect(root + gateway, header, migration))
        self.assertIsNone(collect(root + gateway.replace(b" 1 ", b" 2 ")))
        self.assertIsNone(collect(root + gateway.replace(b"gateway/", b"../")))
        self.assertIsNone(collect(root + gateway.replace(b"gateway/", b"")))
        self.assertIsNone(collect(root, previous=suite["modules"]))
        cached = (root + gateway).replace(b" 1 ", b" cached ")
        self.assertIsNone(collect(cached))
        self.assertEqual(collect(cached, previous=suite["modules"]), suite)


class RunnerSamplingTests(unittest.TestCase):
    @patch("ci.test_build.time.sleep")
    @patch("ci.test_build.subprocess.run", return_value=subprocess.CompletedProcess([], 1))
    def test_failed_probe_during_removal(self, _probe, sleep):
        with patch("ci.test_build.docker", side_effect=["abc", ""]) as status:
            self.assertIsNone(sample_runner("abc"))
            status.assert_called_with("ps", "-aq", "--filter", "id=abc", timeout=1)
            sleep.assert_called_once()

    @patch("ci.test_build.time.sleep")
    @patch("ci.test_build.subprocess.run", return_value=subprocess.CompletedProcess([], 1))
    def test_failed_probe_on_persistent_runner(self, _probe, sleep):
        with patch("ci.test_build.docker", return_value="abc"):
            with self.assertRaisesRegex(AssertionError, "Runner measurements unavailable"):
                sample_runner("abc")
            self.assertEqual(sleep.call_count, 4)


def sample_runner(runner):
    script = """
        cut -d' ' -f1 /proc/uptime
        awk '/^usage_usec / {print $2}' /sys/fs/cgroup/cpu.stat
        cat /sys/fs/cgroup/memory.current
        df -k --output=used /tmp | tail -1
    """
    probe = subprocess.run(["docker", "exec", runner, "sh", "-ec", script], capture_output=True, timeout=5)
    if probe.returncode:
        # Docker can reject exec before the broker's removal is visible in ps.
        for attempt in range(5):
            if attempt:
                time.sleep(0.25)
            if not docker("ps", "-aq", "--filter", "id=" + runner, timeout=1):
                return None
        raise AssertionError("Runner measurements unavailable")
    timestamp, cpu, memory, temporary = probe.stdout.split()
    return float(timestamp), int(cpu), int(memory), int(temporary)


def report_peaks(attempt, samples):
    if len(samples) < 2:
        raise AssertionError("Runner measurements unavailable")
    intervals = [b[0] - a[0] for a, b in zip(samples, samples[1:])]
    cores = [(b[1] - a[1]) / 1e6 / interval for a, b, interval in zip(samples, samples[1:], intervals)]
    print(attempt, len(samples), "samples at 2s plus polling overhead, max gap seconds", round(max(intervals), 2),
          "peak interval CPU cores", round(max(cores), 2), "sampled memory bytes", max(s[2] for s in samples),
          "sampled /tmp KiB", max(s[3] for s in samples), flush=True)


class QualificationStartTests(unittest.TestCase):
    def setUp(self):
        from . import qualification_metrics as metrics

        self.metrics = metrics
        self.cluster = Mock(url="http://127.0.0.1:12345", home=Path("."))
        self.enterContext(patch.object(Path, "read_bytes", return_value=b"synthetic"))
        self.broker = Mock()
        registry = self.broker.registry
        registry.config.refs = ("main", "review")
        registry.client.url = self.cluster.url
        self.rows = [
            dict(ref=ref, sha=sha, id=attempt, admitted=101, status="running", job="branches",
                 url=f"{self.cluster.url}/job/branches/{index}/")
            for index, (ref, sha, attempt) in enumerate((
                ("main", "successor", "a" * 32), ("review", "review", "b" * 32), ("main", "source", "c" * 32)
            ), 1)
        ]
        registry.history.return_value = self.rows[:2]
        self.observer = self.enterContext(patch.object(metrics, "Registry")).return_value
        self.observer.history.return_value = self.rows
        self.watch = self.enterContext(patch.object(metrics, "background_watch"))
        self.clock = self.enterContext(patch.object(metrics, "time"))
        self.enterContext(patch("ci.test_build.time", self.clock))
        self.clock.time.return_value = 100
        self.clock.monotonic.return_value = 0
        self.git = self.enterContext(patch.object(metrics, "git", side_effect=["review", "successor", None, None, None]))
        self.batch = self.enterContext(patch.object(metrics, "measured_batch", return_value=self.rows))
        intervals = [dict(ref=row["ref"], agent=agent, start_ms=start, end_ms=start + 10)
                     for row, agent, start in zip(self.rows, ("agent1", "agent2", "agent1"), (1, 2, 12))]
        self.enterContext(patch.object(metrics, "interval", side_effect=[(item, []) for item in intervals]))
        self.first = f"Started {self.rows[0]['id']} on agent1 at 1000\n"
        self.second = f"Started {self.rows[1]['id']} on agent2 at 1001\n"

    def qualify(self):
        return self.metrics.concurrency(self.cluster, self.broker, BuildTests(), "target", "source")

    def test_running_builds_need_both_attempt_markers_before_third_request(self):
        def console(path):
            self.assertEqual(self.git.call_count, 4)
            if path == "/job/branches/1/consoleText":
                return 200, None, self.first
            self.assertEqual(path, "/job/branches/2/consoleText")
            return 200, None, self.second if self.clock.sleep.called else self.first

        self.cluster.request.side_effect = console
        self.assertIs(self.qualify(), self.rows[2])
        self.clock.sleep.assert_called_once()
        self.assertEqual(self.watch.call_args_list, [call(self.broker.registry), call(self.observer)])
        self.assertEqual(self.git.call_args.args[1:], ("update-ref", "main", "source", "successor"))
        self.batch.assert_called_once()

    def test_missing_start_expires_without_submitting_third_request(self):
        self.cluster.request.return_value = 200, None, self.first
        self.clock.monotonic.side_effect = [0, 0, 89, 91]
        with self.assertRaisesRegex(AssertionError, "agent start"):
            self.qualify()
        self.assertEqual(self.clock.sleep.call_count, 2)
        self.assertEqual(self.git.call_count, 4)
        self.batch.assert_not_called()

    def test_second_marker_after_batch_budget_cannot_release_third_request(self):
        self.cluster.request.side_effect = [(200, None, self.first), (200, None, self.second)]
        self.rows[2]["admitted"] = 1899
        self.clock.time.side_effect = [100, 100, 101, 1899, 1899]
        self.clock.monotonic.side_effect = [0, 0, 2]
        with self.assertRaisesRegex(AssertionError, "agent start"):
            self.qualify()
        self.assertEqual(self.cluster.request.call_count, 2)
        self.assertEqual(self.git.call_count, 4)
        self.batch.assert_not_called()


class QualificationSamplingTests(unittest.TestCase):
    def test_isolation_is_checked_for_each_simultaneous_role(self):
        from . import qualification_metrics as metrics

        checks = BuildTests()
        checks.check_separation = Mock()
        markers = [b"private1", b"private2"]
        apps = {"a": "app1", "b": "app2"}
        browsers = {"a": "browser1", "b": "browser2"}
        nodes = {}
        networks = {}
        for attempt, app in apps.items():
            labels = {"iacockpit.ci.attempt": attempt}
            network = "network-" + attempt
            networks[network] = dict(Internal=True, Labels=labels, Containers={app: {}, "db": {}},
                                     Options={"com.docker.network.bridge.gateway_mode_ipv4": "isolated"})
            for role, identifier in (("app", app), ("browser", browsers[attempt])):
                memory, temporary = metrics.LIMITS[role]
                host = dict(Privileged=False, PortBindings={}, Binds=[], ReadonlyRootfs=True, CapDrop=["ALL"],
                            Memory=memory * 2 ** 30, NanoCpus=2_000_000_000, Tmpfs={"/tmp": f"rw,size={temporary}g"},
                            NetworkMode=network if role == "app" else "container:" + app)
                nodes[identifier] = dict(Id=identifier, State=dict(Running=True), Config=dict(Labels=labels),
                                         Mounts=[], HostConfig=host,
                                         NetworkSettings=dict(Networks={network: dict(NetworkID=network)}))

        def inspect(*args, timeout):
            self.assertEqual(timeout, 5)
            if args[0] == "inspect":
                return json.dumps([nodes[key] for key in args[1:]])
            self.assertEqual(args[:2], ("network", "inspect"))
            return json.dumps([networks[args[2]]])

        observed = set()
        samples = {("a", "app", "app1"): [], ("b", "app", "app2"): []}
        active = {("a", "app"), ("b", "app")}
        with patch.object(metrics, "docker", side_effect=inspect):
            metrics.observe_separation("owner", samples, active, observed, checks, markers)
            self.assertEqual(observed, {"app"})
            samples.update({("a", "browser", "browser1"): [], ("b", "browser", "browser2"): []})
            active.update({("a", "browser"), ("b", "browser")})
            with patch.dict(nodes["browser2"]["HostConfig"], NetworkMode="container:app1"):
                with self.assertRaises(AssertionError):
                    metrics.observe_separation("owner", samples, active, observed, checks, markers)
            self.assertEqual(observed, {"app"})
            with patch.dict(networks["network-b"], Internal=False):
                with self.assertRaises(AssertionError):
                    metrics.check_release_pair(apps, browsers, checks)
            metrics.observe_separation("owner", samples, active, observed, checks, markers)
        self.assertEqual(observed, {"app", "browser"})
        self.assertEqual(checks.check_separation.call_args_list,
                         [call(["app1", "app2"], markers), call(["browser1", "browser2"], markers)])

    def test_batch_requires_all_simultaneous_observations_and_individual_samples(self):
        from . import qualification_metrics as metrics

        checks = BuildTests()
        checks.inspect_sandboxes = Mock(return_value={"a": "runner1", "b": "runner2"})
        checks.check_separation = Mock()
        checks.assert_clean = Mock()
        broker = Mock(owner="owner")
        rows = [dict(id=key, ref=ref, sha=key, result="SUCCESS") for key, ref in
                (("a", "main"), ("b", "review"), ("c", "main"))]
        broker.registry.history.return_value = rows
        starts = {(row["ref"], row["sha"]): time.time() for row in rows}

        def sample(owner, samples):
            self.assertEqual(owner, "owner")
            for index, row in enumerate(rows, 1):
                for role in metrics.LIMITS:
                    samples[row["id"], role, role + str(index)] = [(1, 2, 3, 4), (3, 4, 5, 6)]
            if missing:
                del samples["c", "browser", "browser3"]
            return {("a", "runner"), ("b", "runner")}

        with patch.object(metrics, "sample_resources", side_effect=sample), redirect_stdout(io.StringIO()) as output:
            missing = False
            with self.assertRaisesRegex(AssertionError, "Missing simultaneous isolation"):
                metrics.measured_batch(broker, starts, checks, [b"1", b"2"])
            self.assertIn("crossAccess unavailable", output.getvalue())
            self.assertNotIn("crossAccess 0", output.getvalue())
            checks.assert_clean.assert_called_once_with("owner")

            def observe(owner, samples, active, observed, checks, markers):
                observed.update(set(metrics.LIMITS) - {absent})

            with patch.object(metrics, "observe_separation", side_effect=observe):
                for absent in metrics.LIMITS:
                    with self.subTest(absent=absent), self.assertRaisesRegex(AssertionError, "Missing simultaneous"):
                        metrics.measured_batch(broker, starts, checks, [b"1", b"2"])
                absent = None
                missing = True
                with self.assertRaisesRegex(AssertionError, "Missing samples for browser"):
                    metrics.measured_batch(broker, starts, checks, [b"1", b"2"])
                self.assertNotIn("crossAccess 0", output.getvalue())
                missing = False
                self.assertEqual(metrics.measured_batch(broker, starts, checks, [b"1", b"2"]), rows)
                self.assertIn("crossAccess 0", output.getvalue())


class BuildTests(unittest.TestCase):
    def test_output_disclosure_guard(self):
        output = self.enterContext(redirect_stdout(io.StringIO()))
        cluster = Mock(url="http://local")
        row = dict(url=cluster.url + "/job/main/1/", result="FAILURE", job="main")
        folder = Mock()
        report = Mock()
        folder.rglob.return_value = [report]
        report.read_bytes.return_value = b"{}"
        for status, console in ((403, "Forbidden"), (200, " \n"), (200, "log " + REPORT_MARKER.decode())):
            cluster.request.return_value = status, None, console
            with self.assertRaises(AssertionError) as failure:
                self.check_outputs(cluster, folder, row, (REPORT_MARKER,))
            check_disclosure(str(failure.exception).encode(), (REPORT_MARKER,))
        cluster.request.assert_called_with("/job/main/1/consoleText")
        cluster.request.return_value = 200, None, "Finished: FAILURE"
        report.read_bytes.return_value = REPORT_MARKER
        with self.assertRaisesRegex(AssertionError, "^Private marker disclosed$"):
            self.check_outputs(cluster, folder, row, (REPORT_MARKER,))
        report.read_bytes.return_value = b"{}"
        self.check_outputs(cluster, folder, row, (REPORT_MARKER,))
        check_disclosure(output.getvalue().encode(), (REPORT_MARKER,))

    def report_page(self, cluster, row):
        path = row["url"].removeprefix(cluster.url)
        build = cluster.get(path + "api/json?tree=displayName,artifacts[fileName]")
        check_disclosure(json.dumps(build).encode(), (REPORT_MARKER,))
        self.assertEqual(build["displayName"],
                         f"#{path.split('/')[3]} {row['ref']} {row['sha']} - Admitted {row['id']}")
        overview = cluster.request(path)[2]
        check_disclosure(overview.encode(), (REPORT_MARKER,))
        self.assertIn("Build checks", overview)
        endpoint = path + "build-checks/"
        self.assertIn(cluster.request(endpoint, authenticated=False)[0], (401, 403))
        code, _, page = cluster.request(endpoint)
        self.assertEqual(code, 200)
        check_disclosure(page.encode(), (REPORT_MARKER,))
        self.assertIn(row["id"], page)
        self.assertIn(row["ref"], page)
        self.assertIn(row["sha"], page)
        status, _, console = cluster.request(path + "logText/progressiveHtml?start=0")
        self.assertEqual(status, 200)
        for stage in STAGES:
            self.assertIn(f"id='{stage}'", page)
            if row["result"] == "SUCCESS" or stage == "quick" or (row["result"] == "FAILURE" and stage == "java"):
                self.assertIn(path + "build-checks/#" + stage, console)
        self.assertTrue(build["artifacts"])
        for item in build["artifacts"]:
            artifact = path + "artifact/" + item["fileName"]
            self.assertIn(cluster.request(artifact, authenticated=False)[0], (401, 403))
            code, _, content = cluster.request(artifact)
            self.assertEqual(code, 200)
            check_disclosure(content.encode(), (REPORT_MARKER,))
            self.assertEqual(json.loads(content)["attempt"], row["id"])
        return page

    def test_build_checks_history(self):
        with installation() as (cluster, broker):
            registry = broker.registry
            repo = registry.config.repository
            baseline = witness(repo, "report-green")
            target = git(repo, "commit-tree", TRUST + "^{tree}", "-m", "root")
            sha = git(repo, "commit-tree", baseline + "^{tree}", "-p", target, "-m", "build checks")
            main, review = registry.config.refs

            def finish(admission, expected="SUCCESS"):
                identifier, state = admission
                self.assertEqual(state, "queued")
                row = self.wait_result(registry, identifier)
                self.assertEqual(row["result"], expected)
                self.assert_clean(broker.owner)
                folder = broker.root / identifier
                self.check_outputs(cluster, folder, row, (REPORT_MARKER,))
                verdict = verify_manifest(folder, row)["status"]
                self.assertEqual(verdict, "PASS" if expected == "SUCCESS" else "FAIL")
                return row, self.report_page(cluster, row)

            for ref in (main, review, MASTER):
                git(repo, "update-ref", ref, sha)
            first, page = finish(registry.admit(main, sha))
            self.assertIn("org.jaalon.iacockpit.action.ActionStateTest", page)
            self.assertIn("No comparable reference", page)
            for label in ("Java coverage", "Web coverage"):
                self.assertRegex(page, label + r" [^<]+ = [0-9]")
            other, page = finish(registry.admit(review, sha))
            self.assertIn("No comparable reference", page)
            self.assertEqual(other["job"], first["job"])
            self.assertNotEqual(other["ref"], first["ref"])
            _, page = finish(registry.retry(first["id"]))
            self.assertIn("Reference #1", page)
            self.assertIn("retry of " + first["id"], page)
            with patch.object(registry, "config", dataclasses.replace(registry.config, refs=(main, review, MASTER))):
                master, page = finish(registry.admit(MASTER, sha))
                self.assertIn("No comparable reference", page)
            git(repo, "update-ref", MASTER, target)
            with patch.object(registry, "config", dataclasses.replace(registry.config, target=MASTER)):
                _, page = finish(registry.admit(main, sha))
                self.assertIn("No comparable reference", page)
                self.assertIn("Target SHA " + target, page)
                self.assertIn("fast-forward from package", page)
            broken = witness(repo, "report-red")
            git(repo, "update-ref", main, broken)
            red, _ = finish(registry.admit(main, broken), "FAILURE")
            cluster.compose("stop", "agent1", "agent2")
            page = self.report_page(cluster, red)
            self.assertIn("testTransitionsFromOpen()", page)
            self.assertIn("AssertionFailedError", page)
            self.assertIn("blocked by java", page)
            readers = cluster.readers()
            for job, row in ((BRANCH_JOB, red), (BRANCH_JOB, other), (MASTER_JOB, master)):
                path = row["url"].removeprefix(cluster.url)
                self.assertTrue(path.startswith(f"/job/{job}/"))
                for scope, auth in readers.items():
                    self.assertEqual(cluster.request(f"/job/{scope}/api/json", authorization=auth)[0], 200)
                    for suffix in ("", "build-checks/", f"artifact/{row['id']}-{path.split('/')[3]}-java.json"):
                        status = cluster.request(path + suffix, authorization=auth)[0]
                        if scope == job:
                            self.assertEqual(status, 200)
                        else:
                            self.assertIn(status, (403, 404))
            path = red["url"].removeprefix(cluster.url)
            cluster.inspect_checks(path, red["id"], red["result"], readers[BRANCH_JOB])
            number = int(path.split("/")[3])
            cluster.operator_script(f"""
                def run = jenkins.model.Jenkins.get().getItem('{BRANCH_JOB}').getBuildByNumber({number})
                assert run.result.toString() == 'FAILURE'
                run.deleteArtifacts()
                println('OK expired')
            """)
            code, _, expired = cluster.request(path + "build-checks/", authorization=readers[BRANCH_JOB])
            self.assertEqual(code, 200)
            check_disclosure(expired.encode(), (REPORT_MARKER,))
            self.assertIn("Artifact expired or unavailable. Use ci.evidence", expired)
            self.assertNotIn("Diagnostic JSON", expired)
            self.assertIn("blocked by java", expired)
            self.assertEqual(verify_manifest(broker.root / red["id"], red)["status"], "FAIL")

    def cancel(self, cluster, row):
        # Only the disposable cluster's operator can stop a build.
        password = (cluster.home / "admin.password").read_bytes()
        headers = {"Authorization": "Basic " + base64.b64encode(b"operator:" + password).decode()}
        connection = http.client.HTTPConnection("127.0.0.1", cluster.port, timeout=5)
        try:
            connection.request("GET", "/crumbIssuer/api/json", headers=headers)
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            crumb = json.loads(response.read())
            headers[crumb["crumbRequestField"]] = crumb["crumb"]
            headers["Cookie"] = response.getheader("Set-Cookie", "").split(";")[0]
            connection.request("POST", row["url"].removeprefix(cluster.url) + "stop", headers=headers)
            self.assertIn(connection.getresponse().status, (200, 302, 303))
        finally:
            connection.close()

    def test_cancelled_between_stages(self):
        self.check_cancellation(expire=False)

    def test_cancelled_after_expiry(self):
        self.check_cancellation(expire=True)

    def assert_interrupted(self, folder, row, quick):
        manifest = verify_manifest(folder, row)
        self.assertEqual(row["result"], "ABORTED")
        self.assertEqual(manifest["stages"][0], quick)
        self.assertEqual(quick["status"], "PASS")
        self.assertEqual(manifest["components"], [])
        self.assertFalse((folder / "package.tar").exists())
        for width in (80, 120):
            verdict, text = summary(folder, row, width)
            print("Cancellation summary", width, text, sep="\n", flush=True)
            self.assertEqual(verdict, "BLOCKED")
            self.assertIn("Jenkins ABORTED", text)
            self.assertIn(f"quick PASS {quick['durationMs']} ms verified", text)
            self.assertLessEqual(max(map(len, text.splitlines())), width)
            for stage in manifest["stages"][1:]:
                self.assertIsNone(stage["report"])
                self.assertIn(f"{stage['id']} BLOCKED 0 ms interrupted, retry required", text)
        return manifest

    def check_cancellation(self, *, expire):
        with Cluster(mode="build") as cluster:
            broker = create_broker(cluster)
            registry = broker.registry
            sha = witness(registry.config.repository, "baseline")
            first, _ = registry.admit("refs/heads/main", TRUST)
            ready = Event()
            read, reply = Mailbox.read, Mailbox.reply
            replies = []
            replay = []
            replayed = Event()
            arrived = Event()
            arrivals = []
            start = time.monotonic()

            def receive(mail):
                if replay and mail.agent == replay[0][0]:
                    replayed.set()
                    return replay.pop()[1]
                message = read(mail)
                if message and first not in message and " quick " in message and not arrivals:
                    arrivals.append(time.monotonic())
                    arrived.set()
                return message

            def respond(mail, request, status, duration, *args, **kwargs):
                replies.append((request.attempt, request.stage, status))
                if request.attempt == first:
                    # Hold the first reply so Jenkins cannot submit java before cancellation.
                    ready.set()
                    return
                if request.stage == "quick" and not replayed.is_set():
                    replay.append((mail.agent, read(mail)))
                reply(mail, request, status, duration, *args, **kwargs)

            with patch.object(Mailbox, "read", receive), patch.object(Mailbox, "reply", respond), serving(broker):
                self.assertTrue(ready.wait(150))
                completed = time.monotonic()
                self.assertEqual(replies, [(first, "quick", "PASS")])
                active, = registry.history()
                folder = broker.root / first
                initial = verify_manifest(folder, active)
                agent = initial["agent"]
                quick = initial["stages"][0]
                other = "agent2" if agent == "agent1" else "agent1"
                cluster.compose("stop", other)
                self.cancel(cluster, active)
                cancelled = self.wait_result(registry, first)
                self.assertEqual(cancelled["result"], "ABORTED")
                page = self.report_page(cluster, cancelled)
                self.assertIn("quick - PASS", page)
                self.assertIn("java - BLOCKED", page)
                self.assertIn("build aborted before this stage", page)
                self.assertIn("web - BLOCKED", page)
                self.assertNotIn("INTERRUPTED", page)
                expired = None
                if expire:
                    time.sleep(61)
                    self.assert_clean(broker.owner)
                    expired = self.assert_interrupted(folder, cancelled, quick)
                else:
                    self.assertEqual(verify_manifest(folder, cancelled), initial)
                    for width in (80, 120):
                        self.assertIn("waiting for prerequisite", summary(folder, cancelled, width)[1])
                admitted = time.monotonic()
                self.assertLess(admitted - start, 1800)
                git(registry.config.repository, "update-ref", "refs/heads/main", sha)
                second, state = registry.admit("refs/heads/main", sha)
                self.assertEqual(state, "queued")
                self.assertTrue(arrived.wait(60))
                cluster.compose("start", other)
                print("Following quick", agent, first, second, arrivals[0] - admitted, flush=True)
                finished = self.wait_result(registry, second)
                self.assertEqual(finished["result"], "SUCCESS")
                retry_page = self.report_page(cluster, finished)
                self.assertIn("java - PASS", retry_page)
                self.assertNotIn("INTERRUPTED", retry_page)
                if not expire:
                    self.assertLess(arrivals[0] - completed, 60)
                self.assertLess(arrivals[0] - admitted, 60)
                self.assertTrue(replayed.is_set())
                self.assertEqual(replies[1:], [(second, stage, "PASS") for stage in STAGES])
                self.assertLess(time.monotonic() - (admitted if expire else start), 1800)
                self.assert_clean(broker.owner)
            original = self.assert_interrupted(folder, cancelled, quick)
            if expired is not None:
                self.assertEqual(original, expired)
            successor = verify_manifest(broker.root / second, finished)
            self.assertEqual((original["testedSha"], successor["testedSha"]), (TRUST, sha))
            self.assertEqual((successor["agent"], successor["status"]), (agent, "PASS"))
            self.check_outputs(cluster, folder, cancelled, (second.encode(), sha.encode()))
            self.check_outputs(cluster, broker.root / second, finished, (first.encode(),))
            for _ in range(2):
                broker.recover()
                self.assertEqual(self.assert_interrupted(folder, cancelled, quick), original)
                self.assertEqual(verify_manifest(broker.root / second, finished), successor)
                self.assert_clean(broker.owner)
            if not expire:
                cluster.inspect_checks(cancelled["url"].removeprefix(cluster.url), first, cancelled["result"])
            print("Cancelled between stages", agent, arrivals[0] - admitted, first, TRUST, second, sha,
                  original["stages"], successor["stages"], successor["components"], replies, flush=True)

    def assert_junit(self, folder, *, foundation):
        root = dict(suites=13, tests=99, skipped=0, failures=0, errors=0)
        modules = {":": root}
        if foundation:
            modules[":foundation"] = dict(root, suites=1, tests=1)
        expected = dict(root, modules=modules, flyway=True, suites=14 if foundation else 13,
                        tests=100 if foundation else 99)
        for stage in ("java", "build"):
            suite = json.loads((folder / (stage + ".json")).read_bytes())["junit"]
            print(stage, suite, flush=True)
            self.assertEqual(suite, expected)

    def test_lost_agent(self):
        with installation(timeout=40) as (cluster, broker):
            registry = broker.registry
            identifier, _ = registry.admit("refs/heads/main", TRUST)
            path = broker.root / identifier / "manifest.json"
            deadline = time.monotonic() + 30
            while time.monotonic() < deadline:
                if path.exists() and json.loads(path.read_bytes())["testedSha"]:
                    break
                time.sleep(0.5)
            else:
                self.fail("Build did not start")
            agent = json.loads(path.read_bytes())["agent"]
            cluster.compose("stop", agent)
            time.sleep(6)
            cluster.compose("start", agent)
            cluster.wait_ready()
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline:
                registry.reconcile()
                if registry.history()[0]["result"]:
                    break
                time.sleep(1)
            result = registry.history()[0]["result"]
            self.assertIn(result, ("FAILURE", "ABORTED"))
            record = json.loads(path.read_bytes())
            self.assertEqual(record["status"], "BLOCKED")
            self.assertTrue(all(not stage["report"] for stage in record["stages"][1:]))
            self.assert_clean(broker.owner)
            print("Lost agent", agent, result, record["stages"][0], flush=True)

        with Cluster(mode="build", timeout=360) as cluster:
            broker = create_broker(cluster)
            registry = broker.registry
            sha = witness(registry.config.repository, "baseline")
            run = Sandbox.run
            stopped = Event()

            def lose_agent(session, stage, guard, **options):
                collected = run(session, stage, guard, **options)
                if stage == "package" and collected[0] == "verified":
                    cluster.compose("stop", session.data["agent"])
                    stopped.set()
                return collected

            close = Sandbox.close
            failed = Event()

            def transient_close(session):
                if stopped.is_set() and not failed.is_set():
                    failed.set()
                    raise OSError("Synthetic cleanup failure")
                close(session)

            with (patch.object(Sandbox, "run", lose_agent), patch.object(Sandbox, "close", transient_close),
                  serving(broker)):
                git(registry.config.repository, "update-ref", "refs/heads/main", sha)
                identifier, _ = registry.admit("refs/heads/main", sha)
                folder = broker.root / identifier
                self.assertTrue(stopped.wait(360))
                deadline = time.monotonic() + 60
                while not (folder / "package.json").exists() and time.monotonic() < deadline:
                    time.sleep(0.5)
            row, = registry.history()
            record = verify_manifest(folder, row)
            self.assertEqual([s["status"] for s in record["stages"]], ["PASS"] * 5 + ["BLOCKED"])
            package = record["stages"][-1]
            self.assertGreater(package["durationMs"], 0)
            self.assertIn("unavailable", package["reason"])
            self.assertTrue(failed.is_set())
            self.assertEqual(json.loads((folder / "package.json").read_bytes())["cleanup"], "recovered")
            print("Lost agent at final guard", sha, package["durationMs"], "ms", flush=True)
            cluster.compose("start", record["agent"])
            cluster.wait_ready()
            for _ in range(2):
                broker.recover()
                self.assertEqual(verify_manifest(folder, row), record)
                for width in (80, 120):
                    status, display = summary(folder, row, width)
                    self.assertEqual(status, "BLOCKED")
                    self.assertEqual([line for line in display.splitlines() if line.startswith("package ")],
                                     [f"package BLOCKED {package['durationMs']} ms runner or admission unavailable"])
                    self.assertNotIn("CalledProcessError", display)
                    self.assertNotIn("SYNTHETIC_MARKER", display)
                self.assertEqual(record["components"], [])
                self.assertFalse((folder / "package.tar").exists())
                self.assert_clean(broker.owner)

            with serving(broker):
                parent = self.wait_result(registry, identifier)
                self.assertIn(parent["result"], ("FAILURE", "ABORTED"))
                child, _ = registry.retry(identifier)
                retry = self.wait_result(registry, child)
                self.assertEqual(retry["parent"], identifier)
                self.assertEqual(retry["result"], "SUCCESS")
                target = broker.root / child
                passed = verify_manifest(target, retry)
                self.assertEqual(passed["status"], "PASS")
                self.assertEqual(passed["testedSha"], sha)
                self.assert_junit(target, foundation=False)
                component, = passed["components"]
                archive = target / "package.tar"
                self.assertEqual(component["sha256"], hashlib.sha256(archive.read_bytes()).hexdigest())
                print("Verified retry", child, sha, component, flush=True)
                self.assertEqual(verify_manifest(folder, parent), record)
                self.assert_clean(broker.owner)
            broker.recover()
            self.assertEqual(verify_manifest(target, retry), passed)
            with archive.open("ab") as stream:
                stream.write(b"altered")
            with self.assertRaisesRegex(ValueError, "Archive hash mismatch"):
                broker.recover()
            self.assertTrue(archive.exists())

    def wait_batch(self, registry, expected, timeout):
        start = time.monotonic()
        deadline = start + timeout
        previous = {}
        while True:
            registry.reconcile()
            rows = registry.history()
            current = {row["id"]: row for row in rows if row["id"] in expected}
            self.assertEqual(len({row["id"] for row in rows}), len(rows))
            pending = []
            details = []
            for identifier, (defect, sha) in expected.items():
                row = current.get(identifier)
                state = row["status"] if row else "absent"
                if row and sha is not None:
                    self.assertEqual(row["sha"], sha)
                detail = f"{defect} id={identifier} sha={sha or (row['sha'] if row else 'unknown')} state={state}"
                details.append(detail)
                if previous.get(identifier) != state:
                    print(f"Jenkins +{time.monotonic() - start:.1f}s {detail}", flush=True)
                    previous[identifier] = state
                if not row or state != "finished" or not row["result"]:
                    pending.append(detail)
            now = time.monotonic()
            if not pending and now <= deadline:
                for row in current.values():
                    self.assertLess(row["admitted"] - row["detected"], 60)
                print(f"Batch complete: {len(current)} attempts in {now - start:.1f}s", flush=True)
                return current
            if now < deadline:
                time.sleep(min(2, deadline - now))
                now = time.monotonic()
            if now >= deadline:
                message = f"Jenkins timed out after {now - start:.1f}s: " + ", ".join(pending or details)
                print(message, flush=True)
                self.fail(message)

    def wait_result(self, registry, identifier, *, defect="attempt", sha=None):
        return self.wait_batch(registry, {identifier: (defect, sha)}, 390)[identifier]

    def test_defects(self):
        with installation() as (_, broker):
            registry = broker.registry
            repo = registry.config.repository
            # unittest reports this check separately, even if shutdown or the test failed.
            self.addCleanup(lambda: self.assert_clean(broker.owner))
            reasons = {
                "gateway-red": "gateway failed, consumers unknown",
                "drift": "generated client differs",
                "red": "failed task :test",
                "missing": "missing offline dependency",
                "consumer": "root consumer failed using foundation API",
                "accessor": "root consumer failed using foundation API",
                "foundation": "foundation failed, root is a potential consumer",
                "compile": "root consumer failed, foundation involvement unconfirmed",
                "historical": "mandatory warning",
                "module-disabled": "incomplete Java suite",
                **dict.fromkeys(REPORT_DEFECTS, "incomplete Java suite"),
            }
            cases = {"module-disabled": "java", **dict.fromkeys(REPORT_DEFECTS, "java"),
                     "consumer": "quick", "drift": "contract", "red": "java", "compile": "quick",
                     "warning": "quick", "missing": "quick", "historical": "web",
                     "accessor": "quick", "foundation": "quick", "gateway-red": "quick"}
            # Two waves on two agents. The slowest observed attempt took 181 s
            # including scheduling, so allow four minutes per wave under load.
            expected = {}
            for number, batch in enumerate(batched(cases, 4), 1):
                print(f"Starting defect batch {number}: {', '.join(batch)}", flush=True)
                attempts = {}
                for index, defect in enumerate(batch):
                    sha = TRUST if defect == "historical" else witness(repo, defect)
                    git(registry.config.repository, "update-ref", registry.config.refs[index % 2], sha)
                    identifier, state = registry.admit(registry.config.refs[index % 2], sha)
                    self.assertEqual(state, "queued")
                    self.assertNotIn(identifier, expected)
                    attempts[identifier] = expected[identifier] = (defect, sha)
                self.wait_batch(registry, attempts, 480)
                self.assert_clean(broker.owner)
                print(f"Defect batch {number} clean", flush=True)
            rows = registry.history()
            self.assertEqual(len(expected), 16)
            self.assertEqual(len({sha for _, sha in expected.values()}), len(cases))
            self.assertCountEqual([row["id"] for row in rows], list(expected))
            for row in rows:
                defect, sha = expected[row["id"]]
                self.assertEqual(row["sha"], sha)
                with self.subTest(defect=defect):
                    path = broker.root / row["id"]
                    if defect == "warning":
                        self.assertEqual(row["result"], "SUCCESS")
                        self.assertEqual(verify_manifest(path, row)["status"], "PASS")
                        quick = json.loads((path / "quick.json").read_bytes())
                        self.assertGreater(quick["notices"]["staticWarnings"], 0)
                        continue
                    self.assertEqual(row["result"], "FAILURE")
                    record = verify_manifest(path, row)
                    self.assertEqual(record["testedSha"], row["sha"])
                    stages = record["stages"]
                    failed, = [stage for stage in stages if stage["status"] == "FAIL"]
                    failure = json.loads((path / failed["report"]).read_bytes())
                    self.assertEqual(failure["context"]["attempt"], row["id"])
                    self.assertEqual(failure["context"]["testedSha"], sha)
                    if defect == "drift":
                        expected_command = " ".join(command("contract", record["clientSha256"]))
                        self.assertEqual(failure["command"], expected_command)
                        self.assertEqual(failed["command"], expected_command)
                    print(defect, row["sha"], failed, flush=True)
                    self.assertEqual(failed["id"], cases[defect])
                    if defect == "historical":
                        web = json.loads((path / "web.json").read_bytes())
                        self.assertGreater(web["notices"]["react"], 0)
                    self.assertEqual(failed["reason"], reasons[defect])
                    self.assertGreater(failed["durationMs"], 0)
                    self.assertEqual(record["components"], [])
                    for width in (80, 120):
                        status, display = summary(path, row, width)
                        self.assertEqual(status, "FAIL")
                        self.assertLessEqual(max(map(len, display.splitlines())), width)
                        self.assertIn(f"{failed['id']} FAIL {failed['durationMs']} ms {failed['reason']}",
                                      " ".join(display.split()))
                    if failed["id"] == "quick":
                        report = (path / "quick.json").read_text(encoding="utf-8")
                        if defect == "gateway-red":
                            self.assertEqual(json.loads(report)["failed"], [":gateway:compileJava"])
                        for private in ("Actor", "Gateway.java", "MissingType", "Broken.java", "synthetic diagnostic"):
                            self.assertNotIn(private, report)
                    for stage in stages[stages.index(failed) + 1:]:
                        self.assertEqual((stage["status"], stage["durationMs"], stage["report"]),
                                         ("BLOCKED", 0, None))
                    self.assertFalse((path / "package.tar").exists())

            self.check_skipped_control(broker)

    def check_skipped_control(self, broker):
        registry = broker.registry
        observed = []

        def submit(defect):
            sha = witness(registry.config.repository, defect)
            git(registry.config.repository, "update-ref", registry.config.refs[0], sha)
            attempt, state = registry.admit(registry.config.refs[0], sha)
            self.assertEqual(state, "queued")
            result = self.wait_result(registry, attempt, defect=defect, sha=sha)
            self.assertEqual(result["sha"], sha)
            self.assert_clean(broker.owner)
            path = broker.root / attempt
            manifest = verify_manifest(path, result)
            self.assertEqual(manifest["testedSha"], sha)
            print(defect, attempt, sha, result["result"], manifest["stages"], flush=True)
            return path, result, manifest

        # The archived diagnostic deliberately omits candidate-controlled task names.
        def observe(stage, code, output):
            marker = b"Missing required check: :gateway:checkstyleMain"
            observed.append((stage, any(line.endswith(marker) for line in output.splitlines())))
            return inspect_log(stage, code, output)

        with patch("ci.isolation.inspect_log", new=observe):
            folder, row, record = submit("skipped")
        self.assertEqual(row["result"], "FAILURE")
        self.assertEqual(observed, [("quick", True)])
        self.assertEqual(record["components"], [])
        self.assertEqual({file.name for file in folder.iterdir()}, {"manifest.json", "quick.json"})
        report = json.loads((folder / "quick.json").read_bytes())
        self.assertEqual(report["failed"], [":verifyRunnerStage"])
        quick, *blocked = record["stages"]
        self.assertEqual((quick["status"], quick["reason"]), ("FAIL", "missing required check"))
        self.assertGreater(quick["durationMs"], 0)
        for later in blocked:
            self.assertEqual((later["status"], later["durationMs"], later["report"]), ("BLOCKED", 0, None))
        for width in (80, 120):
            status, text = summary(folder, row, width)
            self.assertEqual(status, "FAIL")
            self.assertLessEqual(max(map(len, text.splitlines())), width)
            self.assertIn(f"quick FAIL {quick['durationMs']} ms missing required check", text)
            self.assertNotIn("missing offline dependency", text)

        def oversized(stage, code, output):
            reason, details = inspect_log(stage, code, output)
            if stage == "quick" and reason == "verified":
                details["checks"] = ["x" * 65536]
            return reason, details

        with patch("ci.isolation.inspect_log", new=oversized):
            folder, row, record = submit("baseline")
        self.assertEqual(row["result"], "FAILURE")
        self.assertEqual(record["components"], [])
        self.assertEqual({file.name for file in folder.iterdir()}, {"manifest.json", "quick.json"})
        quick, *blocked = record["stages"]
        self.assertEqual((quick["status"], quick["reason"]), ("BLOCKED", "report exceeds 64 KiB"))
        for later in blocked:
            self.assertEqual((later["status"], later["durationMs"], later["report"]), ("BLOCKED", 0, None))
        for width in (80, 120):
            status, text = summary(folder, row, width)
            self.assertEqual(status, "BLOCKED")
            self.assertLessEqual(max(map(len, text.splitlines())), width)
            self.assertIn(f"quick BLOCKED {quick['durationMs']} ms report exceeds 64 KiB", text)

        self.check_quick_diagnostics(submit)
        _, row, record = submit("gateway-green")
        self.assertEqual(row["result"], "SUCCESS")
        self.assertEqual(record["status"], "PASS")

    def check_quick_diagnostics(self, submit):
        for defect, reason in (("react", "mandatory warning"), ("failed-task", "failed task :test")):
            with self.subTest(defect=defect):
                folder, row, record = submit(defect)
                self.assertEqual(row["result"], "FAILURE")
                self.assertEqual(record["components"], [])
                self.assertEqual({file.name for file in folder.iterdir()}, {"manifest.json", "quick.json"})
                report = (folder / "quick.json").read_text(encoding="utf-8")
                for private in ("Actor", "Gateway.java", "MissingType", "Broken.java", "synthetic diagnostic",
                                "not wrapped in act", "> Task :test FAILED"):
                    self.assertNotIn(private, report)
                details = json.loads(report)
                self.assertEqual(details["exitCode"], 0)
                self.assertEqual(details["failed"], [":test"] if defect == "failed-task" else [])
                self.assertEqual(details["notices"]["react"] > 0, defect == "react")
                quick, *blocked = record["stages"]
                self.assertEqual((quick["status"], quick["reason"]), ("FAIL", reason))
                self.assertGreater(quick["durationMs"], 0)
                for later in blocked:
                    self.assertEqual((later["status"], later["durationMs"], later["report"]), ("BLOCKED", 0, None))
                for width in (80, 120):
                    status, display = summary(folder, row, width)
                    self.assertEqual(status, "FAIL")
                    self.assertLessEqual(max(map(len, display.splitlines())), width)
                    self.assertIn(f"quick FAIL {quick['durationMs']} ms {reason}", display)

    def inspect_sandboxes(self, owner):
        selector = "label=" + owned(owner)
        containers = docker("ps", "-q", "--filter", selector).splitlines()
        self.assertLessEqual(len(containers), 4)
        if len(containers) != 4:
            return {}
        topology = {}
        runners = {}
        for node in json.loads(docker("inspect", *containers)):
            attempt = node["Config"]["Labels"]["iacockpit.ci.attempt"]
            network, = node["NetworkSettings"]["Networks"]
            topology.setdefault(attempt, set()).add(network)
            config = node["HostConfig"]
            self.assertFalse(config["Privileged"] or config["PortBindings"] or config["Binds"])
            self.assertTrue(config["ReadonlyRootfs"])
            self.assertEqual(config["CapDrop"], ["ALL"])
            self.assertTrue(all(m["Type"] == "tmpfs" for m in node["Mounts"]))
            self.assertIn(node["Config"]["User"], ("1000:1000", "999:999"))
            if node["Config"]["User"] == "1000:1000":
                self.assertEqual(config["NanoCpus"], 4_000_000_000)
                self.assertEqual(config["Memory"], 8 * 1024 ** 3)
                self.assertEqual(set(config["Tmpfs"]), {"/tmp"})
                self.assertIn("size=10g", config["Tmpfs"]["/tmp"].split(","))
                self.assertFalse(any(value.startswith(("JENKINS_", "DOCKER_HOST="))
                                     for value in node["Config"]["Env"]))
                self.assertNotIn(attempt, runners)
                runners[attempt] = node["Id"]
            print(attempt, network, config["Memory"], config["NanoCpus"], config["PidsLimit"],
                  config["Tmpfs"], flush=True)
        self.assertEqual(len(topology), 2)
        self.assertEqual(len(set.union(*topology.values())), 2)
        for networks in topology.values():
            network, = networks
            net, = json.loads(docker("network", "inspect", network))
            self.assertTrue(net["Internal"])
            self.assertEqual(net["Options"]["com.docker.network.bridge.gateway_mode_ipv4"], "isolated")
            self.assertEqual(len(net["Containers"]), 2)
        self.assertEqual(set(runners), set(topology))
        return runners

    @staticmethod
    def check_separation(runners, markers):
        # Send values over stdin only. Create both files before checking either namespace.
        for index, runner in enumerate(runners):
            docker("exec", "-i", runner, "sh", "-ec",
                   'umask 077; set -C; cat > "/tmp/private-$1"', "write", str(index), data=markers[index])
        probe = """
            test "$(cat "/tmp/private-$1")" = "$(cat)"
            test ! -e "/tmp/private-$2"
            for path in /run/connection /opt/key1 /opt/key2 /var/run/docker.sock /run/docker.sock; do
                test ! -e "$path"
            done
            awk '$2 == "00000000" {exit 1}' /proc/net/route
        """
        for index, runner in enumerate(runners):
            docker("exec", "-i", runner, "sh", "-ec", probe, "check", str(index), str(1 - index),
                   data=markers[index])

    def check_outputs(self, cluster, folder, row, markers):
        path = row["url"].removeprefix(cluster.url)
        status, _, console = cluster.request(path + "consoleText")
        self.assertEqual(status, 200)
        self.assertTrue(bool(console.strip()))
        check_disclosure(console.encode(), markers)
        reports = list(folder.rglob("*.json"))
        for report in reports:
            check_disclosure(report.read_bytes(), markers)
        if row["result"] == "SUCCESS":
            self.assertTrue({folder / (name + ".json") for name in (*STAGES, "manifest")} <= set(reports))
        print(row["job"], len(reports), "JSON files and Jenkins console checked", flush=True)

    def assert_clean(self, owner):
        remaining = {}
        for kind in ("container", "network"):
            options = ["-a"] if kind == "container" else []
            resources = docker(kind, "ls", "-q", *options, "--filter", "label=" + owned(owner))
            if resources:
                remaining[kind] = len(resources.splitlines())
        self.assertFalse(remaining, f"Owned resources remain: {remaining}")

    def wait(self, cluster, registry, broker, sha):
        runners = {}
        samples = {}
        markers = (secrets.token_hex().encode(), secrets.token_hex().encode())
        self.assertTrue(markers[0] != markers[1])
        deadline = time.monotonic() + 600
        while time.monotonic() < deadline:
            registry.reconcile()
            rows = registry.history()
            if not samples and broker.owner:
                runners = self.inspect_sandboxes(broker.owner)
                if runners:
                    self.assertEqual(set(runners), {row["id"] for row in rows})
                    self.check_separation(list(runners.values()), markers)
                    samples = {attempt: [] for attempt in runners}
            for attempt, runner in list(runners.items()):
                sample = sample_runner(runner)
                if sample is None:
                    del runners[attempt]
                else:
                    samples[attempt].append(sample)
            if all(row["result"] for row in rows):
                for row in rows:
                    self.check_outputs(cluster, broker.root / row["id"], row, markers)
                    print(row["job"], row["result"], row["admitted"] - row["detected"], flush=True)
                break
            time.sleep(2)
        else:
            self.fail("Jenkins build timed out")
        self.assertEqual(len(samples), 2)
        for attempt, readings in samples.items():
            report_peaks(attempt, readings)
        self.assert_clean(broker.owner)
        records = []
        for row in rows:
            folder = broker.root / row["id"]
            self.assertEqual(row["result"], "SUCCESS")
            record = verify_manifest(folder, row)
            self.assertEqual(record["status"], "PASS")
            self.assertEqual(record["testedSha"], sha)
            self.assertEqual(record["version"], 3)
            for stage in record["stages"]:
                report = json.loads((folder / stage["report"]).read_bytes())
                self.assertEqual(report["context"]["build"], record["build"])
                self.assertEqual(report["context"]["tools"], record["tools"])
                self.assertEqual(report["context"]["clientSha256"], record["clientSha256"])
                expected = " ".join(command(stage["id"], record["clientSha256"]))
                self.assertEqual(report["command"], expected)
                self.assertEqual(stage["command"], expected)
                self.assertEqual(report["criterion"], stage["criterion"])
            self.assertLess(row["admitted"] - row["detected"], 60)
            self.assertEqual(len(record["components"]), 1)
            for entry in record["components"] + record["stages"]:
                path = folder / (entry.get("path") or entry["report"])
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), entry["sha256"])
            for width in (80, 120):
                status, text = summary(folder, row, width)
                self.assertEqual(status, "PASS")
                self.assertLessEqual(max(map(len, text.splitlines())), width)
            self.assert_junit(folder, foundation=True)
            print(json.dumps(record), flush=True)
            records.append(record)
        self.assertEqual(records[0]["sourceSha256"], records[1]["sourceSha256"])
        self.assertEqual(records[0]["clientSha256"], records[1]["clientSha256"])

    def wait_admissions(self, registry, starts):
        while time.time() - max(starts.values()) < 1800:
            rows = registry.history()
            if len(rows) >= len(starts) and all(row["admitted"] for row in rows):
                self.assertCountEqual([(row["ref"], row["sha"]) for row in rows], starts.keys())
                for row in rows:
                    delay = row["admitted"] - starts[row["ref"], row["sha"]]
                    self.assertGreaterEqual(delay, 0)
                    print(row["id"], "admission delay (ms)", round(delay * 1000), flush=True)
                return rows
            time.sleep(0.2)
        self.fail("Missing admissions before the probe timeout")

    def targeted_interval(self, cluster, broker, row, target, source):
        self.assertEqual(row["result"], "SUCCESS")
        self.assertEqual(row["target_sha"], target)
        path = row["url"].removeprefix(cluster.url)
        status, _, console = cluster.request(path + "consoleText")
        self.assertEqual(status, 200)
        folder = broker.root / row["id"]
        start = time.monotonic()
        manifest = verify_manifest(folder, row)
        print(row["id"], "verification (ms)", round((time.monotonic() - start) * 1000), flush=True)
        self.assertEqual(manifest["status"], "PASS")
        self.assert_junit(folder, foundation=True)
        expected = [(stage, "PASS") for stage in STAGES]
        if row["sha"] == source:
            expected += [("combined-" + stage, "PASS") for stage in STAGES]
            self.assertEqual(manifest["mode"], "merge")
            self.assertEqual(manifest["parents"], [target, source])
            self.assert_junit(folder / "combined", foundation=True)
            original = json.loads((folder / "manifest.json").read_bytes())
            self.assertNotEqual(original["sourceSha256"], manifest["sourceSha256"])
        else:
            expected[-1] = ("package", "REUSED")
            self.assertEqual(manifest["mode"], "fast-forward")
            self.assertFalse((folder / "combined").exists())
        self.assertEqual(re.findall(r"^([a-z-]+) ([A-Z]+) \d+ms\s*$", console, re.MULTILINE), expected)
        agent = manifest["agent"]
        begin, = re.findall(rf"Started {row['id']} on {agent} at (\d+)", console)
        end, = re.findall(rf"Completed {row['id']} at (\d+)", console)
        duration = cluster.get(path + "api/json?tree=duration")["duration"]
        self.assertTrue(0 < duration <= 1800000)
        return dict(job=row["job"], ref=row["ref"], agent=agent, start_ms=int(begin), end_ms=int(end), duration_ms=duration)

    def test_targeted_builds_after_observer_restart(self):
        with Cluster(mode="build") as cluster:
            broker = create_broker(cluster, target="refs/heads/master")
            config = broker.registry.config
            repo = config.repository
            target, source, review, successor = targeted_revisions(repo)
            git(repo, "update-ref", config.target, target)
            main, branch = config.refs
            starts = {}
            with serving(broker):
                self.addCleanup(lambda: self.assert_clean(broker.owner))
                for ref, sha in ((main, source), (branch, review)):
                    starts[ref, sha] = time.time()
                    git(repo, "update-ref", ref, sha)
                with background_watch(broker.registry):
                    self.wait_admissions(broker.registry, starts)
                registry = Registry(config)
                with background_watch(registry):
                    starts[branch, successor] = time.time()
                    git(repo, "update-ref", branch, successor, review)
                    rows = self.wait_admissions(registry, starts)
                expected = {row["id"]: (row["job"], row["sha"]) for row in rows}
                finished = self.wait_batch(registry, expected, 1800)
            intervals = [self.targeted_interval(cluster, broker, row, target, source) for row in finished.values()]
            print("Targeted Jenkins intervals", intervals, flush=True)
            self.assertEqual(peak(intervals), 2)

    def test_isolated_builds(self):
        with installation() as (cluster, broker):
            registry = broker.registry
            repo = registry.config.repository
            sha = witness(repo, "module-green")
            for branch in ("main", "review"):
                git(repo, "update-ref", "refs/heads/" + branch, sha)
                self.assertEqual(registry.admit("refs/heads/" + branch, sha)[1], "queued")
            git(repo, "update-ref", "-d", "refs/heads/main")
            git(repo, "update-ref", "refs/heads/review", TRUST, sha)
            web_results = []

            def observe(stage, code, output):
                if stage == "web":
                    paths = (b"tests/warning.test.tsx", b"tests/warning/.test.tsx")
                    web_results.append(all(path in output for path in paths))
                return inspect_log(stage, code, output)

            with patch("ci.isolation.inspect_log", new=observe):
                self.wait(cluster, registry, broker, sha)
            self.assertEqual(web_results, [True, True])


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.elapsed = 0
        clock = self.enterContext(patch("ci.test_build.time"))
        clock.monotonic.side_effect = lambda: self.elapsed
        clock.sleep.side_effect = self.advance
        self.registry = Mock()
        self.previous = dict(id="old", sha="old-sha", status="finished", result="FAILURE")
        self.active = dict(id="a", sha="revision", status="running", result=None, url="private")
        self.finished = dict(self.active, status="finished", result="FAILURE", detected=0, admitted=1)

    def advance(self, seconds):
        self.elapsed += seconds
        self.assertLessEqual(self.elapsed, 480)

    def test_partial_history_then_finished(self):
        self.registry.history.side_effect = [
            [self.previous], [self.previous, self.active], [self.previous, self.finished]
        ]
        rows = BuildTests().wait_batch(self.registry, {"a": ("red", "revision")}, 5)
        self.assertEqual(rows, {"a": self.finished})
        self.assertEqual(self.registry.reconcile.call_count, 3)
        self.assertEqual(self.elapsed, 4)

    def test_missing_and_running_at_deadline(self):
        self.registry.history.return_value = [self.previous, self.active]
        attempts = {"a": ("red", "revision"), "b": ("drift", "other")}
        with self.assertRaises(AssertionError) as raised:
            BuildTests().wait_batch(self.registry, attempts, 5)
        self.assertEqual(self.elapsed, 5)
        self.assertIn("red id=a sha=revision state=running", str(raised.exception))
        self.assertIn("drift id=b sha=other state=absent", str(raised.exception))
        self.assertNotIn("private", str(raised.exception))

    def test_single_attempt_timeout(self):
        self.registry.history.return_value = [self.previous]
        with self.assertRaisesRegex(AssertionError, "390.0s: skipped id=a sha=revision state=absent"):
            BuildTests().wait_result(self.registry, "a", defect="skipped", sha="revision")
        self.assertEqual(self.elapsed, 390)

    def test_wrong_sha_or_duplicate_id(self):
        for rows in ([dict(self.finished, sha="other")], [self.finished, self.finished]):
            with self.subTest(count=len(rows)), self.assertRaises(AssertionError):
                self.registry.history.return_value = rows
                BuildTests().wait_batch(self.registry, {"a": ("red", "revision")}, 5)

    def test_timeout_checks_owner_after_shutdown_and_keeps_both_failures(self):
        broker = Mock(registry=self.registry, owner="owner")
        self.registry.config.refs = ("main", "review")
        self.registry.admit.side_effect = [(key, "queued") for key in "abcd"]
        self.registry.history.return_value = [self.active]
        stack = self.enterContext(patch("ci.test_build.installation"))
        stack.return_value.__enter__.return_value = (None, broker)
        self.enterContext(patch("ci.test_build.witness", return_value="revision"))
        self.enterContext(patch("ci.test_build.git"))
        probe = self.enterContext(patch("ci.test_build.docker"))

        def inspect(*_args):
            stack.return_value.__exit__.assert_called_once()
            return "remaining"

        probe.side_effect = inspect
        result = BuildTests("test_defects").run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 2)
        self.assertIn("480.0s: module-disabled id=a sha=revision state=running", result.failures[0][1])
        self.assertIn("Owned resources remain", result.failures[1][1])
        label = "label=" + owned(broker.owner)
        self.assertEqual(probe.call_args_list, [
            call("container", "ls", "-q", "-a", "--filter", label),
            call("network", "ls", "-q", "--filter", label),
        ])
