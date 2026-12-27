"""Regression tests for the trusted broker."""

import hashlib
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

from .broker import Broker, Lane, Request
from .client import parameters
from .evidence import (REPLACE_TIMEOUT, Evidence, inspect_log, read_json, summary, verify_manifest,
                       verify_package, verdict, write_json)
from .measure import fixture, git
from .registry import Registry
from .runner.prepare import TRUST
from .runner.probe import STAGES
from .snapshot import snapshot, validate_path
from .source import Config
from .test_python_checks import proof


def copy_fixture(repo):
    entries = subprocess.check_output(["git", "ls-tree", "-r", "-t", TRUST], timeout=10)
    root = subprocess.check_output(["git", "rev-parse", TRUST + "^{tree}"], timeout=10).strip()
    ids = {line.split(b" ", 2)[2].split(b"\t")[0] for line in entries.splitlines()}
    pack = subprocess.check_output(["git", "pack-objects", "--stdout"], timeout=30,
                                   input=b"\n".join([TRUST.encode(), root, *ids]) + b"\n")
    subprocess.run(["git", "index-pack", "--stdin"], cwd=repo, input=pack,
                   check=True, stdout=subprocess.DEVNULL, timeout=30)
    (repo / ".git/shallow").write_text(TRUST + "\n", encoding="ascii")
    git(repo, "update-ref", "refs/heads/main", TRUST)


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


class AdmissionTests(unittest.TestCase):
    def test_job_name_protocol(self):
        for job in ("j", "j" * 64, "master", "main", "review", "A_0-z", "j" * 65, "", "a.b"):
            message = " ".join(("026", "agent1", job, "42", "a" * 32, "quick", "1798050000"))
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
                message = f"026 agent1 main 42 {row['id']} quick 1234567890"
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
            message = f"026 agent1 main 42 {row['id']} package {int(time.time())}"
            request = Request.parse("agent1", message)
            lane.mail.read = Mock(return_value=message)

            def reply(received, status, duration):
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
                    write_json(session.evidence.path / "manifest.json", dict(session.data, agent="agent2"))
                if case == "cleanup":
                    session.close.side_effect = OSError()
                registry.client.query = Mock(return_value=ended, side_effect=OSError() if case == "offline" else None)
                lane.mail.read = Mock(return_value="")
                lane.mail.reply = Mock()
                stop = Mock()
                stop.is_set.return_value = False

                with patch("ci.broker.time") as clock:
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
                    request = Request("agent1", "main", 43, "b" * 32, "quick", int(time.time()))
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
            registry.record(registry.history()[-1], "running", registry.client.url + "/job/main/43/")
            second = registry.history()[-1]
            sent = int(time.time())
            key = f"026 agent1 main 43 {attempt} quick"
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
                if path.startswith("/job/main/43/"):
                    return current
                self.assertTrue(path.startswith("/job/main/42/"))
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
                fresh.data["testedSha"] = second["sha"]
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
                registry.record(registry.history()[-1], "running", registry.client.url + f"/job/main/{number}/")
                return registry.history()[-1], f"026 {agent} main {number} {attempt} quick {sent}"

            second, message = admit("agent2", 43, "b" * 40)
            other.mail.read = Mock(return_value=message)
            runner = sandbox.return_value
            sandbox.side_effect = lambda owner, fresh: Mock(evidence=fresh, data=fresh.data, run=runner.run,
                                                            close=runner.close)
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
        message = "026 agent1 main 43 " + "c" * 32 + " quick 1234567890"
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
        lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), "BLOCKED", 0)

    @staticmethod
    def admitted_build(folder):
        _, path = fixture(Path(folder))
        registry = Registry(Config.read(path))
        registry.client.submit = Mock(return_value=("queued", None))
        attempt, _ = registry.admit("refs/heads/main", TRUST)
        registry.record(registry.history()[0], "running", registry.client.url + "/job/main/42/")
        row, = registry.history()
        broker = Broker(registry, "ci026-test", "sha256:" + "a" * 64)
        broker.recover()
        target = broker.root / attempt
        evidence = Evidence(target, row, "agent1", 42, broker.image)
        evidence.data["testedSha"] = TRUST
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
                message = f"026 agent1 main 42 {row['id']} {stage} 1234567890"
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
                lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), status, 125)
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
            registry.record(queued, "running", registry.client.url + "/job/main/43/")
            active = next(item for item in registry.history() if item["id"] == retry)
            fresh = Evidence(broker.root / retry, active, "agent2", 43, broker.image)
            fresh.data["testedSha"] = TRUST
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
                self.assertFalse(archive.exists())
                self.assertFalse(pending.exists())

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
            message = f"026 agent1 main 42 {row['id']} quick {int(time.time())}"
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
            self.assertLess(output.index("PermissionError"), output.index("FileExistsError"))
            check_disclosure(output, ("private", folder))
            lane.mail.reply.assert_called_once_with(Request.parse("agent1", message), "BLOCKED", 0)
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
            status, display = summary(target, row, 80)
            self.assertEqual(status, "BLOCKED")
            self.assertIn("package BLOCKED 123 ms interrupted", display)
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
            legacy["version"] = 1
            old = json.loads(content)
            del old["python"]
            legacy["stages"][0]["sha256"] = write_json(report, old)
            write_json(manifest, legacy)
            self.assertEqual(verify_manifest(target, row)["version"], 1)
            write_json(manifest, dict(legacy, version=2))
            reject("missing Python proof")
            report.write_bytes(content)
            for field, value in (("ref", "refs/heads/review"), ("parent", "b" * 32), ("build", 43)):
                write_json(manifest, {**json.loads(original), field: value})
                reject(field)
            for field, value in (("stage", "web"), ("status", "FAIL"), ("durationMs", 6),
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
        key = "026 agent1 main 42 " + "a" * 32
        valid = key + " quick 1800000000"
        self.assertEqual(Request.parse("agent1", valid).stage, "quick")
        for message in (valid.replace("agent1", "agent2"), valid + " extra", valid.replace("quick", "run"),
                        valid.replace("main", "../job"), valid.replace("42", "0")):
            with self.assertRaises(ValueError):
                Request.parse("agent1", message)

    @patch("ci.broker.cleanup")
    def test_registry_active_stage_and_recovery(self, cleanup):
        with tempfile.TemporaryDirectory() as folder:
            _, path = fixture(Path(folder))
            registry = Registry(Config.read(path))
            registry.client.submit = Mock(return_value=("queued", None))
            attempt, _ = registry.admit("refs/heads/main", TRUST)
            key = "026 agent1 main 42 " + attempt + " quick"
            request = Request.parse("agent1", key + " 1800000000")
            with self.assertRaises(ValueError):
                request.active(registry)
            row, = registry.history()
            registry.record(row, "running", registry.client.url + "/job/main/42/")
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
