"""Regression tests for the trusted broker."""

import hashlib
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from . import evidence as evidence_cli, promotion, review
from .broker import Broker, Lane, Mailbox, Request
from .client import parameters
from .evidence import (REPLACE_TIMEOUT, Evidence, inspect_log, read_json, summary, verify_manifest,
                       record_stage, verify_package, verdict, write_json)
from .measure import fixture, git
from .registry import Registry
from .runner.prepare import TRUST
from .runner.probe import STAGES, command
from .snapshot import candidate, snapshot, validate_path
from .source import Config
from .test_python_checks import proof
from .test_observations import simulate_observations
from .test_runner import browser_proof

CLIENT = "d" * 64
SOURCE = dict(mode="source", tree="e" * 40, sourceSha256="f" * 64)


def copy_fixture(repo, revision=TRUST):
    entries = subprocess.check_output(["git", "ls-tree", "-r", "-t", revision], timeout=10)
    root = subprocess.check_output(["git", "rev-parse", revision + "^{tree}"], timeout=10).strip()
    ids = {line.split(b" ", 2)[2].split(b"\t")[0] for line in entries.splitlines()}
    pack = subprocess.check_output(["git", "pack-objects", "--stdout"], timeout=30,
                                   input=b"\n".join([revision.encode(), root, *ids]) + b"\n")
    subprocess.run(["git", "index-pack", "--stdin"], cwd=repo, input=pack,
                   check=True, stdout=subprocess.DEVNULL, timeout=30)
    (repo / ".git/shallow").write_text(revision + "\n", encoding="ascii")
    git(repo, "update-ref", "refs/heads/main", revision)


class SourceTests(unittest.TestCase):
    def test_exact_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            repo, _ = fixture(Path(folder))
            copy_fixture(repo)
            first = snapshot(repo, TRUST)
            (repo / "untracked").touch()
            git(repo, "update-ref", "-d", "refs/heads/main")
            self.assertEqual(hashlib.sha256(first).digest(), hashlib.sha256(snapshot(repo, TRUST)).digest())
            with tarfile.open(fileobj=io.BytesIO(first)) as files:
                self.assertNotIn("untracked", files.getnames())
                self.assertIn("gradlew", files.getnames())

    def test_invalid_paths(self):
        for name in ("../path", ".GIT/file", "a//b", "A", "sub/./file", "a:b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_path(name, {"a"})


    def test_links_and_submodules_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            repo, _ = fixture(Path(folder))
            copy_fixture(repo)
            for mode in ("120000", "160000"):
                sha = TRUST if mode == "160000" else git(repo, "rev-parse", TRUST + ":gradlew")
                git(repo, "update-index", "--add", "--cacheinfo", mode + "," + sha + ",unsafe")
                revision = git(repo, "commit-tree", git(repo, "write-tree"), "-m", "invalid entry")
                with self.subTest(mode=mode), self.assertRaises(ValueError):
                    snapshot(repo, revision)


def check_disclosure(content, markers):
    if any(marker in content for marker in markers):
        raise AssertionError("Private marker disclosed")


class EvidenceTests(unittest.TestCase):
    def test_replace_deadline(self):
        for failures in (2, 100):
            with self.subTest(failures=failures), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "manifest.json"
                write_json(path, "initial")
                elapsed = 0
                attempts = 0
                replace = Path.replace

                def refuse(source, destination):
                    nonlocal attempts
                    self.assertLess(elapsed, REPLACE_TIMEOUT)
                    self.assertEqual(read_json(path), "initial")
                    self.assertEqual(read_json(source), "prepared")
                    attempts += 1
                    if attempts <= failures:
                        error = PermissionError("locked")
                        error.winerror = 5
                        raise error
                    return replace(source, destination)

                def advance(delay):
                    nonlocal elapsed
                    self.assertGreater(delay, 0)
                    self.assertLessEqual(delay, 0.02)
                    elapsed += delay

                with patch("ci.evidence.time") as clock, patch.object(Path, "replace", refuse):
                    clock.monotonic.side_effect = lambda: elapsed
                    clock.sleep.side_effect = advance
                    if failures == 2:
                        digest = write_json(path, "prepared")
                        self.assertEqual(attempts, 3)
                        self.assertEqual(read_json(path, digest), "prepared")
                    else:
                        with self.assertRaises(PermissionError):
                            write_json(path, "prepared")
                        self.assertAlmostEqual(elapsed, REPLACE_TIMEOUT)
                        self.assertEqual(read_json(path), "initial")
                self.assertEqual(list(path.parent.iterdir()), [path])
                write_json(path, "blocked")
                self.assertEqual(read_json(path), "blocked")

    @unittest.skipUnless(os.name == "nt", "Windows sharing semantics")
    def test_windows_reader(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            write_json(path, "initial")
            with path.open("rb") as reader:
                def release(delay):
                    if not reader.closed:
                        self.assertEqual(json.load(reader), "initial")
                        reader.close()
                    time.sleep(delay)

                # The first real sharing refusal synchronously releases the reader.
                started = time.monotonic()
                with patch("ci.evidence.time", wraps=time) as clock:
                    clock.sleep.side_effect = release
                    digest = write_json(path, "prepared")
                    clock.sleep.assert_called()
                self.assertLess(time.monotonic() - started, REPLACE_TIMEOUT)
            self.assertEqual(read_json(path), "prepared")
            self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())
            with path.open("rb") as reader:
                with self.assertRaises(PermissionError) as refusal:
                    write_json(path, "locked")
                self.assertIn(refusal.exception.winerror, (5, 32, 33))
                self.assertEqual(json.load(reader), "prepared")
            self.assertEqual(list(path.parent.iterdir()), [path])
            write_json(path, "blocked")
            self.assertEqual(read_json(path), "blocked")

    def test_exclusive_collision(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            pending = path.with_suffix(".json.pending")
            write_json(path, "initial")
            pending.write_bytes(b"other writer")
            with self.assertRaises(FileExistsError):
                write_json(path, "prepared")
            self.assertEqual(read_json(path), "initial")
            self.assertEqual(pending.read_bytes(), b"other writer")
            pending.unlink()
            write_json(path, "blocked")
            self.assertEqual(read_json(path), "blocked")

    def test_failed_write_or_close(self):
        for failure in ("write", "short write", "close"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "manifest.json"
                write_json(path, "initial")
                pending = path.with_suffix(".json.pending")
                stream = pending.open("xb")

                def write(data):
                    if failure == "close":
                        return stream.write(data)
                    written = stream.write(data[:2])
                    if failure == "write":
                        raise OSError("write")
                    return written

                def close(*_):
                    stream.close()
                    if failure == "close":
                        raise OSError("close")

                with patch.object(Path, "open") as opened:
                    opened.return_value.__enter__.return_value = Mock(write=write)
                    opened.return_value.__exit__.side_effect = close
                    with self.assertRaisesRegex(OSError, "Incomplete JSON write" if failure == "short write" else failure):
                        write_json(path, "prepared")
                    opened.assert_called_once_with("xb")
                self.assertFalse(pending.exists())
                self.assertEqual(read_json(path), "initial")
                write_json(path, "blocked")
                self.assertEqual(read_json(path), "blocked")

    def test_cleanup_error_preserves_first_refusal(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            write_json(path, "initial")
            with patch.object(Path, "replace", side_effect=PermissionError("denied")) as replace, \
                    patch.object(Path, "unlink", side_effect=OSError("private marker")), \
                    self.assertRaises(PermissionError) as refusal:
                write_json(path, "prepared")
            replace.assert_called_once()
            self.assertEqual(refusal.exception.__notes__, ["Temporary file cleanup failed: OSError"])
            self.assertEqual(read_json(path), "initial")

    def test_json_byte_boundary(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "report.json"
            for size in (65535, 65536, 65537):
                with self.subTest(size=size):
                    value = {"fact": "\u00e9"}
                    base = (json.dumps(value, indent=2) + "\n").encode()
                    value["fact"] += "x" * (size - len(base))
                    if size > 65536:
                        previous = path.read_bytes()
                        with self.assertRaisesRegex(ValueError, "report exceeds 64 KiB"):
                            write_json(path, value)
                        self.assertEqual(path.read_bytes(), previous)
                        self.assertEqual(list(path.parent.iterdir()), [path])
                    else:
                        digest = write_json(path, value)
                        self.assertEqual(path.stat().st_size, size)
                        self.assertEqual(read_json(path, digest), value)

    def test_web_counter_spacing(self):
        normal = inspect_log("web", 0, b"Tests 42 passed (42)")
        padded = inspect_log("web", 0, b"private marker\nTests" + b" " * 70001 + b"42 passed (42)")
        self.assertEqual(normal[1]["checks"], ["Tests 42 passed"])
        self.assertEqual(len(json.dumps(padded)), len(json.dumps(normal)))
        self.assertEqual(padded, normal)
        for output in (b"Tests 100000 passed (100000)", b"testMigrationApplied() " * 16 + b"Tests 1 passed (1)"):
            self.assertEqual(inspect_log("web", 0, output)[0], "missing evidence")

    def test_private_markers(self):
        markers = (b"first-private-value", b"second-private-value")
        check_disclosure(b'{"status":"PASS"}', markers)
        for marker in markers:
            with self.assertRaisesRegex(AssertionError, "^Private marker disclosed$"):
                check_disclosure(b'{"message":"' + marker + b'"}', markers)

    def test_all_steps_required(self):
        stages = [dict(id=stage, status="PASS") for stage in STAGES]
        self.assertEqual(verdict(stages), "PASS")
        self.assertEqual(verdict(stages[:-1]), "BLOCKED")
        for value in ("SKIPPED", "FAIL", "UNKNOWN", "BLOCKED"):
            stages[1]["status"] = value
            self.assertNotEqual(verdict(stages), "PASS")

    def test_diagnostics(self):
        for stage in STAGES:
            self.assertEqual(inspect_log(stage, 0, b"")[0], "missing evidence")
        self.assertEqual(inspect_log("quick", 0, b"warning: synthetic")[0], "missing evidence")
        log = (b"> Task :verifyRunnerStage\nBUILD SUCCESSFUL in 1s\n> Task :verifyModules\n"
               b"> tsc --noEmit\n> eslint . --report-unused-disable-directives\n"
               b"Example.java:1: warning: synthetic\n[WARN] synthetic\n")
        reason, details = inspect_log("quick", 0, log)
        self.assertEqual(reason, "verified")
        self.assertEqual(details["notices"]["staticWarnings"], 2)
        self.assertNotEqual(inspect_log("quick", 1, log)[0], "verified")
        message = b"> Task :compileJava FAILED\nActorProvider\nsynthetic-token"
        reason, details = inspect_log("quick", 1, message)
        self.assertIn("root consumer", reason)
        self.assertNotIn("synthetic-token", json.dumps(details))
        self.assertEqual(details["failed"], [":compileJava"])
        cases = (
            (":compileJava", "error: Actor.id()", "root consumer failed using foundation API"),
            (":compileJava", "Broken.java:1: error: cannot find symbol\n"
             '    bad("Actor.id()");\n    ^\n  symbol: method bad(String)\n  location: class Broken',
             "root consumer failed, foundation involvement unconfirmed"),
            (":compileJava", "Broken.java:1: error: cannot find symbol\n"
             "    other.missing(); // Actor.id()\n         ^\n  symbol: method missing()\n  location: class Broken",
             "root consumer failed, foundation involvement unconfirmed"),
            (":compileJava", "Broken.java:1: error: cannot find symbol\n"
             "    other.missing(); // Example.java:1: error: Actor.id()\n"
             "         ^\n  symbol: method missing()\n  location: class Broken",
             "root consumer failed, foundation involvement unconfirmed"),
            (":foundation:compileJava", "ActorProvider.java:3: error: invalid",
             "foundation failed, root is a potential consumer"),
            (":compileJava", "Broken.java:1: error: invalid",
             "root consumer failed, foundation involvement unconfirmed"),
            (":compileJava", "ActorProvider.java:1: error: invalid",
             "root consumer failed, foundation involvement unconfirmed"),
            (":test", "ActorProvider.java", "failed task :test"),
        )
        for task, diagnostic, expected in cases:
            with self.subTest(task=task, diagnostic=diagnostic):
                log = f"> Task {task} FAILED\n{diagnostic}\nsynthetic-token"
                reason, details = inspect_log("quick", 1, log.encode())
                self.assertEqual(reason, expected)
                self.assertEqual(details["failed"], [task])
                for private in ("Actor", "Broken", "synthetic-token"):
                    self.assertNotIn(private, json.dumps([reason, details]))

    def test_missing_check_uses_explicit_gradle_failure(self):
        message = b"Execution failed for task ':verifyRunnerStage'"
        failure = message + b" (registered in initialization script '/opt/verify.gradle').\n"
        missing = b"> Missing required check: :gateway:checkstyleMain\n"
        for output in (failure, message + b".\n", b"> Task :verifyRunnerStage FAILED\n" + failure,
                       b"> Task :verifyRunnerStage\n" + failure):
            with self.subTest(output=output):
                reason, details = inspect_log("quick", 1, output + missing)
                self.assertEqual(reason, "missing required check")
                self.assertEqual(details["exitCode"], 1)
                self.assertEqual(details["tasks"], [":verifyRunnerStage"])
                self.assertEqual(details["failed"], [":verifyRunnerStage"])
                self.assertNotIn("/opt/", json.dumps(details))

        for stage, code, output, expected in (
            ("quick", 1, missing, "missing required check"),
            ("quick", 1, b"example: " + failure + missing, "missing required check"),
            ("quick", 1, failure.replace(b":verify", b":private:verify") + missing, "missing required check"),
            ("quick", 1, failure, "command failed"),
            ("java", 1, failure + missing, "missing required check"),
            ("quick", 0, failure + missing, "missing evidence"),
        ):
            with self.subTest(stage=stage, code=code, output=output):
                reason, details = inspect_log(stage, code, output)
                self.assertEqual(reason, expected)
                self.assertEqual(details["failed"], [])
                self.assertEqual(details["tasks"], [])
                self.assertNotIn("private", json.dumps(details))

    def test_additional_module_failures(self):
        for module, expected in (("gateway", "gateway failed, consumers unknown"),
                                 ("foundation", "foundation failed, root is a potential consumer")):
            with self.subTest(module=module):
                task = f":{module}:compileJava"
                reason, details = inspect_log("quick", 1, f"> Task {task} FAILED".encode())
                self.assertEqual(details["tasks"], [task])
                self.assertEqual(details["failed"], [task])
                self.assertEqual(reason, expected)

        log = b"> Task :gateway:compileJava\n> Task :private:secret:compileTestJava FAILED\nerror: Actor.id()"
        reason, details = inspect_log("quick", 1, log)
        self.assertEqual(len(details["failed"]), 1)
        task = details["failed"][0]
        digest = hashlib.sha256(b":private:secret").hexdigest()[:16]
        self.assertEqual(task, f":module-{digest}:compileTestJava")
        self.assertEqual(reason, task.split(":")[1] + " failed, consumers unknown")
        for private in ("private", "secret", "Actor", "root", "foundation"):
            self.assertNotIn(private, json.dumps([reason, details]))
        reason, details = inspect_log("quick", 1, log + b"\n> Task :gateway:compileJava FAILED")
        self.assertEqual(reason, "multiple failed tasks, cause unconfirmed")
        self.assertCountEqual(details["failed"], [task, ":gateway:compileJava"])

    def test_many_modules_preserve_late_failures(self):
        log = b"".join(f"> Task :private-{index}:compileJava\n".encode() for index in range(2000))
        reason, details = inspect_log("quick", 1, log + b"> Task :gateway:compileTestJava FAILED")
        self.assertEqual(reason, "gateway failed, consumers unknown")
        self.assertIn(":gateway:compileTestJava", details["tasks"])
        self.assertEqual(details["failed"], [":gateway:compileTestJava"])
        self.assertLess(len(json.dumps(details, indent=2)), 65536)

    def test_vitest_result_paths(self):
        for name in ("ordinary", "warning", "warn", "@team/warning", "a+b/warn", "warn+case", "warning/"):
            for colored in (False, True):
                with self.subTest(name=name, colored=colored):
                    path = f"tests/{name}.test.tsx"
                    validate_path(path, set())
                    if colored:
                        path = f"\x1b[32m{path}\x1b[39m"
                    for result in (f"PASS {path}", f" ✓ {path} (1 test) 12ms"):
                        count = "\nTests 1 passed (1)"
                        output = (result + count).encode()
                        self.assertEqual(inspect_log("web", 0, output)[0], "verified")
                        diagnostic = (result + " Warning: synthetic" + count).encode()
                        self.assertEqual(inspect_log("web", 0, diagnostic)[0], "mandatory warning")

    def test_vitest_path_does_not_hide_failures(self):
        result = b"PASS tests/warning.test.tsx"
        count = b"\nTests 1 passed (1)"
        for diagnostic in (b" Warning: synthetic", b"\nnot wrapped in act", b" [warn]", b"\nWARN"):
            with self.subTest(diagnostic=diagnostic):
                self.assertEqual(inspect_log("web", 0, result + diagnostic + count)[0], "mandatory warning")
        self.assertEqual(inspect_log("web", 1, result + count)[0], "command failed")
        self.assertEqual(inspect_log("web", 0, result)[0], "missing evidence")
        self.assertEqual(inspect_log("web", 0, result + count + b" | 1 skipped")[0], "incomplete web suite")

    def test_incomplete_vitest_count(self):
        for result in (b"PASS tests/ordinary.test.tsx", b"PASS tests/warning.test.tsx",
                       b"PASS tests/warning/.test.tsx"):
            with self.subTest(result=result):
                output = result + b"\nTests 1 passed (2)"
                self.assertEqual(inspect_log("web", 0, output)[0], "incomplete web suite")

    def test_web_warnings_block_passing_tests(self):
        for diagnostic in (b"Warning: An update to ProjectList inside a test was not wrapped in act(...).",
                           b"  Warning: synthetic web diagnostic"):
            with self.subTest(diagnostic=diagnostic):
                output = diagnostic + b"\nTests  1 passed (1)\n"
                self.assertEqual(inspect_log("web", 0, output)[0], "mandatory warning")

    def test_tar_integrity_and_links(self):
        for link in (False, True):
            stream = io.BytesIO()
            with tarfile.open(fileobj=stream, mode="w") as archive:
                entry = tarfile.TarInfo("quarkus-app/quarkus-run.jar")
                if link:
                    entry.type = b"2"  # POSIX symbolic link
                    entry.linkname = "/outside"
                else:
                    entry.size = 1
                archive.addfile(entry, io.BytesIO(b"x"))
            data = stream.getvalue()
            digest = hashlib.sha256(data).hexdigest()
            log = digest.encode() + b"  /tmp/package.tar\nShutdown thread\n"
            if not link:
                self.assertEqual(verify_package(data, log), digest)
            else:
                with self.assertRaises(ValueError):
                    verify_package(data, log)
            for invalid in (b"", log + log, b"0" * 64 + log[64:]):
                with self.assertRaises(ValueError):
                    verify_package(data, invalid)


class QualificationTests(unittest.TestCase):
    def test_boundary_pair_follows_revision_layout(self):
        from .qualify_probe import boundary_pair

        with tempfile.TemporaryDirectory() as folder:
            repo, _ = fixture(Path(folder))
            for prefix in ("", "workspace/"):
                with self.subTest(prefix=prefix):
                    project = prefix + "src/main/java/org/jaalon/iacockpit/project/"
                    route = project + "ProjectResource.java"
                    helper = project + "ProbeContext.java"
                    (repo / project).mkdir(parents=True)
                    (repo / route).write_bytes(b"public class ProjectResource {}\n")
                    git(repo, "read-tree", "--empty")
                    git(repo, "add", route)
                    revision = git(repo, "commit-tree", git(repo, "write-tree"), "-m", "fixture")
                    target, source = boundary_pair(repo, revision, "gateway")
                    self.assertIn("javax.sql.DataSource lookup()", git(repo, "show", target + ":" + helper))
                    self.assertIn("Object lookup()", git(repo, "show", source + ":" + helper))
                    self.assertIn("return ProbeContext.lookup();", git(repo, "show", source + ":" + route))

    def test_concurrent_probe_returns_the_combined_row_after_review(self):
        from . import qualify_probe as probe

        row = dict(id="a" * 32, result="SUCCESS")
        config = Mock()
        config.read_bytes.return_value = b"{}"
        with (patch.object(probe, "Cluster"), patch.object(probe, "fixture", return_value=(Mock(), config)),
              patch.object(probe, "copy_fixture"), patch.object(probe, "Config"),
              patch.object(probe, "Registry") as registry, patch.object(probe, "Broker"),
              patch.object(probe, "serving"), patch.object(probe, "git"),
              patch.object(probe, "compatible_pair", return_value=("f" * 40, "a" * 40)),
              patch.object(probe, "concurrency", return_value=row), patch.object(probe, "review_window") as review,
              patch.dict(os.environ, CI_BROWSER_IMAGE="test"), redirect_stdout(io.StringIO())):
            self.assertIs(probe.probe("1" * 40, 1, concurrent=True, review_seconds=12), row)
            review.assert_called_once_with(registry.return_value, row, 12)

    def test_review_is_explicit_bounded_and_never_approves(self):
        from .qualify_probe import probe, review_window

        with patch("ci.qualify_probe.Cluster") as cluster:
            for value in (-1, 1801, True):
                with self.assertRaisesRegex(ValueError, "Review"):
                    probe("1" * 40, 1, review_seconds=value)
            with self.assertRaisesRegex(ValueError, "Review"):
                probe("1" * 40, 1, negative=True, review_seconds=30)
            cluster.assert_not_called()
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        registry = Mock()
        registry.config.state = home / "admissions.sqlite3"
        row = dict(id="a" * 32, result="SUCCESS")
        with (patch("ci.qualify_probe.time") as clock, patch("ci.promotion.decision") as decision,
              redirect_stdout(io.StringIO()) as output):
            review_window(registry, row, 0)
            clock.monotonic.assert_not_called()
            self.assertEqual(output.getvalue(), "")
            clock.monotonic.side_effect = [10, 10, 11, 12]
            review_window(registry, row, 2)
            self.assertEqual(clock.sleep.call_count, 2)
            self.assertIn(str(home), output.getvalue())
            self.assertIn(row["id"], output.getvalue())
            self.assertEqual(list(home.iterdir()), [])
            (home / "end-review").touch()
            clock.monotonic.side_effect = [13]
            review_window(registry, row, 1800)
            self.assertEqual(clock.sleep.call_count, 2)
            decision.assert_not_called()

    def test_concurrency_sampling_stops_on_resource_saturation(self):
        from . import qualification_metrics as metrics

        attempt = "b" * 32
        identifier = "a" * 64
        samples = {}
        for role, memory, temporary in (("runner", 8, 10), ("app", 5, 8), ("browser", 3, 2)):
            listing = f"{identifier} iacockpit027-test-{role} {attempt}"
            with (self.subTest(role=role), patch.object(metrics, "docker", return_value=listing),
                  patch.object(metrics, "sample_runner") as sample):
                sample.return_value = (1, 2, 3, 4)
                self.assertEqual(metrics.sample_resources("owner", samples), {(attempt, role)})
                for ram, disk in ((memory * 2 ** 30, 0), (0, temporary * 2 ** 20)):
                    sample.return_value = (1, 2, ram, disk)
                    with self.assertRaisesRegex(ValueError, "Resource saturation"):
                        metrics.sample_resources("owner", samples)
                self.assertEqual(samples[attempt, role, identifier], [(1, 2, 3, 4)])


class QualificationBatchTests(unittest.TestCase):
    target = "f" * 40
    source = "a" * 40

    def setUp(self):
        from . import qualification_metrics as metrics
        from .test_build import BuildTests

        self.metrics = metrics
        self.checks = BuildTests()
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for item in ("admin.password", "adapter.token"):
            (home / item).write_bytes(b"SYNTHETIC_MARKER")
        self.cluster = Mock(home=home, url="http://127.0.0.1:18080")
        self.broker = Mock(root=home, browser=browser_proof(b"x")["image"])
        registry = self.broker.registry
        registry.config = Config(home, ("refs/heads/main", "refs/heads/review"), home / "state")
        registry.client.url = self.cluster.url
        self.rows = []
        self.builds = {}
        self.logs = {}
        self.cluster.request.side_effect = lambda path: (200, None, self.logs[path.split("consoleText")[0]])
        registry.client.query.side_effect = lambda path: self.builds[path.split("api/json")[0]]
        registry.history.return_value = self.rows

    def add_build(self, index, fail=False, *, agent=None):
        from .snapshot import merge_sha

        ref = "refs/heads/review" if index == 1 else "refs/heads/main"
        job = "iacockpit-branches"
        if agent is None:
            agent = "agent2" if index == 1 else "agent1"
        number = (3, 2, 1)[index]
        attempt = "abc"[index] * 32
        path = f"/job/{job}/{number}/"
        row = dict(id=attempt, sha=attempt[:1] * 40, repo="iacockpit", parent=None, job=job,
                   ref=ref, target_ref="refs/heads/master", target_sha=self.target,
                   pipeline="027", detected=100.1, admitted=100.2, url=self.cluster.url + path,
                   status="finished", result="FAILURE" if fail else "SUCCESS")
        self.rows.append(row)
        begin = 101000 if index else 110000
        self.logs[path] = f"Started {attempt} on {agent} at {begin}\n"
        if not fail:
            self.logs[path] += f"Completed {attempt} at {begin + 8000}\n"
        for combined in ([False] if index else [False, True]):
            record = Evidence(self.broker.root / attempt, row, agent, number, "sha256:" + "d" * 64,
                              combined=combined)
            record.data.update(SOURCE, testedSha=row["sha"], clientSha256=CLIENT)
            if combined:
                record.data.update(mode="merge", parents=[self.target, self.source],
                                   testedSha=merge_sha(SOURCE["tree"], self.target, self.source))
            elif index:
                record.data["mode"] = "fast-forward"
            for name in STAGES:
                payload = attempt.encode() if name == "package" else None
                details = dict(exitCode=0, failed=[], notices=dict(react=0), checks=["Tests 1 passed"])
                if name == "quick":
                    details["python"] = proof()
                if name == "java":
                    details["junit"] = dict(flyway=True, tests=1, suites=1, skipped=0, errors=0, failures=0)
                if payload and (combined or index):
                    ui = details["browser"] = browser_proof(payload)
                    if fail:
                        ui.update(exitCode=1, private="PRIVATE_LOG")
                        ui["results"].update(status="failed")
                        ui["results"]["cases"][-1].update(status="failed", assertion="toBeFocused", saveFocus="body")
                        record.record(name, "FAIL", 600, "package browser checks failed", details)
                        continue
                record.record(name, "PASS", 600, "verified", details, package=payload)
        digest = evidence_cli.manifest_hash(record.path)
        action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(row).items()])
        self.builds[path] = dict(number=number, building=False, result=row["result"], duration=10000,
                                 timestamp=begin - 500,
                                 actions=[action], description=f"027 qualified {attempt} {digest}" if not fail else "")

    def run_batch(self, expected_error=None, sampling_error=None):
        metrics = self.metrics
        registry = self.broker.registry
        registry.history.side_effect = iter(([row for row in self.rows if row["sha"] != self.source],
                                             self.rows, self.rows))
        with (patch.object(metrics, "Registry", return_value=registry), patch.object(metrics, "background_watch") as watch,
              patch.object(metrics, "git", side_effect=["b" * 40, "c" * 40, None, None, None]),
              patch.object(metrics, "time", time=Mock(return_value=100), monotonic=time.monotonic) as clock,
              patch("ci.test_build.time", clock),
              patch.object(metrics, "wait_agent_starts"),
              patch.object(metrics, "measured_batch", return_value=self.rows, side_effect=sampling_error),
              redirect_stdout(io.StringIO()) as output):
            def execute():
                return metrics.concurrency(self.cluster, self.broker, self.checks, self.target, self.source)

            if expected_error:
                error = KeyboardInterrupt if isinstance(sampling_error, KeyboardInterrupt) else AssertionError
                with self.assertRaisesRegex(error, expected_error):
                    execute()
            else:
                source, = [row for row in self.rows if row["sha"] == self.source]
                self.assertIs(execute(), source)
            self.assertEqual(watch.call_count, 2)
        text = output.getvalue()
        self.assertNotIn("SYNTHETIC_MARKER", text)
        self.assertNotIn("PRIVATE_LOG", text)
        self.assertEqual(text.count("Qualification attempt"), 3)
        return text

    def test_browser_failure_keeps_all_three_receipts_in_either_order(self):
        self.add_build(0, fail=True)
        self.add_build(1)
        self.add_build(2)
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                if reverse:
                    self.rows.reverse()
                text = self.run_batch("package browser checks failed")
                self.assertEqual(text.count("Attempt PASS"), 2)
                self.assertEqual(text.count("Attempt REJECTED"), 1)
                self.assertIn("combined package FAIL 600 ms package browser checks failed", text)
                self.assertIn("toBeFocused body", text)
                self.assertIn("traceSha256 " + "a" * 64, text)
                self.assertIn("endMs unavailable", text)
                self.assertEqual(text.count("jenkinsMs 10000"), 3)
                self.assertNotIn("maxPerBranch 1 maxTotal 2", text)

    def healthy(self):
        for index in range(3):
            self.add_build(index)

    def test_late_acknowledgement_preserves_agent_occupancy(self):
        self.healthy()
        self.rows[1]["admitted"] = 101.2
        with patch.object(self.metrics, "peak", wraps=self.metrics.peak) as peak:
            text = self.run_batch()
        peak.assert_called_once()
        intervals, = peak.call_args.args
        self.assertEqual(len(intervals), 3)
        self.assertIn(dict(job="iacockpit-branches", ref="refs/heads/review", agent="agent2", start_ms=101000, end_ms=109000,
                           duration_ms=10000), intervals)
        self.assertEqual(text.count("Attempt PASS"), 3)
        self.assertIn("maxPerBranch 1 maxTotal 2", text)
        self.assertIn("jenkinsTimestampMs 100500 queueMs unavailable (build started before admission acknowledgement)",
                      text)
        self.assertIn("agent agent2 startMs 101000 queueToAgentMs unavailable "
                      "(agent started before admission acknowledgement)", text)
        self.assertNotRegex(text, r"queue(?:ToAgent)?Ms (-|0\b)")

    def test_late_acknowledgement_does_not_excuse_invalid_markers(self):
        self.healthy()
        self.rows[1]["admitted"] = 101.2
        path = "/job/iacockpit-branches/2/"
        log = self.logs[path]
        for marker in log.splitlines():
            with self.subTest(marker=marker), patch.dict(self.logs, {path: marker}):
                self.run_batch("endMs unavailable")
        for end in (100999, 101000, 1901000):
            with self.subTest(end=end), patch.dict(self.logs, {path: log.replace("109000", str(end))}):
                self.run_batch("invalid agent occupancy")

    def test_distinct_branches_cannot_share_an_agent_concurrently(self):
        self.add_build(0)
        self.add_build(1, agent="agent1")
        self.add_build(2)
        self.run_batch("invalid agent occupancy")

    def test_distinct_agents_cannot_share_a_branch_concurrently(self):
        self.add_build(0, agent="agent2")
        self.add_build(1)
        self.add_build(2)
        path = "/job/iacockpit-branches/1/"
        self.logs[path] = self.logs[path].replace("109000", "110001")
        self.run_batch("invalid agent occupancy")

    def test_healthy_receipts_and_budgets(self):
        self.healthy()
        build = self.builds["/job/iacockpit-branches/3/"]
        build["duration"] = promotion.BUDGET
        text = self.run_batch()
        self.assertIn("maxPerBranch 1 maxTotal 2", text)
        self.assertEqual(text.count("Attempt PASS"), 3)
        self.assertIn("cumulativeMs 7200", text)
        self.assertIn("jenkinsMs 1800000", text)
        self.assertEqual(text.count("detectionMs 100 admissionMs 200 detectionToAdmissionMs 100"), 3)
        self.assertIn("queueToAgentMs 9800", text)
        self.assertIn("queueMs 9300", text)
        self.assertEqual(text.count("collectionMs"), 3)
        with patch.dict(build, duration=promotion.BUDGET + 1):
            self.assertEqual(self.run_batch().count("Attempt PASS"), 3)
        with patch.dict(build, duration=7199):
            self.run_batch("cumulative budget")
        after_restart, = [row for row in self.rows if row["sha"] == self.source]
        with patch.dict(after_restart, detected=160, admitted=161):
            self.assertIn("detectionMs 60000", self.run_batch())
        with patch.dict(after_restart, detected=160):
            self.run_batch("inconsistent detection")

    def test_missing_or_changed_archive_does_not_hide_other_receipts(self):
        self.healthy()
        selected = self.broker.root / self.rows[0]["id"] / "combined"
        report = selected / "package.json"
        original = report.read_bytes()
        report.unlink()
        self.assertEqual(self.run_batch("Archive details unavailable").count("Attempt PASS"), 2)
        report.write_bytes(original)
        data = read_json(report)
        data["browser"]["results"]["cases"][0]["id"] = "PRIVATE_LOG"
        write_json(report, data)
        self.run_batch("Archive details unavailable")
        report.write_bytes(original)
        package = selected / "package.tar"
        kept = package.read_bytes()
        package.write_bytes((self.broker.root / self.rows[1]["id"] / "package.tar").read_bytes())
        self.run_batch("Archive details unavailable")
        package.write_bytes(kept)
        self.run_batch()
        for width in (80, 120):
            status, display = summary(selected.parent, self.rows[0], width)
            self.assertEqual(status, "PASS")
            self.assertLessEqual(max(map(len, display.splitlines())), width)

    def test_interrupted_sampling_and_replayed_receipt(self):
        self.healthy()
        text = self.run_batch("sampling", InterruptedError("PRIVATE_LOG"))
        self.assertEqual(text.count("Attempt PASS"), 3)
        self.assertNotIn("maxPerBranch 1 maxTotal 2", text)
        self.run_batch("Qualification interrupted", KeyboardInterrupt())
        first = self.builds["/job/iacockpit-branches/1/"]
        second = self.builds["/job/iacockpit-branches/3/"]
        with patch.dict(second, description=first["description"]):
            self.run_batch("receipt")
        with patch.dict(second, actions=first["actions"]):
            self.run_batch("mismatched terminal build")
        path = "/job/iacockpit-branches/3/"
        original = self.logs[path]
        with patch.dict(self.logs, {path: original.replace("110000", "108999")}):
            self.run_batch("invalid agent occupancy")
        with patch.dict(self.logs, {path: original.splitlines()[0]}):
            self.run_batch("endMs unavailable")
        with patch.dict(self.logs, {path: original + "SYNTHETIC_MARKER"}):
            self.run_batch("Disclosure check failed")


class CombinedTests(unittest.TestCase):
    def test_qualification_redacts_source_failure(self):
        self.admit()
        self.check_qualification_failure("source")

    def test_qualification_redacts_combined_failure(self):
        self.commit("right", "-1")
        self.admit()
        self.finish_source()
        self.check_qualification_failure("combined")

    def check_qualification_failure(self, phase):
        from .qualify_probe import print_reports

        result = ("SYNTHETIC_MARKER", dict(exitCode=1, log="SYNTHETIC_MARKER"), None)
        with (patch("ci.isolation.Sandbox.run", return_value=result),
              redirect_stdout(io.StringIO()) as console):
            self.assertEqual(self.step("combined-quick" if phase == "combined" else "quick"), "FAIL")
        self.assertNotIn("SYNTHETIC_MARKER", console.getvalue())
        self.assertIn("unrecognized reason", console.getvalue())
        manifest = verify_manifest(self.folder, self.row)
        self.assertEqual(manifest["phase"], phase)
        selected = self.folder / "combined" if phase == "combined" else self.folder
        duration = manifest["stages"][0]["durationMs"]
        with redirect_stdout(io.StringIO()) as output:
            print_reports(selected, manifest)
        self.assertEqual(output.getvalue(), f"{phase} quick FAIL {duration} ms unrecognized reason\n")
        write_json(selected / "quick.json", dict(log="SYNTHETIC_MARKER"))
        with redirect_stdout(io.StringIO()) as output, self.assertRaisesRegex(ValueError, "hash"):
            print_reports(selected, manifest)
        self.assertEqual(output.getvalue(), "")

    def test_untrusted_reasons_are_not_displayed(self):
        self.commit("right", "-1")
        self.admit()
        evidence = Evidence(self.folder, self.row, "agent1", 42, self.broker.image)

        def verify(current):
            current.stages[1]["reason"] = "SYNTHETIC_MARKER"
            self.assertFalse(current.stages[-1]["report"])
            current.stages[-1]["reason"] = "runner or admission unavailable: CalledProcessError SYNTHETIC_MARKER"
            current.save()
            for width in (80, 120):
                status, display = summary(self.folder, self.row, width)
                self.assertEqual(status, "BLOCKED")
                self.assertNotIn("SYNTHETIC_MARKER", display)
                self.assertNotIn("CalledProcessError", display)
                self.assertIn("package BLOCKED 0 ms runner or admission unavailable", display.splitlines())
                self.assertIn("unrecognized reason", display)

        verify(evidence)
        evidence.data.update(testedSha=self.source, clientSha256=CLIENT, **SOURCE)
        for stage in STAGES:
            facts = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0), checks=["Tests 1 passed"],
                         junit=dict(flyway=True, tests=1, suites=1, skipped=0, failures=0, errors=0))
            evidence.record(stage, "PASS", 1, "verified", facts, package=b"source" if stage == "package" else None)
        combined = Evidence(self.folder, self.row, "agent1", 42, self.broker.image, combined=True)
        verify(combined)
        combined.record("quick", "BLOCKED", 25, "runner or admission unavailable: SYNTHETIC_MARKER", {})
        for width in (80, 120):
            status, display = summary(self.folder, self.row, width)
            self.assertEqual(status, "BLOCKED")
            self.assertNotIn("SYNTHETIC_MARKER", display)
            self.assertIn("quick BLOCKED 25 ms runner or admission unavailable", display.splitlines())

    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.repo, path = fixture(Path(root))
        self.target = "refs/heads/master"
        path.write_text(json.dumps(dict(json.loads(path.read_bytes()), target=self.target)))
        self.registry = Registry(Config.read(path))
        self.registry.client.submit = Mock(return_value=("queued", None))
        self.registry.reconcile = Mock()
        self.enterContext(patch("ci.broker.cleanup"))
        self.enterContext(patch("ci.isolation.cleanup"))
        self.enterContext(patch("ci.isolation.check_collision"))
        self.enterContext(patch("ci.isolation.docker", return_value=CLIENT))
        self.broker = Broker(self.registry, "ci027-test", "sha256:" + "a" * 64)
        self.broker.recover()
        self.lane = Lane(self.broker, "agent1")
        self.lane.mail.container = "e" * 64
        # These assertions count qualification receipts separately from optional diagnostics.
        self.lane.mail.publish = Mock()
        self.enterContext(patch("ci.broker.report.collect", return_value={}))
        self.publish = self.enterContext(patch("ci.broker.docker"))
        self.lane.mail.reply = Mock()
        self.stop = Mock()
        self.stop.is_set.return_value = False
        self.commit("left", "0")
        self.base = self.commit("right", "0")
        self.source = self.commit("left", "2")
        git(self.repo, "switch", "-c", "master", self.base)

    def commit(self, name, value):
        (self.repo / name).write_text(value)
        git(self.repo, "add", name)
        git(self.repo, "commit", "-m", "fixture")
        return git(self.repo, "rev-parse", "HEAD")

    @staticmethod
    def compatible(archive):
        with tarfile.open(fileobj=io.BytesIO(archive)) as files:
            return sum(int(files.extractfile(name).read()) for name in ("left", "right")) <= 2

    def admit(self):
        registry = self.registry
        git(self.repo, "update-ref", "refs/heads/main", self.source)
        attempt, _ = registry.admit("refs/heads/main", self.source)
        registry.record(registry.history()[-1], "running", registry.client.url + "/job/iacockpit-branches/42/")
        self.row = registry.history()[-1]
        self.folder = self.broker.root / attempt
        self.action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(self.row).items()])
        self.archives = []

        def capture(_name, _labels, archive, _guard):
            self.archives.append(archive)
            return proof()

        def check(stage, _guard, *, on_started=None):
            if not self.compatible(self.archives[-1]):
                return "command failed", dict(exitCode=1), None
            facts = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0), checks=["Tests 1 passed"],
                         junit=dict(flyway=True, tests=1, suites=1, skipped=0, failures=0, errors=0))
            return "verified", facts, b"package" if stage == "package" else None

        self.enterContext(patch("ci.isolation.run_python", side_effect=capture))
        self.enterContext(patch("ci.isolation.Sandbox.run", side_effect=check))

    def step(self, step):
        key = f"027 agent1 iacockpit-branches 42 {self.row['id']} {step}"
        message = f"{key} {int(time.time())}"
        self.lane.mail.read = Mock(return_value=message)
        self.registry.client.query = Mock(return_value=dict(building=True, result=None, number=42,
                                          description=key + " " + self.source, timestamp=time.time() * 1000,
                                          actions=[self.action]))
        request = Request.parse("agent1", message)
        self.lane.handle(request, self.stop)
        return self.lane.mail.reply.call_args.args[1]

    def finish_source(self):
        with self.assertRaises((ValueError, FileNotFoundError)):
            self.step("combined-quick")
        for stage in STAGES:
            self.assertEqual(self.step(stage), "PASS")
        self.publish.assert_not_called()
        self.assertEqual(summary(self.folder, dict(self.row, result="SUCCESS"), 80)[0], "BLOCKED")

    def assert_reference(self, step, status, receipt):
        self.publish.assert_called_once()
        args, kwargs = self.publish.call_args
        self.assertEqual(args[:5], ("exec", "-i", "-u", "0", self.lane.mail.container))
        self.assertIn("/run/iacockpit-receipt", args[-1])
        self.assertEqual(kwargs["data"], f"{self.row['id']}-42-{step} {status} {receipt}\n".encode())

    def test_fast_forward_reuses_source(self):
        self.admit()
        for stage in STAGES:
            self.assertEqual(self.step(stage), "REUSED" if stage == "package" else "PASS")
        manifest = verify_manifest(self.folder, self.row)
        self.assertEqual((manifest["testedSha"], manifest["targetSha"]), (self.source, self.base))
        self.assertEqual(manifest["mode"], "fast-forward")
        self.assertEqual(manifest["status"], "PASS")
        self.assertEqual(self.lane.mail.reply.call_args.args[3], "build-only")
        self.assert_reference("package", "REUSED", "build-only")
        self.assertIn("Build only", summary(self.folder, dict(self.row, result="SUCCESS"), 80)[1])
        with self.assertRaises(ValueError):
            self.step("combined-quick")
        self.assertEqual(len(self.archives), 1)

    def check_terminal_package(self, combined, proof):
        self.broker.browser = "sha256:" + "c" * 64
        if combined:
            self.commit("right", "-1")
        self.admit()
        if combined:
            self.finish_source()
            self.assertEqual(len(self.lane.mail.reply.call_args.args), 3)
        prefix = "combined-" if combined else ""
        for stage in STAGES[:-1]:
            self.assertEqual(self.step(prefix + stage), "PASS")
        if proof:
            self.lane.session.run.side_effect = None
            self.lane.session.run.return_value = ("verified", dict(browser=proof, notices=dict(react=0),
                                                                 exitCode=0, failed=[]), b"package")
        with patch("ci.broker.time", wraps=time) as clock:
            clock.monotonic.side_effect = [1, 2, 3]
            return self.step(prefix + "package")

    def test_missing_browser_proof_blocks_reused_package(self):
        self.assertEqual(self.check_terminal_package(False, None), "FAIL")

    def test_missing_browser_proof_blocks_combined_package(self):
        self.assertEqual(self.check_terminal_package(True, None), "FAIL")

    def test_reused_receipt_matches_source_manifest(self):
        self.assertEqual(self.check_terminal_package(False, browser_proof(b"package")), "REUSED")
        self.assertEqual(self.lane.mail.reply.call_args.args[3], evidence_cli.manifest_hash(self.folder))
        self.assert_reference("package", "REUSED", evidence_cli.manifest_hash(self.folder))
        self.assert_unconfirmed_qualification()

    def test_combined_receipt_matches_final_manifest(self):
        self.assertEqual(self.check_terminal_package(True, browser_proof(b"package")), "PASS")
        self.assertEqual(self.lane.mail.reply.call_args.args[3], evidence_cli.manifest_hash(self.folder / "combined"))
        self.assert_reference("combined-package", "PASS", evidence_cli.manifest_hash(self.folder / "combined"))
        self.assert_unconfirmed_qualification()

    def assert_unconfirmed_qualification(self):
        for width in (80, 120):
            status, display = summary(self.folder, dict(self.row, result="FAILURE"), width)
            self.assertEqual(status, "BLOCKED")
            self.assertIn("Jenkins did not confirm qualification", display)
            self.assertNotIn("Build only", display)

    def test_reference_failure_prevents_terminal_reply(self):
        self.publish.side_effect = OSError("Reference unavailable")
        with self.assertRaisesRegex(OSError, "Reference unavailable"):
            self.check_terminal_package(False, browser_proof(b"package"))
        self.assertEqual(self.lane.mail.reply.call_count, len(STAGES) - 1)

    def test_substituted_browser_proof_blocks_receipt(self):
        self.assertEqual(self.check_terminal_package(False, browser_proof(b"private-marker")), "FAIL")
        self.assertEqual(self.lane.mail.reply.call_args.kwargs, {"reason": "check-failed"})
        status, display = summary(self.folder, dict(self.row, result="FAILURE"), 80)
        self.assertEqual(status, "FAIL")
        self.assertIn("package browser checks failed", display)
        self.assertNotIn("private-marker", display)

    def test_substituted_manifest_blocks_receipt_publication(self):
        with patch("ci.broker.manifest_hash", return_value="f" * 64), self.assertRaises(ValueError):
            self.check_terminal_package(False, browser_proof(b"package"))
        self.assertEqual(self.lane.mail.reply.call_count, len(STAGES) - 1)
        self.publish.assert_not_called()

    def test_conflict_blocks_without_disclosing_content(self):
        self.commit("left", "private marker")
        self.admit()
        self.finish_source()
        self.assertEqual(self.step("combined-quick"), "BLOCKED")
        self.broker.recover()
        manifest = verify_manifest(self.folder, self.row)
        self.assertEqual(manifest["status"], "BLOCKED")
        self.assertEqual(manifest["stages"][0]["reason"], "merge conflict")
        self.assertEqual(self.lane.mail.reply.call_args.kwargs, {"reason": "merge-conflict"})
        self.assertIsNone(manifest["testedSha"])
        self.assertEqual(len(self.archives), 1)
        for file in self.folder.rglob("*.json"):
            self.assertNotIn(b"private marker", file.read_bytes())

    def check_interrupted_combined_creation(self, *, pending):
        self.commit("right", "-1")
        self.admit()
        self.finish_source()
        original = {file: file.read_bytes() for file in self.folder.iterdir()}
        combined = self.folder / "combined"
        combined.mkdir()
        temporary = combined / "manifest.json.pending"
        if pending:
            temporary.write_bytes(b'{"status":"PASS"')
        self.broker.recover()
        manifest = verify_manifest(self.folder, self.row)
        self.assertEqual((manifest["phase"], manifest["status"]), ("combined", "BLOCKED"))
        self.assertIsNone(manifest["testedSha"])
        self.assertTrue(all("interrupted" in stage["reason"] for stage in manifest["stages"]))
        self.assertFalse(temporary.exists())
        self.assertEqual(summary(self.folder, dict(self.row, result="SUCCESS"), 80)[0], "BLOCKED")
        self.broker.recover()
        self.assertEqual(verify_manifest(self.folder, self.row), manifest)
        self.assertEqual({file: file.read_bytes() for file in original}, original)

    def test_interrupted_after_combined_directory_creation(self):
        self.check_interrupted_combined_creation(pending=False)

    def test_interrupted_during_initial_combined_manifest_write(self):
        self.check_interrupted_combined_creation(pending=True)

    def test_recovery_rejects_linked_pending_or_unexpected_combined_contents(self):
        self.commit("right", "-1")
        self.admit()
        self.finish_source()
        combined = self.folder / "combined"
        combined.mkdir()
        original = self.folder.parent / "outside"
        content = b"private"
        original.write_bytes(content)
        temporary = combined / "manifest.json.pending"
        temporary.hardlink_to(original)
        with self.assertRaises(ValueError):
            self.broker.recover()
        self.assertTrue(temporary.samefile(original))
        temporary.unlink()
        (combined / "quick.json").touch()
        with self.assertRaises(ValueError):
            self.broker.recover()
        self.assertEqual(original.read_bytes(), content)
        self.assertFalse((combined / "manifest.json").exists())

    def test_interrupted_initial_source(self):
        self.admit()
        self.folder.mkdir()
        pending = self.folder / "manifest.json.pending"
        pending.write_bytes(b'{"agent":"agent2","private marker"')
        for _ in range(2):
            self.broker.recover()
            self.assertFalse(pending.exists())
            data = verify_manifest(self.folder, self.row)
            self.assertEqual((data["phase"], data["status"], data["build"]), ("source", "BLOCKED", 42))
            self.assertIsNone(data["agent"])
            self.assertIsNone(data["tools"]["image"])
            self.assertIsNone(data["testedSha"])
            self.assertNotIn("private marker", json.dumps(data))

    def test_initial_source_requires_a_known_admission_and_no_other_content(self):
        self.admit()
        self.folder.mkdir()
        manifest = self.folder / "manifest.json"
        pending = self.folder / "manifest.json.pending"
        outside = self.folder.parent / "outside"
        outside.write_bytes(b"private marker")
        pending.hardlink_to(outside)
        with self.assertRaises(ValueError):
            self.broker.recover()
        self.assertTrue(pending.samefile(outside))
        pending.unlink()
        pending.write_bytes(b"{")
        for field, value in (("id", "b" * 32), ("repo", "other"), ("ref", "refs/heads/review"),
                             ("pipeline", "026"), ("status", "queued"), ("job", "review"),
                             ("url", None), ("url", self.registry.client.url + "/job/iacockpit-branches/0/"),
                             ("url", "http://127.0.0.1:1/job/iacockpit-branches/42/"), ("sha", "invalid"),
                             ("parent", self.row["id"]), ("parent", "invalid"),
                             ("target_ref", "refs/heads/a..b"), ("target_sha", "")):
            with self.subTest(field=field), patch.object(self.registry, "history",
                                                        return_value=[dict(self.row, **{field: value})]):
                with self.assertRaises(ValueError):
                    self.broker.recover()
                self.assertEqual(pending.read_bytes(), b"{")
                self.assertFalse(manifest.exists())
        pending.unlink()
        unknown = self.folder / "other.json"
        unknown.write_bytes(b"private marker")
        with self.assertRaises(ValueError):
            self.broker.recover()
        self.assertEqual(unknown.read_bytes(), outside.read_bytes())
        unknown.unlink()
        self.broker.recover()
        original = manifest.read_bytes()
        self.broker.recover()
        self.assertEqual(manifest.read_bytes(), original)
        for width in (80, 120):
            status, display = summary(self.folder, dict(self.row, result="SUCCESS"), width)
            self.assertEqual(status, "BLOCKED")
            self.assertNotIn("private marker", display)
            self.assertLessEqual(max(map(len, display.splitlines())), width)
        for field, value in (("status", "PASS"), ("testedSha", self.source), ("build", 43),
                             ("phase", "combined"), ("components", ["private marker"])):
            write_json(manifest, {**json.loads(original), field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.broker.recover()
        manifest.write_bytes(original)
        self.registry.record(self.row, "finished", self.row["url"], "ABORTED")
        retry, _ = self.registry.retry(self.row["id"])
        replay = self.registry.history()[-1]
        self.assertEqual((retry, replay["parent"]), (replay["id"], self.row["id"]))
        self.assertEqual(replay["target_sha"], self.row["target_sha"])
        self.assertFalse((self.broker.root / retry).exists())
        self.assertEqual(manifest.read_bytes(), original)

    def test_stage_links_refused_before_removing_drafts(self):
        self.commit("right", "-1")
        self.admit()
        self.finish_source()
        self.assertEqual(self.step("combined-quick"), "PASS")
        self.lane.release()
        folder = self.folder / "combined"
        original = (folder / "manifest.json").read_bytes()
        outside = self.folder.parent / "outside"
        outside.write_bytes(b"private marker")
        for name in ("manifest.json.pending", "java.json.pending", "java.json"):
            with self.subTest(name=name):
                link = folder / name
                link.hardlink_to(outside)
                draft = folder / ("java.json.pending" if name == "manifest.json.pending" else "manifest.json.pending")
                draft.write_bytes(b"{")
                with self.assertRaises(ValueError):
                    self.broker.recover()
                self.assertTrue(link.samefile(outside))
                self.assertEqual(draft.read_bytes(), b"{")
                self.assertEqual((folder / "manifest.json").read_bytes(), original)
                link.unlink()
                draft.unlink()

    def check_interrupted_reports(self, combined):
        self.commit("right", "-1")
        self.admit()
        if combined:
            self.finish_source()
        prefix = "combined-" if combined else ""
        path = self.folder / "combined" if combined else self.folder
        self.assertEqual(self.step(prefix + "quick"), "PASS")
        session = self.lane.session
        self.lane.release()
        sentinel = path / "unknown.json.pending"
        sentinel.write_bytes(b"private marker")
        for stage in STAGES[1:-1]:
            reason, details, _ = session.run(stage, None)
            original = {file: file.read_bytes() for file in self.folder.rglob("*") if file.is_file()}
            for suffix in (".json.pending", ".json"):
                with self.subTest(stage=stage, suffix=suffix):
                    orphan = path / (stage + suffix)
                    if suffix == ".json.pending":
                        orphan.write_bytes(b'{"status":"PASS","private marker"')
                    else:
                        record_stage(path, session.data, {"id": stage}, "PASS", 5, reason, details)
                    self.broker.recover()
                    self.assertFalse(orphan.exists())
                    recovered = (path / "manifest.json").read_bytes()
                    self.broker.recover()
                    self.assertEqual((path / "manifest.json").read_bytes(), recovered)
                    for width in (80, 120):
                        status, display = summary(self.folder, dict(self.row, result="SUCCESS"), width)
                        self.assertEqual(status, "BLOCKED")
                        self.assertIn(stage + " BLOCKED 0 ms interrupted", display)
                        self.assertNotIn("private marker", display)
                        self.assertLessEqual(max(map(len, display.splitlines())), width)
                    for file, content in original.items():
                        if file != path / "manifest.json":
                            self.assertEqual(file.read_bytes(), content)
                (path / "manifest.json").write_bytes(original[path / "manifest.json"])
            session.evidence.record(stage, "PASS", 5, reason, details)

    def test_interrupted_source_reports(self):
        self.check_interrupted_reports(False)

    def test_interrupted_combined_reports(self):
        self.check_interrupted_reports(True)

    def test_interrupted_second_pass_when_target_includes_source(self):
        git(self.repo, "merge", "--ff-only", self.source)
        target = self.commit("right", "-1")
        self.admit()
        self.finish_source()
        self.assertEqual(self.step("combined-quick"), "PASS")
        original = (self.folder / "manifest.json").read_bytes()
        self.lane.release()
        self.broker.recover()
        manifest = verify_manifest(self.folder, self.row)
        self.assertEqual((manifest["mode"], manifest["testedSha"]), ("target", target))
        self.assertEqual(manifest["status"], "BLOCKED")
        self.assertIn("interrupted", manifest["stages"][1]["reason"])
        self.assertEqual((self.folder / "manifest.json").read_bytes(), original)
        self.assertEqual(summary(self.folder, dict(self.row, result="SUCCESS"), 80)[0], "BLOCKED")

    def test_combined_regression_after_target_moves(self):
        target = self.commit("right", "1")
        self.admit()
        self.commit("right", "-1")
        git(self.repo, "config", "core.fsmonitor", "touch leaked")

        def inventory():
            return {file: file.read_bytes() for file in self.repo.rglob("*") if file.is_file()}

        before = inventory()
        self.assertTrue(self.compatible(snapshot(self.repo, self.source)))
        self.assertTrue(self.compatible(snapshot(self.repo, target)))
        self.finish_source()
        self.assertEqual(self.step("combined-quick"), "FAIL")
        data = verify_manifest(self.folder, self.row)
        self.assertEqual(data["status"], "FAIL")
        self.assertEqual(data["parents"], [target, self.source])
        self.assertEqual(data["sourceSha256"], hashlib.sha256(self.archives[1]).hexdigest())
        repeated, identity = candidate(self.repo, self.source, target, True)
        self.assertEqual(repeated, self.archives[1])
        self.assertEqual(data["testedSha"], identity["testedSha"])
        self.assertEqual(inventory(), before)
        self.assertEqual(read_json(self.folder / "manifest.json")["status"], "PASS")
        for width in (80, 120):
            status, display = summary(self.folder, self.row, width)
            self.assertEqual(status, "FAIL")
            self.assertIn(data["testedSha"], display)
            self.assertLessEqual(max(map(len, display.splitlines())), width)

    def test_combined_passes_and_integrity(self):
        self.commit("right", "-1")
        self.admit()
        self.finish_source()
        for stage in STAGES:
            self.assertEqual(self.step("combined-" + stage), "PASS")
        self.broker.recover()
        data = verify_manifest(self.folder, self.row)
        self.assertEqual((data["status"], data["phase"]), ("PASS", "combined"))
        manifest = self.folder / "combined/manifest.json"
        for field in ("targetRef", "targetSha", "previousSha256", "testedSha", "tree", "mode", "sourceSha256",
                      "phase", "agent", "build", "parents"):
            value = data["parents"][::-1] if field == "parents" else "a" * 40
            write_json(manifest, {**data, field: value})
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify_manifest(self.folder, self.row)
        write_json(manifest, data)
        foreign = read_json(self.folder / "quick.json")
        data["stages"][0]["sha256"] = write_json(manifest.parent / "quick.json", foreign)
        write_json(manifest, data)
        with self.assertRaisesRegex(ValueError, "context"):
            verify_manifest(self.folder, self.row)


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        # Broker-only protocol fixtures use synthetic object IDs without a Git object store.
        self.enterContext(patch("ci.registry.verify_revision"))

    @patch("ci.broker.docker")
    def test_reply_separates_receipt_and_stop_reason(self, docker):
        mail = Mailbox("test", "agent1")
        request = Request.parse("agent1", f"027 agent1 job 42 {'a' * 32} combined-quick 1798050000")
        digest = "f" * 64
        package = Request.parse("agent1", f"027 agent1 job 42 {'a' * 32} package 1798050000")
        for stage, status, receipt, reason in (
                (request, "PASS", None, None), (package, "PASS", digest, None),
                (package, "REUSED", digest, None), (package, "PASS", "build-only", None),
                (request, "BLOCKED", None, "merge-conflict"),
                (request, "BLOCKED", None, "runner-or-admission-unavailable"),
                (request, "FAIL", None, "check-failed")):
            with self.subTest(status=status, reason=reason):
                mail.reply(stage, status, 123, receipt, reason=reason)
                expected = f"{stage.attempt}-42-{stage.step} {status} 123 {receipt or '-'} {reason or '-'}\n"
                self.assertEqual(docker.call_args.kwargs["data"], expected.encode())
        docker.reset_mock()
        for status, receipt, reason in (
                ("PASS", None, "merge-conflict"), ("PASS", digest, None), ("REUSED", None, None),
                ("BLOCKED", digest, "merge-conflict"), ("BLOCKED", None, "SYNTHETIC_MARKER"),
                ("BLOCKED", None, None), ("FAIL", None, "merge-conflict"), ("UNKNOWN", None, None)):
            with self.subTest(status=status, reason=reason), self.assertRaises(ValueError):
                mail.reply(request, status, 123, receipt, reason=reason)
        for duration in (-1, True, "123"):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                mail.reply(package, "PASS", duration)
        with self.assertRaises(ValueError):
            mail.reply(package, "PASS", 123, "SYNTHETIC_MARKER")
        with self.assertRaises(ValueError):
            mail.reply(package, "BLOCKED", 123, reason="merge-conflict")
        docker.assert_not_called()

    def test_job_name_protocol(self):
        for job in ("j", "j" * 64, "master", "main", "review", "A_0-z", "j" * 65, "", "a.b"):
            message = " ".join(("027", "agent1", job, "42", "a" * 32, "quick", "1798050000"))
            with self.subTest(job=job):
                if job in ("j" * 65, "", "a.b"):
                    with self.assertRaisesRegex(ValueError, "^Invalid request$"):
                        Request.parse("agent1", message)
                else:
                    self.assertEqual(Request.parse("agent1", message).job, job)

    @patch("ci.broker.cleanup")
    def test_quick_diagnostic_recovery(self, _cleanup):
        output = (b"> Task :verifyRunnerStage\nBUILD SUCCESSFUL in 1s\n> Task :verifyModules\n"
                  b"> tsc --noEmit\n> eslint . --max-warnings 0\n")
        for marker, expected in ((b"", "verified"), (b"not wrapped in act", "mandatory warning"),
                                 (b"> Task :test FAILED", "failed task :test")):
            with self.subTest(marker=marker), tempfile.TemporaryDirectory() as folder:
                broker, row, evidence = self.admitted_build(folder)
                reason, details = inspect_log("quick", 0, output + marker)
                details["python"] = proof()
                broker.registry.reconcile = Mock()
                lane = Lane(broker, "agent1")
                session = Mock(evidence=evidence, data=evidence.data)
                session.run.return_value = (reason, details, None)
                lane.session = session
                message = f"027 agent1 iacockpit-branches 42 {row['id']} quick 1234567890"
                request = Request.parse("agent1", message)
                lane.mail.read = Mock(return_value=message)
                lane.mail.reply = Mock()
                with patch("ci.broker.time") as clock, patch.object(Request, "active", return_value=row):
                    clock.time.return_value = 1234567890
                    clock.monotonic.side_effect = [2, 2.125, 9]
                    lane.handle(request, Mock(is_set=Mock(return_value=False)))
                status = "FAIL" if marker else "PASS"
                for iteration in range(3):
                    with self.subTest(iteration=iteration):
                        if iteration:
                            broker.recover()
                        for width in (80, 120):
                            result, display = summary(evidence.path, row, width)
                            self.assertEqual(result, "FAIL" if marker else "BLOCKED")
                            self.assertIn(f"quick {status} 125 ms {expected}", display)
                self.assertEqual(reason, expected)
                if marker:
                    lane.mail.reply.assert_called_once_with(request, status, 125, reason="check-failed")
                else:
                    lane.mail.reply.assert_called_once_with(request, status, 125)
                session.run.assert_called_once()
                self.assertEqual({p.name for p in evidence.path.iterdir()}, {"quick.json", "manifest.json"})
                if marker:
                    session.close.assert_called_once()
                    self.assertIsNone(lane.session)

    @patch("ci.broker.cleanup")
    def test_inconsistent_package_rejected_before_reply(self, _cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence, details = self.ready_to_package(folder)
            broker.registry.reconcile = Mock()
            lane = Lane(broker, "agent1")
            lane.session = Mock(evidence=evidence, data=evidence.data)
            lane.session.run.return_value = ("verified", dict(details, exitCode=1), b"fixture")
            message = f"027 agent1 iacockpit-branches 42 {row['id']} package {int(time.time())}"
            request = Request.parse("agent1", message)
            lane.mail.read = Mock(return_value=message)

            def reply(received, status, duration, *, reason):
                self.assertEqual(reason, "check-failed")
                self.assertEqual((received, status), (request, "FAIL"))
                manifest = verify_manifest(evidence.path, row)
                stage = manifest["stages"][-1]
                self.assertEqual((stage["reason"], stage["durationMs"]), ("command failed", duration))
                self.assertEqual(manifest["components"], [])
                self.assertFalse((evidence.path / "package.tar").exists())

            lane.mail.reply = Mock(side_effect=reply)
            with patch.object(Request, "active", return_value=row):
                lane.handle(request, Mock(is_set=Mock(return_value=False)))
            lane.mail.reply.assert_called_once()
            broker.recover()

    def after_quick(self, folder):
        broker, row, evidence = self.admitted_build(folder)
        details = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0))
        evidence.record("quick", "PASS", 123, "verified", details)
        broker.registry.reconcile = Mock()
        lane = Lane(broker, "agent1")
        lane.session = Mock(data=evidence.data, evidence=evidence)
        lane.last = time.monotonic()
        return lane, row, details

    @patch("ci.broker.cleanup")
    @patch("ci.broker.Sandbox")
    def test_expiry(self, sandbox, _cleanup):
        for case in ("ABORTED", "FAILURE", "running", "active", "offline", "parameters", "cleanup", "agent"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                lane, row, _ = self.after_quick(folder)
                session = lane.session
                registry = lane.broker.registry
                result = "FAILURE" if case == "FAILURE" else "ABORTED"
                if case != "running":
                    registry.record(row, "finished", row["url"], result)
                action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(row).items()])
                ended = dict(building=case == "active", number=42, result=None if case == "active" else result,
                             actions=[] if case == "parameters" else [action])
                if case == "agent":
                    # A consistent archive from another lane must still fail the lane ownership check.
                    path = session.evidence.path / "quick.json"
                    report = read_json(path)
                    report["context"]["agent"] = "agent2"
                    session.data["stages"][0]["sha256"] = write_json(path, report)
                    write_json(session.evidence.path / "manifest.json", dict(session.data, agent="agent2"))
                if case == "cleanup":
                    session.close.side_effect = OSError()
                registry.client.query = Mock(return_value=ended, side_effect=OSError() if case == "offline" else None)
                lane.mail.read = Mock(return_value="")
                lane.mail.reply = Mock()
                stop = Mock()
                stop.is_set.return_value = False

                with patch("ci.broker.time") as clock:
                    # Keep the 60-second boundary exact regardless of the host's uptime.
                    lane.last = 100.0
                    clock.monotonic.side_effect = [lane.last + 60, lane.last + 61]

                    def advance():
                        if lane.mail.read.call_count == 1:
                            session.close.assert_not_called()
                            registry.client.query.assert_not_called()
                        return ""

                    lane.mail.read.side_effect = advance
                    stop.wait.side_effect = [False, False, True, True]
                    lane.serve(stop)

                self.assertIsNone(lane.session)
                self.assertEqual(session.close.call_count, 2 if case == "cleanup" else 1)
                self.assertEqual(lane.pending_cleanup, row["id"] if case == "cleanup" else None)
                lane.mail.reply.assert_not_called()
                session.run.assert_not_called()
                confirmed = case in ("ABORTED", "FAILURE", "cleanup")
                manifest = verify_manifest(session.evidence.path, row)
                self.assertEqual(manifest["stages"][0]["durationMs"], 123)
                for stage in manifest["stages"][1:]:
                    self.assertEqual(stage["reason"], "interrupted, retry required" if confirmed
                                     else "waiting for prerequisite")
                if not confirmed:
                    request = Request("agent1", "iacockpit-branches", 43, "b" * 32, "quick", int(time.time()))
                    with patch.object(Request, "active", return_value=row), self.assertRaisesRegex(ValueError, "awaiting"):
                        lane.handle(request, stop)
                if case == "offline":
                    registry.client.query.side_effect = None
                    stop.wait.side_effect = [False, True]
                    lane.serve(stop)
                    retry = verify_manifest(session.evidence.path, row)
                    self.assertEqual(retry["stages"][1]["reason"], "interrupted, retry required")
                    session.close.assert_called_once()
                    lane.mail.reply.assert_not_called()
                sandbox.assert_not_called()

    @patch("ci.broker.cleanup")
    @patch("ci.broker.Sandbox")
    def test_cancelled_between_stages(self, sandbox, _cleanup):
        with tempfile.TemporaryDirectory() as folder:
            lane, row, details = self.after_quick(folder)
            broker = lane.broker
            registry = broker.registry
            attempt, _ = registry.admit(row["ref"], "b" * 40)
            registry.record(registry.history()[-1], "running", registry.client.url + "/job/iacockpit-branches/43/")
            second = registry.history()[-1]
            sent = int(time.time())
            key = f"027 agent1 iacockpit-branches 43 {attempt} quick"
            message = f"{key} {sent}"
            request = Request.parse("agent1", message)
            original = lane.session
            lane.mail.reply = Mock()
            lane.mail.read = Mock(return_value=message)
            stop = Mock()
            stop.is_set.return_value = False

            def actions(entry):
                return [dict(parameters=[dict(name=k, value=v) for k, v in parameters(entry).items()])]

            current = dict(building=True, number=43, result=None, description=key + " " + second["sha"],
                           timestamp=sent * 1000, actions=actions(second))
            ended = dict(building=False, number=42, result="ABORTED", actions=actions(row))

            def query(path):
                if path.startswith("/job/iacockpit-branches/43/"):
                    return current
                self.assertTrue(path.startswith("/job/iacockpit-branches/42/"))
                return ended

            registry.client.query = Mock(side_effect=query)
            with self.assertRaises(ValueError):
                lane.handle(request, stop)
            registry.record(row, "finished", row["url"], "ABORTED")
            registry.client.query.side_effect = [current, OSError()]
            with self.assertRaises(OSError):
                lane.handle(request, stop)
            registry.client.query.side_effect = query
            for change in (dict(building=True), dict(result=None), dict(result="FAILURE"),
                           dict(number=41), dict(actions=[])):
                with self.subTest(change=change), patch.dict(ended, change), self.assertRaises(ValueError):
                    lane.handle(request, stop)
            with patch.dict(current, description="wrong"), self.assertRaisesRegex(ValueError, "Inactive"):
                lane.handle(request, stop)
            for invalid in (message.replace(str(sent), str(sent - 61)), message.replace(attempt, "c" * 32)):
                with self.assertRaises(ValueError):
                    lane.handle(Request.parse("agent1", invalid), stop)
            with patch.dict(current, description=key.replace("quick", "java") + " " + second["sha"]):
                with self.assertRaises(ValueError):
                    lane.handle(Request.parse("agent1", message.replace("quick", "java")), stop)
            original.close.assert_not_called()
            target = broker.root / attempt
            self.assertFalse(target.exists())
            original.close.side_effect = lambda: self.assertFalse(target.exists())

            def allocate(owner, fresh):
                original.close.assert_called_once()
                self.assertEqual(owner, broker.owner)
                fresh.data.update(testedSha=second["sha"], clientSha256=CLIENT, **SOURCE)
                runner = Mock(data=fresh.data, evidence=fresh)
                runner.run.return_value = ("verified", details, None)
                return runner

            sandbox.side_effect = allocate
            lane.handle(request, stop)
            with self.assertRaisesRegex(ValueError, "Unexpected step"):
                lane.handle(request, stop)
            sandbox.assert_called_once()
            lane.session.run.assert_called_once()
            lane.mail.reply.assert_called_once()
            self.assertEqual(lane.mail.reply.call_args.args[:2], (request, "PASS"))
            self.assertEqual(verify_manifest(target, second)["testedSha"], second["sha"])
            interrupted = verify_manifest(original.evidence.path, row)
            self.assertEqual(interrupted["status"], "BLOCKED")
            self.assertFalse(interrupted["components"])
            self.assertIn("interrupted", interrupted["stages"][1]["reason"])
            self.assertTrue(all(not stage["report"] for stage in interrupted["stages"][1:]))

    @patch("ci.broker.cleanup")
    @patch("ci.broker.Sandbox")
    def test_other_lane_and_failed_transition_cleanup(self, sandbox, _cleanup):
        with tempfile.TemporaryDirectory() as folder:
            lane, row, details = self.after_quick(folder)
            original = lane.session
            broker = lane.broker
            registry = broker.registry
            other = Lane(broker, "agent2")
            other.mail.reply = Mock()
            stop = Mock()
            stop.is_set.return_value = False
            sent = int(time.time())

            def admit(agent, number, sha):
                attempt, _ = registry.admit(row["ref"], sha)
                registry.record(registry.history()[-1], "running", registry.client.url + f"/job/iacockpit-branches/{number}/")
                return registry.history()[-1], f"027 {agent} iacockpit-branches {number} {attempt} quick {sent}"

            second, message = admit("agent2", 43, "b" * 40)
            other.mail.read = Mock(return_value=message)
            runner = sandbox.return_value

            def prepared_session(owner, fresh):
                fresh.data.update(testedSha=fresh.data["requestedSha"], clientSha256=CLIENT, **SOURCE)
                return Mock(evidence=fresh, data=fresh.data, run=runner.run, close=runner.close)

            sandbox.side_effect = prepared_session
            runner.run.return_value = ("verified", details, None)
            with patch.object(Request, "active", return_value=second):
                other.handle(Request.parse("agent2", message), stop)
            original.close.assert_not_called()
            self.assertIs(lane.session, original)
            self.assertEqual(verify_manifest(broker.root / second["id"], second)["agent"], "agent2")
            registry.record(row, "finished", row["url"], "ABORTED")
            third, message = admit("agent1", 44, "c" * 40)
            lane.mail.read = Mock(return_value=message)
            original.close.side_effect = OSError()
            action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(row).items()])
            registry.client.query = Mock(return_value=dict(building=False, number=42, result="ABORTED",
                                                           actions=[action]))
            with patch.object(Request, "active", return_value=third), self.assertRaisesRegex(ValueError, "cleanup"):
                lane.handle(Request.parse("agent1", message), stop)
            self.assertEqual(lane.pending_cleanup, row["id"])
            self.assertFalse((broker.root / third["id"]).exists())
            runner.close.assert_not_called()
            sandbox.assert_called_once()

    def test_invalid_requests_preserve_session(self):
        lane = Lane(Mock(project="test"), "agent1")
        lane.last = time.monotonic()
        original = Mock()
        lane.session = original
        message = "027 agent1 iacockpit-branches 43 " + "c" * 32 + " quick 1234567890"
        lane.mail.read = Mock(side_effect=["invalid", message, message])
        lane.mail.reply = Mock()
        stop = Mock()

        def wait(seconds):
            self.assertIs(lane.session, original)
            original.close.assert_not_called()
            return seconds == 1 and lane.mail.read.call_count == 3

        stop.wait.side_effect = wait
        lane.serve(stop)
        original.close.assert_called_once()
        lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), "BLOCKED", 0,
                                                reason="runner-or-admission-unavailable")

    @staticmethod
    def admitted_build(folder):
        _, path = fixture(Path(folder))
        registry = Registry(Config.read(path))
        registry.client.submit = Mock(return_value=("queued", None))
        attempt, _ = registry.admit("refs/heads/main", TRUST)
        registry.record(registry.history()[0], "running", registry.client.url + "/job/iacockpit-branches/42/")
        row, = registry.history()
        broker = Broker(registry, "ci026-test", "sha256:" + "a" * 64)
        broker.recover()
        target = broker.root / attempt
        evidence = Evidence(target, row, "agent1", 42, broker.image)
        evidence.data.update(testedSha=TRUST, clientSha256=CLIENT, **SOURCE)
        return broker, row, evidence

    @patch("ci.broker.cleanup")
    def test_cleanup_failure(self, cleanup):
        for stage, persistent in (("quick", False), ("quick", True), ("package", False), ("package", True)):
            with self.subTest(stage=stage, persistent=persistent), tempfile.TemporaryDirectory() as folder:
                if stage == "quick":
                    broker, row, evidence = self.admitted_build(folder)
                    result = ("mandatory warning", {"exitCode": 0}, None)
                    status, reason = "FAIL", "mandatory warning"
                else:
                    broker, row, evidence, details = self.ready_to_package(folder)
                    result = ("verified", details, b"fixture")
                    status, reason = "BLOCKED", "cleanup failed"
                resources = {broker.owner}
                cleanup.side_effect = resources.discard
                session = Mock(evidence=evidence, data=evidence.data)
                session.run.return_value = result

                def close():
                    if persistent or session.close.call_count == 1:
                        raise OSError("private marker")
                    resources.clear()

                session.close.side_effect = close
                broker.registry.reconcile = Mock()
                lane = Lane(broker, "agent1")
                lane.session = session
                message = f"027 agent1 iacockpit-branches 42 {row['id']} {stage} 1234567890"
                lane.mail.read = Mock(side_effect=[message, message, ""])
                lane.mail.reply = Mock()
                stop = Mock()
                stop.wait.side_effect = [False, False, True]
                stop.is_set.return_value = False
                output = io.StringIO()
                with (patch("ci.broker.time") as clock, patch.object(Request, "active", return_value=row),
                      patch("sys.stdout", output)):
                    clock.time.return_value = 1234567890
                    clock.monotonic.side_effect = [1, 2, 2.125, 9]
                    lane.serve(stop)
                manifest = verify_manifest(evidence.path, row)
                current = manifest["stages"][STAGES.index(stage)]
                self.assertEqual((current["status"], current["durationMs"], current["reason"]), (status, 125, reason))
                self.assertEqual(session.close.call_count, 2)
                self.assertEqual(bool(resources), persistent)
                self.assertIsNone(lane.session)
                self.assertEqual(lane.pending_cleanup, row["id"] if persistent else None)
                self.assertEqual(lane.mail.read.call_count, 3)
                session.run.assert_called_once()
                lane.mail.reply.assert_called_once_with(
                    Request.parse("agent1", message), status, 125,
                    reason="cleanup-failed" if stage == "package" else "check-failed")
                self.assertIn("cleanup failed", output.getvalue())
                self.assertNotIn("private marker", output.getvalue())
                report = read_json(evidence.path / current["report"])
                self.assertEqual(report["cleanup"], "pending" if persistent else "recovered")
                self.assertNotIn("private marker", json.dumps(report))
                self.assertFalse(any(s["report"] for s in manifest["stages"][STAGES.index(stage) + 1:]))
                self.assertFalse(manifest["components"])
                self.assertFalse((evidence.path / "package.tar").exists())
                for width in (80, 120):
                    broker.recover()
                    self.assertFalse(resources)
                    self.assertEqual(verify_manifest(evidence.path, row), manifest)
                    self.assertIn(f"{stage} {status} 125 ms {reason}", summary(evidence.path, row, width)[1])

    def test_cleanup_failure_on_error_and_shutdown(self):
        for shutdown in (False, True):
            with self.subTest(shutdown=shutdown):
                lane = Lane(Mock(project="test"), "agent1")
                lane.mail.read = Mock(side_effect=OSError())
                session = lane.session = Mock(data={"attempt": "a" * 32})
                lane.last = float("inf")
                session.close.side_effect = OSError("private marker")
                stop = Mock()
                stop.wait.side_effect = [shutdown, False, True]
                with patch("sys.stdout", new_callable=io.StringIO) as output:
                    lane.serve(stop)
                self.assertIsNone(lane.session)
                self.assertEqual(session.close.call_count, 2)
                self.assertIn("cleanup failed", output.getvalue())
                self.assertNotIn("private marker", output.getvalue())

    @patch("ci.broker.cleanup")
    def test_pending_cleanup_precedes_replacement(self, cleanup):
        broker = Mock(project="test", owner="a" * 32, root=Path("unused"))
        lane = Lane(broker, "agent1")
        previous = lane.pending_cleanup = "b" * 32
        request = Mock(stage="quick", agent="agent1", attempt="c" * 32, sent=1234567890)
        cleanup.side_effect = [OSError(), None]
        with (patch("ci.broker.time") as clock, patch("ci.broker.Evidence") as evidence,
              patch("ci.broker.Sandbox") as sandbox):
            clock.time.return_value = request.sent
            with self.assertRaises(OSError):
                lane.handle(request, Mock())
            cleanup.assert_called_once_with(broker.owner, previous)
            self.assertEqual(lane.pending_cleanup, previous)
            sandbox.assert_not_called()
            evidence.side_effect = ValueError("Synthetic stop before allocation")
            with self.assertRaisesRegex(ValueError, "Synthetic stop"):
                lane.handle(request, Mock())
            self.assertIsNone(lane.pending_cleanup)
            self.assertEqual(cleanup.call_count, 2)
            cleanup.assert_called_with(broker.owner, previous)

    @patch("ci.broker.cleanup")
    def test_web_recovery_and_retry(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence = self.admitted_build(folder)
            details = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0),
                           junit=dict(flyway=True, tests=1, suites=1, skipped=0, failures=0, errors=0))
            for name in ("quick", "java"):
                evidence.record(name, "PASS", 5, "verified", details)
            reason, web = inspect_log("web", 0, b"Tests" + b" " * 70001 + b"42 passed (42)")
            evidence.record("web", "PASS", 6, reason, web)
            report = evidence.path / "web.json"
            self.assertEqual(read_json(report)["checks"], ["Tests 42 passed"])
            with self.assertRaisesRegex(ValueError, "report exceeds 64 KiB"):
                evidence.record("contract", "PASS", 7, "verified", {"checks": ["x" * 65536]})
            broker.recover()
            first = verify_manifest(evidence.path, row)
            broker.recover()
            self.assertEqual(verify_manifest(evidence.path, row), first)
            self.assertEqual(first["status"], "BLOCKED")
            refused = first["stages"][3]
            self.assertEqual(refused["durationMs"], 0)
            self.assertEqual(first["stages"][4]["reason"], "blocked by contract")
            self.assertEqual((refused["status"], refused["reason"]), ("BLOCKED", "report exceeds 64 KiB"))
            self.assertFalse(list(evidence.path.glob("*.pending")))
            registry = broker.registry
            registry.record(row, "finished", row["url"], "FAILURE")
            retry, _ = registry.retry(row["id"])
            queued = next(item for item in registry.history() if item["id"] == retry)
            registry.record(queued, "running", registry.client.url + "/job/iacockpit-branches/43/")
            active = next(item for item in registry.history() if item["id"] == retry)
            fresh = Evidence(broker.root / retry, active, "agent2", 43, broker.image)
            fresh.data.update(testedSha=TRUST, clientSha256=CLIENT, **SOURCE)
            for name in STAGES:
                package = b"fixture" if name == "package" else None
                fresh.record(name, "PASS", 5, "verified", web if name == "web" else details, package=package)
            broker.recover()
            self.assertEqual(verify_manifest(fresh.path, active)["status"], "PASS")
            report.write_bytes(report.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "Invalid archive size or hash"):
                broker.recover()
            cleanup.assert_called_with(broker.owner)

    @patch("ci.broker.cleanup")
    def test_oversized_package_report(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence, details = self.ready_to_package(folder)
            details["checks"] = ["x" * 65536]
            with self.assertRaisesRegex(ValueError, "report exceeds 64 KiB"):
                evidence.record("package", "PASS", 7, "verified", details, package=b"fixture")
            broker.recover()
            manifest = verify_manifest(evidence.path, row)
            self.assertEqual(manifest["status"], "BLOCKED")
            self.assertEqual(manifest["components"], [])
            self.assertFalse((evidence.path / "package.tar").exists())
            cleanup.assert_called_with(broker.owner)

    @patch("ci.broker.cleanup")
    def test_interruption_before_client_snapshot(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence = self.admitted_build(folder)
            del evidence.data["clientSha256"]
            evidence.data.update(testedSha=None, tree=None, mode=None, sourceSha256=None)
            evidence.record("quick", "BLOCKED", 0, "runner or admission unavailable: InterruptedError", {})
            broker.recover()
            target = evidence.path
            manifest = verify_manifest(target, row)
            self.assertNotIn("clientSha256", manifest)
            self.assertIsNone(read_json(target / "quick.json")["context"]["clientSha256"])
            for width in (80, 120):
                status, display = summary(target, row, width)
                self.assertEqual(status, "BLOCKED")
                self.assertLessEqual(max(map(len, display.splitlines())), width)
            manifest["stages"][1]["durationMs"] = 0.0
            write_json(target / "manifest.json", manifest)
            with self.assertRaises(ValueError):
                verify_manifest(target, row)

    @patch("ci.broker.cleanup")
    def test_contract_command_binds_client_snapshot(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            _, row, evidence, details = self.ready_to_package(folder)
            evidence.record("package", "PASS", 5, "verified", details, package=b"fixture")
            target = evidence.path
            manifest = verify_manifest(target, row)
            self.assertEqual(manifest["status"], "PASS")
            for replacement in (None, "e" * 64, "invalid"):
                altered = dict(manifest, clientSha256=replacement)
                if replacement is None:
                    del altered["clientSha256"]
                write_json(target / "manifest.json", altered)
                with self.subTest(client=replacement), self.assertRaises(ValueError):
                    verify_manifest(target, row)

            stage = manifest["stages"][STAGES.index("contract")]
            path = target / stage["report"]
            report = read_json(path)
            expected = " ".join(command("contract", CLIENT))
            self.assertEqual(stage["command"], expected)
            self.assertEqual(report["command"], expected)
            report["command"] = " ".join(command("contract", "e" * 64))
            stage["sha256"] = write_json(path, report)
            for both in (False, True):
                if both:
                    stage["command"] = report["command"]
                write_json(target / "manifest.json", manifest)
                with self.subTest(both=both), self.assertRaises(ValueError):
                    verify_manifest(target, row)

    @patch("ci.broker.cleanup")
    def test_foreign_green_report_with_recomputed_digest(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence, details = self.ready_to_package(folder)
            evidence.record("package", "PASS", 5, "verified", details, package=b"fixture")
            target = evidence.path
            manifest = verify_manifest(target, row)
            self.assertEqual(manifest["status"], "PASS")
            for change in (dict(build=43), dict(sha="b" * 40), dict(attempt="c" * 32)):
                with self.subTest(change=change), tempfile.TemporaryDirectory() as other:
                    source = dict(row, id=change.get("attempt", row["id"]), sha=change.get("sha", row["sha"]))
                    foreign = Evidence(Path(other) / source["id"], source, "agent1", change.get("build", 42),
                                       broker.image)
                    foreign.data.update(testedSha=source["sha"], clientSha256=CLIENT, **SOURCE)
                    foreign.record("quick", "PASS", 5, "verified", details)
                    report = read_json(foreign.path / "quick.json")
                    manifest["stages"][0]["sha256"] = write_json(target / "quick.json", report)
                    write_json(target / "manifest.json", manifest)
                    with self.assertRaises(ValueError):
                        verify_manifest(target, row)

    @patch("ci.broker.cleanup")
    def test_sanitized_failure_and_corrected_build_remain_readable(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence, details = self.ready_to_package(folder)
            reason, failure = inspect_log("package", 1, b"private marker")
            evidence.record("package", "FAIL", 9, reason, failure)
            failed = read_json(evidence.path / "package.json")
            self.assertEqual(failed["context"]["build"], 42)
            self.assertNotIn("private marker", json.dumps(failed))
            registry = broker.registry
            registry.record(row, "finished", row["url"], "FAILURE")
            attempt, _ = registry.admit(row["ref"], "b" * 40)
            registry.record(registry.history()[-1], "finished", registry.client.url + "/job/iacockpit-branches/43/", "SUCCESS")
            original, corrected = registry.history()
            self.assertEqual(corrected["id"], attempt)
            fresh = Evidence(broker.root / corrected["id"], corrected, "agent2", 43, broker.image)
            fresh.data.update(testedSha=corrected["sha"], clientSha256=CLIENT, **SOURCE)
            for name in STAGES:
                fresh.record(name, "PASS", 5, "verified", details, package=b"fixture" if name == "package" else None)
            # Only the offline installation and its archives survive the disposable checkout.
            with tempfile.TemporaryDirectory(dir=folder) as disposable:
                (Path(folder) / "candidate").rename(Path(disposable) / "candidate")
            self.assertFalse(registry.config.repository.exists())
            config = Path(folder) / "monitor.json"
            for width in (80, 120):
                for entry, result, verdict, code in ((original, "FAILURE", "FAIL", 1),
                                                     (corrected, "SUCCESS", "PASS", 0)):
                    argv = ["ci.evidence", "--config", str(config), "--width", str(width), entry["id"]]
                    output = io.StringIO()
                    with self.subTest(width=width, attempt=entry["id"]), patch("sys.argv", argv), redirect_stdout(output):
                        self.assertEqual(evidence_cli.main(), code)
                        display = output.getvalue()
                        lines = display.splitlines()
                        self.assertEqual(lines[:4], [entry["id"], "SHA " + entry["sha"], "Jenkins " + result,
                                                     entry["url"]])
                        self.assertEqual(lines[-1], "Build " + verdict)
                        self.assertLessEqual(max(map(len, lines)), width)
                        self.assertNotIn("private marker", display)

    def ready_to_package(self, folder):
        broker, row, evidence = self.admitted_build(folder)
        details = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0), checks=["Tests 1 passed"],
                       junit=dict(flyway=True, tests=1, suites=1, skipped=0, failures=0, errors=0))
        for name in STAGES[:-1]:
            evidence.record(name, "PASS", 5, "verified", details)
        return broker, row, evidence, details

    @patch("ci.broker.cleanup")
    def test_interrupted_package_writes(self, cleanup):
        for point in ("pending report", "complete report", "partial tar"):
            with self.subTest(point=point), tempfile.TemporaryDirectory() as folder:
                broker, row, evidence, details = self.ready_to_package(folder)
                target = evidence.path
                pending = target / "package.json.pending"
                archive = target / "package.tar"
                if point == "pending report":
                    pending.write_bytes(b"{")
                else:
                    write_json(target / "package.json", dict(stage="package", status="PASS", durationMs=123,
                                                             reason="verified", **details))
                if point == "partial tar":
                    archive.write_bytes(b"partial")
                broker.recover()
                record = verify_manifest(target, row)
                broker.recover()
                self.assertEqual(verify_manifest(target, row), record)
                cleanup.assert_called_with(broker.owner)
                self.assertEqual(record["status"], "BLOCKED")
                self.assertEqual(record["components"], [])
                stage = record["stages"][-1]
                self.assertIn("interrupted", stage["reason"])
                self.assertEqual(stage["durationMs"], 0 if point == "pending report" else 123)
                if stage["report"]:
                    context = read_json(target / stage["report"])["context"]
                    self.assertEqual(context["attempt"], row["id"])
                    self.assertEqual(context["testedSha"], row["sha"])
                self.assertFalse(archive.exists())
                self.assertFalse(pending.exists())

    def test_runner_exception_is_private_even_if_recording_fails(self):
        attempt = "a" * 32
        for phase, step in (("source", "quick"), ("combined", "combined-quick")):
            for locked in (False, True):
                with self.subTest(phase=phase, locked=locked):
                    lane = Lane(Mock(), "agent1")
                    data = dict(attempt=attempt, build=42, phase=phase)
                    evidence = Mock(data=data, stages=[dict(status="BLOCKED")])
                    lane.session = Mock(data=data, evidence=evidence)
                    lane.session.run.side_effect = subprocess.CalledProcessError(1, "SYNTHETIC_MARKER")
                    if locked:
                        evidence.record.side_effect = PermissionError("SYNTHETIC_MARKER")
                    lane.last = time.monotonic()
                    message = f"027 agent1 iacockpit-branches 42 {attempt} {step} {int(time.time())}"
                    lane.mail.read = Mock(return_value=message)
                    lane.mail.reply = Mock()
                    stop = Mock()
                    stop.wait.side_effect = [False, False, True]
                    with patch.object(Request, "active"), redirect_stdout(io.StringIO()) as log:
                        lane.serve(stop)
                    duration = evidence.record.call_args.args[2]
                    evidence.record.assert_called_once_with(
                        "quick", "BLOCKED", duration, "runner or admission unavailable: CalledProcessError",
                        {}, package=None)
                    prefix = f"agent1 {attempt} {step}"
                    self.assertEqual(log.getvalue().splitlines(), [
                        f"{prefix} runner or admission unavailable",
                        "agent1 request unavailable" if locked else
                        f"{prefix} BLOCKED {duration} runner or admission unavailable",
                    ])
                    lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), "BLOCKED",
                                                            0 if locked else duration,
                                                            reason="runner-or-admission-unavailable")

    @patch("ci.broker.cleanup")
    def test_prepare_and_blocked_publication_failures(self, _cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence = self.admitted_build(folder)
            broker.registry.reconcile = Mock()
            lane = Lane(broker, "agent1")
            session = Mock(evidence=evidence, data=evidence.data)
            session.prepare.side_effect = lambda *_: evidence.save()
            lane.session = session
            lane.last = time.monotonic()
            message = f"027 agent1 iacockpit-branches 42 {row['id']} quick {int(time.time())}"
            lane.mail.read = Mock(return_value=message)
            lane.mail.reply = Mock()
            stop = Mock()
            stop.wait.side_effect = [False, False, True]
            replace = Path.replace
            errors = iter([PermissionError("private marker"), FileExistsError("private path")])
            manifest = evidence.path / "manifest.json"
            original = manifest.read_bytes()

            def refuse(source, destination):
                if destination == manifest:
                    raise next(errors)
                return replace(source, destination)

            with patch.object(Request, "active", return_value=row), patch.object(Path, "replace", refuse), \
                    patch("sys.stdout", new_callable=io.StringIO) as log:
                lane.serve(stop)
            output = log.getvalue()
            self.assertEqual(output.splitlines(), [
                f"agent1 {row['id']} quick runner or admission unavailable",
                "agent1 request unavailable",
            ])
            check_disclosure(output, ("private", folder))
            lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), "BLOCKED", 0,
                                                    reason="runner-or-admission-unavailable")
            session.run.assert_not_called()
            session.close.assert_called_once()
            self.assertEqual(manifest.read_bytes(), original)
            self.assertFalse(list(evidence.path.glob("*.pending")))
            broker.recover()
            recovered = verify_manifest(evidence.path, row)
            broker.recover()
            self.assertEqual(verify_manifest(evidence.path, row), recovered)
            self.assertEqual(recovered["status"], "BLOCKED")
            self.assertTrue(all(stage["report"] is None for stage in recovered["stages"]))
            self.assertEqual(recovered["components"], [])

    @patch("ci.broker.cleanup")
    def test_interrupted_package_publication(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence, details = self.ready_to_package(folder)
            target = evidence.path
            archive = target / "package.tar"
            sentinel = target / "other.tar"
            sentinel.write_bytes(b"keep")
            manifest = target / "manifest.json"
            replace = Path.replace

            def interrupt(source, destination):
                if destination == manifest:
                    raise InterruptedError
                return replace(source, destination)

            with patch.object(Path, "replace", interrupt), self.assertRaises(InterruptedError):
                evidence.record("package", "PASS", 123, "verified", details, package=b"collected")
            self.assertEqual(archive.read_bytes(), b"collected")
            pending = target / "manifest.json.pending"
            self.assertFalse(pending.exists())
            # Simulate a process crash that bypasses the writer's exception handler.
            pending.write_text(json.dumps(evidence.data))
            self.assertTrue(pending.exists())
            before = manifest.read_bytes()
            manifest.write_text(json.dumps({**json.loads(before), "components": evidence.data["components"]}))
            with self.assertRaisesRegex(ValueError, "Unexpected components"):
                broker.recover()
            self.assertTrue(archive.exists())
            self.assertTrue(pending.exists())
            manifest.write_bytes(before)
            broker.recover()
            recovered = manifest.read_bytes()
            broker.recover()
            self.assertEqual(manifest.read_bytes(), recovered)
            cleanup.assert_called_with(broker.owner)
            record = verify_manifest(target, row)
            self.assertEqual(record["components"], [])
            self.assertEqual([s["status"] for s in record["stages"]], ["PASS"] * 5 + ["BLOCKED"])
            for width in (80, 120):
                status, display = summary(target, row, width)
                self.assertEqual(status, "BLOCKED")
                self.assertIn("package BLOCKED 123 ms interrupted", display)
                self.assertLessEqual(max(map(len, display.splitlines())), width)
            self.assertFalse(archive.exists())
            self.assertFalse(pending.exists())
            self.assertEqual(sentinel.read_bytes(), b"keep")

    @patch("ci.broker.cleanup")
    def test_invalid_archive_blocks_display_and_recovery(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            broker, row, evidence = self.admitted_build(folder)
            target = evidence.path
            evidence.record("quick", "PASS", 5, "verified", dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0)))
            manifest = target / "manifest.json"
            original = manifest.read_bytes()
            report = target / "quick.json"
            content = report.read_bytes()
            self.assertEqual(summary(target, row, 80)[0], "BLOCKED")

            def reject(label):
                before = manifest.read_bytes()
                with self.subTest(label=label, operation="summary"), self.assertRaises(ValueError):
                    summary(target, row, 80)
                with self.subTest(label=label, operation="recover"), self.assertRaises(ValueError):
                    broker.recover()
                self.assertEqual(manifest.read_bytes(), before)

            legacy = json.loads(original)
            legacy["pipeline"] = "026"
            previous = dict(row, pipeline="026")
            for stage in legacy["stages"]:
                del stage["criterion"], stage["command"]
            old = json.loads(content)
            del old["context"], old["criterion"], old["command"]
            legacy["version"] = 2
            legacy["stages"][0]["sha256"] = write_json(report, old)
            write_json(manifest, legacy)
            self.assertEqual(verify_manifest(target, previous)["version"], 2)
            legacy["version"] = 1
            del old["python"]
            legacy["stages"][0]["sha256"] = write_json(report, old)
            write_json(manifest, legacy)
            self.assertEqual(verify_manifest(target, previous)["version"], 1)
            write_json(manifest, dict(legacy, version=2))
            with self.assertRaisesRegex(ValueError, "Unexpected diagnostic"):
                verify_manifest(target, previous)
            reject("missing Python proof")
            for field in ("version", "attempt", "job", "build", "pipeline", "agent", "requestedSha",
                          "testedSha", "clientSha256", "tools", "criterion", "command", "context"):
                for missing in (True, False):
                    data = json.loads(original)
                    altered = json.loads(content)
                    fields = altered if field in altered else altered["context"]
                    if missing:
                        del fields[field]
                    else:
                        fields[field] = "unexpected"
                    data["stages"][0]["sha256"] = write_json(report, altered)
                    write_json(manifest, data)
                    reject((field, missing))
            for field in ("criterion", "command"):
                data = json.loads(original)
                altered = json.loads(content)
                data["stages"][0][field] = altered[field] = "untrusted"
                data["stages"][0]["sha256"] = write_json(report, altered)
                write_json(manifest, data)
                reject(field)
            for field in json.loads(original)["tools"]:
                data = json.loads(original)
                altered = json.loads(content)
                altered["context"]["tools"][field] = "unexpected"
                data["stages"][0]["sha256"] = write_json(report, altered)
                write_json(manifest, data)
                reject(field)
            report.write_bytes(content)
            write_json(manifest, dict(json.loads(original), version=2))
            reject("downgraded manifest")
            for field, value in (("ref", "refs/heads/review"), ("parent", "b" * 32), ("build", 43)):
                write_json(manifest, {**json.loads(original), field: value})
                reject(field)
            for field, value in (("stage", "web"), ("status", "FAIL"), ("durationMs", 6), ("durationMs", 5.0),
                                 ("reason", "error"), ("exitCode", 1), ("failed", [":test"]),
                                 ("notices", {"react": 1}), ("python", dict(proof(), version="3.12.0")),
                                 ("python", dict(proof(), tools=dict(proof()["tools"], durationMs=6))),
                                 ("python", dict(proof(), loop=dict(proof()["loop"], collected=2)))):
                data = json.loads(original)
                data["stages"][0]["sha256"] = write_json(report, {**json.loads(content), field: value})
                write_json(manifest, data)
                reject(field)
            manifest.write_bytes(original)
            report.write_bytes(content + b" ")
            reject("report digest")
            report.write_bytes(content)
            manifest.write_bytes(original + b" " * 1048576)
            reject("oversized")
            manifest.write_bytes(original)
            (target / "alias").hardlink_to(manifest)
            reject("linked")
            cleanup.assert_called_with(broker.owner)

    def test_closed_protocol(self):
        key = "027 agent1 iacockpit-branches 42 " + "a" * 32
        valid = key + " quick 1800000000"
        self.assertEqual(Request.parse("agent1", valid).stage, "quick")
        for message in (valid.replace("027", "026"), valid.replace("agent1", "agent2"),
                        valid + " extra", valid.replace("quick", "run"),
                        valid.replace("iacockpit-branches", "../job"), valid.replace("42", "0")):
            with self.assertRaises(ValueError):
                Request.parse("agent1", message)

    @patch("ci.broker.cleanup")
    def test_registry_active_stage_and_recovery(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            _, path = fixture(Path(folder))
            registry = Registry(Config.read(path))
            registry.client.submit = Mock(return_value=("queued", None))
            attempt, _ = registry.admit("refs/heads/main", TRUST)
            key = "027 agent1 iacockpit-branches 42 " + attempt + " quick"
            request = Request.parse("agent1", key + " 1800000000")
            with self.assertRaises(ValueError):
                request.active(registry)
            row, = registry.history()
            registry.record(row, "running", registry.client.url + "/job/iacockpit-branches/42/")
            action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(row).items()])
            build = dict(building=True, result=None, description=key + " " + TRUST,
                         number=42, actions=[action], timestamp=row["detected"] * 1000)
            registry.client.query = Mock(return_value=build)
            self.assertEqual(request.active(registry)["sha"], TRUST)
            for field, value in (("description", "other"), ("building", False), ("actions", []),
                                 ("number", 43), ("timestamp", 0)):
                registry.client.query.return_value = {**build, field: value}
                with self.subTest(field=field), self.assertRaises(ValueError):
                    request.active(registry)
            broker = Broker(registry, "ci026-test", "sha256:" + "a" * 64)
            broker.recover()
            target = broker.root / attempt
            Evidence(target, row, "agent1", 42, broker.image)
            broker.recover()
            cleanup.assert_called_with(broker.owner)
            record = json.loads((target / "manifest.json").read_bytes())
            self.assertEqual(record["status"], "BLOCKED")
            self.assertIn("interrupted", record["stages"][0]["reason"])
            with self.assertRaises(FileExistsError):
                Evidence(target, row, "agent1", 42, broker.image)


def simulate_review(document, home):
    """Supply synthetic approval inputs exclusively for disposable promotion tests."""
    for key, value in document["manual"].items():
        if value is None:
            document["manual"][key] = "PASS"
    simulate_observations(document, home)
    profile = (promotion.CONTROL_ROOT / review.PROFILE).read_bytes().replace(b"\r\n", b"\n")
    for reports in document["reports"].values():
        for item in reports.values():
            item.update(command="synthetic", durationMs=8, complete=True, findings=[],
                        version=item["version"] or "test", profile=hashlib.sha256(profile).hexdigest())


class PromotionFixture:
    @staticmethod
    def package(content):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            entry = tarfile.TarInfo("quarkus-app/quarkus-run.jar")
            entry.size = len(content)
            archive.addfile(entry, io.BytesIO(content))
        return stream.getvalue()

    def create(self, target=True, duplicates=None, *, synchronized=False):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.repo, config = fixture(self.home)
        if target:
            config.write_text(json.dumps(dict(json.loads(config.read_bytes()), target="refs/heads/master")))
        for path in (promotion.GATEWAY, "build.gradle.kts"):
            output = self.repo / path
            output.parent.mkdir(exist_ok=True, parents=True)
            output.write_bytes((promotion.CONTROL_ROOT / path).read_bytes())
        web = self.repo / "web/src"
        web.mkdir(parents=True)
        (web / "old.ts").write_text("export const value = 1")
        if duplicates:
            for name in ("first", "second"):
                (web / (name + duplicates)).write_text("identical")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-m", "base")
        base = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "mv", "web/src/old.ts", "web/src/new.ts")
        if duplicates:
            for name in ("first", "second"):
                path = "web/src/" + name
                git(self.repo, "mv", path + duplicates, path + "-archived" + duplicates)
        git(self.repo, "commit", "-m", "move")
        revision = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "update-ref", "refs/heads/main", revision)
        if target:
            git(self.repo, "switch", "-c", "master", base)
            (self.repo / "target.txt").write_text("target")
            git(self.repo, "add", "target.txt")
            git(self.repo, "commit", "-m", "target")
        if synchronized:
            self.origin = self.repo
            self.repo = self.home / "observer"
            self.repo.mkdir()
            git(self.repo, "init", "--template=", "-b", "master")
            config.write_text(json.dumps(dict(repository="observer", origin=str(self.origin),
                                              refs=["refs/heads/main"])))
        self.registry = Registry(Config.read(config))
        self.registry.client.submit = Mock(return_value=("queued", None))
        self.qualify("refs/heads/main", revision)

    def qualify(self, ref, revision, parent=None, number=42):
        attempt, _ = self.registry.admit(ref, revision, parent)
        job = self.registry.config.job(ref)
        self.registry.record(self.registry.history()[-1], "finished",
                             self.registry.client.url + f"/job/{job}/{number}/", "SUCCESS")
        self.row = self.registry.history()[-1]
        target = self.row["target_ref"]
        self.folder = self.home / "builds" / attempt
        self.folder.parent.mkdir(exist_ok=True)
        (self.folder.parent / "owner").write_text("a" * 32)
        self.file = self.home / "reviews" / (attempt + ".json")
        self.file.parent.mkdir(exist_ok=True)
        for combined in ([False, True] if target else [False]):
            record = Evidence(self.folder, self.row, "agent1", number, "sha256:" + "a" * 64, combined=combined)
            archive, identity = candidate(self.repo, revision, self.row["target_sha"], combined)
            record.data.update(identity, clientSha256=CLIENT, sourceSha256=hashlib.sha256(archive).hexdigest())
            payload = self.package(b"combined" if combined else b"source")
            for name in STAGES:
                counts = dict(suites=2, tests=5, skipped=0, failures=0, errors=0)
                data = dict(exitCode=0, commandMs=10, failed=[], notices=dict(react=0), tasks=[":verifyModules"],
                            checks=["Tests 1 passed", "Matching client entries: 2",
                                    "Matching web package: index.html and assets: 2"])
                if name == "quick":
                    data["python"] = proof()
                if name in ("java", "build"):
                    data["junit"] = dict(counts, flyway=True, gatewayBoundaryTests=4, modules={":": counts})
                if name == "package" and (combined or not target):
                    data["browser"] = browser_proof(payload)
                record.record(name, "PASS", 600, "verified", data, package=payload if name == "package" else None)
            self.selected = record.path
        self.action = dict(parameters=[dict(name=k, value=v) for k, v in parameters(self.row).items()])
        digest = hashlib.sha256((self.selected / "manifest.json").read_bytes()).hexdigest()
        self.build = dict(number=number, building=False, result="SUCCESS", duration=10000, timestamp=90,
                          actions=[self.action],
                          description=f"027 qualified {attempt} {digest}")
        self.registry.client.query = Mock(return_value=self.build)
        self.context, self.snapshots = promotion.inputs(self.registry, self.row)
        self.document = review.requirements(self.context, self.snapshots)
        self.assertTrue(all(value is None for value in self.document["manual"].values()))
        simulate_review(self.document, self.home)
        self.approved = self.save()

    def save(self):
        return write_json(self.file, self.document)


class PromotionTests(PromotionFixture, unittest.TestCase):
    def test_terminal_requires_exact_qualification_receipt(self):
        self.create()
        for description in ("METADATA ONLY", "027 BUILD ONLY", "027 verified",
                            f"027 qualified {self.row['id']} {'a' * 64}"):
            with self.subTest(description=description), patch.dict(self.build, description=description):
                self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "PASS")
        for width in (80, 120):
            status, diagnostic = summary(self.folder, dict(self.row, result="FAILURE"), width)
            self.assertEqual(status, "BLOCKED")
            self.assertIn("Jenkins did not confirm qualification", diagnostic)
            self.assertLessEqual(max(map(len, diagnostic.splitlines())), width)

    def test_squashed_master_requires_its_own_archive_and_review(self):
        self.create(synchronized=True)
        branch, review_digest = self.row, self.approved
        branch_package = (self.selected / "package.tar").read_bytes()
        git(self.origin, "merge", "--squash", "main")
        git(self.origin, "commit", "-m", "Integrate")
        integrated = git(self.origin, "rev-parse", "HEAD")
        self.assertNotEqual(integrated, branch["sha"])
        self.assertEqual(promotion.decision(self.registry, branch, review_digest)[0], "BLOCKED")
        self.qualify("refs/heads/master", integrated, number=43)
        self.assertEqual((self.row["target_ref"], self.row["target_sha"]), ("", ""))
        self.assertEqual(promotion.decision(self.registry, self.row, review_digest)[0], "BLOCKED")
        status, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(status, "PASS")
        proof = json.loads(details)
        self.assertEqual((proof["tested"], proof["parents"], proof["job"], proof["build"]),
                         (integrated, [branch["target_sha"]], "iacockpit-master", 43))
        path = self.selected / "package.tar"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), proof["package"])
        self.assertNotEqual(path.read_bytes(), branch_package)
        path.write_bytes(branch_package)
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")

    def test_unavailable_origin_blocks_decisions_but_preserves_offline_history(self):
        self.create(synchronized=True)
        self.origin.rename(self.home / "unavailable")
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
        with patch("sys.argv", ["ci.evidence", "--config", str(self.home / "monitor.json"), self.row["id"]]), \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(evidence_cli.main(), 0)
        self.assertIn("Build PASS", output.getvalue())

    def test_decision_is_distinct_from_the_build(self):
        self.create()
        status, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(status, "PASS")
        self.assertEqual(json.loads(details)["package"], hashlib.sha256(self.package(b"combined")).hexdigest())
        self.assertEqual((self.folder / "package.tar").read_bytes(), self.package(b"source"))
        self.assertEqual((self.selected / "package.tar").read_bytes(), self.package(b"combined"))
        self.assertEqual(promotion.decision(self.registry, self.row, None)[0], "BLOCKED")
        self.assertEqual(promotion.decision(self.registry, self.row, "a" * 64)[0], "BLOCKED")
        for key, value in (("building", True), ("result", "FAILURE"), ("number", 43), ("actions", []),
                           ("actions", [self.action, self.action]), ("description", "027 verified")):
            with self.subTest(key=key), patch.dict(self.build, {key: value}):
                with self.assertRaises(ValueError):
                    promotion.terminal(self.registry, self.row, {"build": 42}, self.context["manifestSha256"])
        with patch.dict(self.build, duration=1800001):
            self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
            context, _ = promotion.inputs(self.registry, self.row)
            with patch.dict(self.document, context=context):
                simulate_observations(self.document, self.home)
                status, details = promotion.decision(self.registry, self.row, self.save())
                self.assertEqual(status, "PASS")
                self.assertTrue(json.loads(details)["recommendations"]["durationOverTarget"])
            simulate_observations(self.document, self.home)
            self.save()
        for ref, sha in ((self.row["target_ref"], self.row["sha"]), (self.row["ref"], self.row["target_sha"])):
            with self.subTest(ref=ref):
                original = git(self.repo, "rev-parse", ref)
                git(self.repo, "update-ref", ref, sha)
                self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
                git(self.repo, "update-ref", ref, original)
        self.assertEqual(summary(self.folder, self.row, 80)[0], "PASS")
        (self.selected / "package.tar").write_bytes(self.package(b"source"))
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")

    def test_cli_separates_history_review_and_eligibility(self):
        self.create()

        def invoke(*args):
            output = io.StringIO()
            argv = ["ci.evidence", "--config", str(self.home / "monitor.json"), *args, self.row["id"]]
            with patch("sys.argv", argv), redirect_stdout(output):
                return evidence_cli.main(), output.getvalue()

        with patch("ci.client.Jenkins.query", return_value=self.build) as query:
            code, display = invoke("--width", "80")
            self.assertEqual(code, 0)
            self.assertIn("Build PASS", display)
            self.assertNotIn("Promotion", display)
            query.assert_not_called()
            code, template = invoke("--requirements")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(template), review.requirements(self.context, self.snapshots))
            for mode in ("--promotion", "--promotion-only"):
                code, display = invoke(mode)
                self.assertEqual(code, 2)
                self.assertIn("Promotion BLOCKED", display)
            for width in (80, 120):
                code, display = invoke("--width", str(width), "--promotion", "--review-sha256", self.approved)
                self.assertEqual(code, 0)
                self.assertEqual(invoke("--width", str(width), "--promotion-only", "--review-sha256", self.approved),
                                 (code, display))
                lines = display.splitlines()
                self.assertEqual(lines[-1], "Promotion PASS")
                proof = json.loads(" ".join(lines[:-1]))
                self.assertEqual(proof["attempt"], self.row["id"])
                self.assertEqual(proof["review"], self.approved)
                self.assertLessEqual(max(map(len, display.splitlines())), width)
            self.document["manual"]["focusAndContrast"] = "FAIL"
            digest = self.save()
            for mode in ("--promotion", "--promotion-only"):
                code, display = invoke(mode, "--review-sha256", digest)
                self.assertEqual(code, 1)
                self.assertIn("Promotion FAIL", display)

    def test_stage_proofs_reject_missing_controls_before_jenkins_or_review(self):
        # Exercise the stage checks independently of manifests, receipts and review digests.
        folder = Path("combined")
        stages = [dict(id=name, report=name + ".json", sha256="d" * 64, durationMs=100) for name in STAGES]
        reports = {name: dict(exitCode=0, commandMs=10, notices=dict(react=0)) for name in STAGES}
        for name in ("quick", "build"):
            reports[name]["tasks"] = [":verifyModules"]
        for name in ("java", "build"):
            counts = dict(suites=2, tests=5, skipped=0, failures=0, errors=0)
            reports[name]["junit"] = dict(counts, flyway=True, gatewayBoundaryTests=4, modules={":": counts})
        reports["contract"]["checks"] = ["Matching client entries: 2"]
        reports["package"]["checks"] = ["Matching web package: index.html and assets: 2"]

        def read(path, digest):
            self.assertEqual(path.parent, folder)
            self.assertEqual(digest, "d" * 64)
            return reports[path.stem]

        def verify():
            return promotion.stage_proofs(folder, dict(stages=stages))

        with patch("ci.promotion.read_json", side_effect=read):
            self.assertIs(verify(), reports["package"])
            for name in ("quick", "build"):
                with self.subTest(stage=name), patch.dict(reports[name], tasks=[]), self.assertRaises(ValueError):
                    verify()
            for name in ("contract", "package"):
                with self.subTest(stage=name), patch.dict(reports[name], checks=[]), self.assertRaises(ValueError):
                    verify()
            # Mutate both suites together so equality cannot explain a rejection.
            for change in (dict(gatewayBoundaryTests=3), dict(flyway=False), dict(tests=6)):
                with (self.subTest(change=change), patch.dict(reports["java"]["junit"], change),
                      patch.dict(reports["build"]["junit"], change), self.assertRaises(ValueError)):
                    verify()
            self.assertIs(verify(), reports["package"])

    def test_reject_incomplete_architecture_or_browser_proof(self):
        self.create()
        manifest = read_json(self.selected / "manifest.json")
        other = browser_proof(self.package(b"source"))
        for index, key, value in ((0, "tasks", []), (1, "junit", {}), (5, "browser", other),
                                  (5, "browser", None), (2, "checks", [])):
            with self.subTest(key=key):
                stage = manifest["stages"][index]
                path = self.selected / stage["report"]
                original = read_json(path)
                stage["sha256"] = write_json(path, {**original, key: value})
                digest = write_json(self.selected / "manifest.json", manifest)
                # Rejection must occur while checking evidence, before the receipt or review hash.
                description = f"027 qualified {self.row['id']} {digest}"
                with patch.dict(self.build, description=description), patch("ci.promotion.terminal") as terminal:
                    self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
                    terminal.assert_not_called()
                stage["sha256"] = write_json(path, original)
                write_json(self.selected / "manifest.json", manifest)
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "PASS")

    def test_duplicate_documents_do_not_block_promotion(self):
        self.create(duplicates=".md")
        self.assertEqual(review.compare(self.document, self.context, self.snapshots)[0], "PASS")

    def test_ambiguous_typescript_moves_still_block_promotion(self):
        self.create(duplicates=".ts")
        with self.assertRaises(ValueError):
            review.compare(self.document, self.context, self.snapshots)

    def test_source_revision_cannot_replace_combined_inspection(self):
        self.create()
        report = self.document["reports"]["candidate"]["jetbrains"]
        self.assertEqual(report["revision"], self.context["testedSha"])
        self.assertNotEqual(report["revision"], self.row["sha"])
        report["revision"] = self.row["sha"]
        digest = self.save()
        self.assertNotEqual(digest, self.approved)
        document = review.read_review(self.home, self.row["id"], digest)
        with self.assertRaises(ValueError):
            review.compare(document, self.context, self.snapshots)
        self.assertEqual(promotion.decision(self.registry, self.row, digest)[0], "BLOCKED")

    def test_manual_scope_requires_explicit_independent_review(self):
        self.create()
        manual = self.document["manual"]
        manual.update(nativeZoom200=review.NOT_REQUIRED, screenReader=review.NOT_REQUIRED)
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "PASS")
        scoped = self.save()
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
        self.assertEqual(promotion.decision(self.registry, self.row, scoped)[0], "PASS")
        for key in review.OPTIONAL_CHECKS:
            with self.subTest(key=key), patch.dict(manual, {key: None}), self.assertRaises(ValueError):
                review.compare(self.document, self.context, self.snapshots)
            with self.subTest(key=key), patch.dict(manual, {key: "FAIL"}):
                expected = "FAIL" if key == "focusAndContrast" else "PASS"
                self.assertEqual(review.compare(self.document, self.context, self.snapshots)[0], expected)
        with patch.dict(manual, incompleteAxe=review.NOT_REQUIRED), self.assertRaises(ValueError):
            review.compare(self.document, self.context, self.snapshots)

    def test_review_coverage_and_regressions(self):
        self.create()
        before = self.document["reports"]["reference"]
        after = self.document["reports"]["candidate"]
        for tool, report in after.items():
            for key, value in (("complete", False), ("covered", []), ("profile", "0" * 64),
                               ("revision", self.row["target_sha"]), ("version", "stale"), ("fingerprint", "f" * 64)):
                with self.subTest(tool=tool, key=key), patch.dict(report, {key: value}), self.assertRaises(ValueError):
                    review.compare(self.document, self.context, self.snapshots)
        for key in self.document["context"]:
            with self.subTest(key=key), patch.dict(self.document["context"], {key: "SYNTHETIC_MARKER"}):
                with self.assertRaises(ValueError):
                    review.compare(self.document, self.context, self.snapshots)
        clear = dict(self.context, incompleteAxe=0)
        exemption = review.requirements(clear, self.snapshots)["manual"]["incompleteAxe"]
        self.assertEqual(exemption, review.NO_INCOMPLETE)
        with patch.dict(self.document["manual"], incompleteAxe=exemption):
            with self.assertRaises(ValueError):
                review.compare(self.document, self.context, self.snapshots)
            with patch.dict(self.document, context=clear):
                simulate_observations(self.document)
                self.assertEqual(review.compare(self.document, clear, self.snapshots)[0], "PASS")
        with patch.dict(self.document["manual"], screenReader="N/A"), self.assertRaises(ValueError):
            review.compare(self.document, self.context, self.snapshots)
        for key, value in (("maxTotal", 3), ("maxPerBranch", 2), ("crossAccess", 1), ("saturationEvents", 1)):
            with self.subTest(key=key), patch.dict(self.document["measurements"], {key: value}):
                with self.assertRaises(ValueError):
                    review.compare(self.document, self.context, self.snapshots)
        for key, value in (("residualResources", 1), ("leakedMarkers", 1)):
            with self.subTest(key=key), patch.dict(self.document["measurements"], {key: value}):
                self.assertEqual(review.compare(self.document, self.context, self.snapshots)[0], "FAIL")
        warning = dict(path="web/src/new.ts", severity="weak", rule="weak", symbol="value", context="SYNTHETIC_MARKER")
        after["jetbrains"]["findings"] = [warning]
        result, details = promotion.decision(self.registry, self.row, self.save())
        self.assertEqual(result, "PASS")
        self.assertNotIn("SYNTHETIC_MARKER", details)
        self.assertEqual(json.loads(details)["counts"]["jetbrains"]["new"], 1)
        alert, = json.loads(details)["counts"]["jetbrains"]["regressions"]
        self.assertRegex(alert["id"], "^[a-f0-9]{64}$")
        self.assertEqual(alert["severity"], "weak")
        before["jetbrains"]["findings"] = [dict(warning, path="web/src/old.ts")]
        result, details = promotion.decision(self.registry, self.row, self.save())
        self.assertEqual(result, "PASS")
        self.assertEqual(json.loads(details)["counts"]["jetbrains"]["unchanged"], 1)
        warning["severity"] = "warning"
        result, counts = review.compare(self.document, self.context, self.snapshots)
        self.assertEqual((result, counts["jetbrains"]["worsened"]), ("PASS", 1))
        warning["severity"] = "error"
        self.assertEqual(review.compare(self.document, self.context, self.snapshots)[0], "FAIL")

    def test_optional_inspection_and_detection_target(self):
        self.create()
        self.document["measurements"]["detectionMs"] = 60000
        for reports in self.document["reports"].values():
            del reports["jetbrains"]
        status, details = promotion.decision(self.registry, self.row, self.save())
        self.assertEqual(status, "PASS")
        self.assertTrue(json.loads(details)["recommendations"]["detectionOverTarget"])
        self.assertFalse(json.loads(details)["recommendations"]["ideReport"])
        for reports in self.document["reports"].values():
            del reports["javac"]
        self.assertEqual(promotion.decision(self.registry, self.row, self.save())[0], "BLOCKED")

    def test_source_only_exemption_never_waives_inspection(self):
        self.create(target=False)
        self.assertEqual(self.context["referenceExemption"], review.NO_TARGET)
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "PASS")
        del self.document["reports"]["candidate"]["jetbrains"]
        self.assertEqual(promotion.decision(self.registry, self.row, self.save())[0], "PASS")
        del self.document["reports"]["candidate"]["typescript"]
        self.assertEqual(promotion.decision(self.registry, self.row, self.save())[0], "BLOCKED")
        with self.registry.transaction() as db:
            db.execute("DROP INDEX automatic")
            db.execute("CREATE UNIQUE INDEX automatic ON attempts(repo,ref,sha) WHERE parent IS NULL")
            for name in ("target_ref", "target_sha", "pipeline"):
                db.execute("ALTER TABLE attempts DROP COLUMN " + name)
            db.execute("PRAGMA user_version=4")
        migrated = Registry(self.registry.config)
        row, = migrated.history()
        self.assertEqual(row["pipeline"], "026")
        for version in (1, 2):
            with self.subTest(version=version):
                path = self.folder / "manifest.json"
                data = read_json(path)
                data.update(pipeline="026", version=version)
                for stage in data["stages"]:
                    stage.pop("criterion", None)
                    stage.pop("command", None)
                    report = read_json(self.folder / stage["report"])
                    report.pop("context", None)
                    stage["sha256"] = write_json(self.folder / stage["report"], report)
                write_json(path, data)
                original = path.read_bytes()
                self.assertEqual(summary(self.folder, row, 80)[0], "PASS")
                self.assertEqual(promotion.decision(migrated, row, self.approved)[0], "BLOCKED")
                self.assertEqual(path.read_bytes(), original)
