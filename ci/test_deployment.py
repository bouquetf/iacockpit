"""Exercise the host watcher with a disposable registry and a simulated runtime."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import hashlib
from io import StringIO
from threading import Barrier, Event
import unittest
from unittest.mock import Mock, patch

from ci import deployment, evidence, promotion, review, service
from ci.measure import git
from ci.registry import Registry
from ci.test_broker import PromotionFixture


class SimulatedRuntime:
    def __init__(self):
        self.instances = {}
        self.starts = []
        self.health = Mock(return_value=True)
        self.version = Mock(return_value=True)
        self.smoke = Mock(return_value=True)

    def start(self, candidate, package):
        if candidate.attempt in self.instances:
            raise AssertionError("Duplicate instance")
        self.starts.append(candidate)
        port = 20000 + len(self.starts)
        self.instances[candidate.attempt] = dict(port=port, network=f"net-{port}", volume=f"data-{port}",
                                                 sentinel=candidate.ref, package=package)
        return f"http://127.0.0.1:{port}"

    def remove(self, candidate):
        self.instances.pop(candidate.attempt, None)


class DeploymentTests(PromotionFixture, unittest.TestCase):
    def setUp(self):
        self.runtime = SimulatedRuntime()

    def promote(self, digest, mode="--promotion"):
        argv = ["ci.evidence", "--config", str(self.home / "monitor.json"), mode,
                "--review-sha256", digest, self.row["id"]]
        with (patch("sys.argv", argv), redirect_stdout(StringIO()),
              patch("ci.client.Jenkins.query", return_value=self.build)):
            return evidence.main()

    def queue(self):
        (self.home / "test-runtime.json").write_text("{}")
        self.assertEqual(self.promote(self.approved), 0)

    def process(self):
        return deployment.process(self.registry, self.runtime)

    def configure_test(self):
        image = "sha256:" + "a" * 64
        (self.home / "test-runtime.json").write_text('{"image":"' + image + '"}')

    def test_promotion_only_never_queues_or_approves_configured_test(self):
        self.create()
        self.configure_test()
        with patch.object(deployment, "configured") as configured:
            self.assertEqual(self.promote(self.approved, "--promotion-only"), 0)
            configured.assert_not_called()
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.assertEqual(deployment.history(self.registry), [])
        self.assertFalse(self.runtime.starts)
        self.assertEqual(self.promote(self.approved), 0)
        self.assertEqual(len(deployment.history(self.registry)), 1)

    def test_watcher_requires_independent_digest_and_recovers_after_interruption(self):
        self.create()
        self.assertEqual(self.promote(self.approved, "--approve-test"), 2)
        (self.home / "test-runtime.json").write_text("{}")
        self.assertEqual(self.promote(self.approved, "--approve-test"), 2)
        self.configure_test()
        for digest in ("", "private-marker", "f" * 64, self.approved + "0"):
            self.assertEqual(self.promote(digest, "--approve-test"), 2)
        self.registry.client.query.reset_mock()
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.registry.client.query.assert_not_called()
        self.assertFalse(self.runtime.starts)
        self.assertEqual(self.promote(self.approved, "--approve-test"), 0)
        self.assertEqual(deployment.history(self.registry), [])
        self.registry = Registry(self.registry.config)
        self.registry.client.query = Mock(return_value=self.build)
        for path in (self.file, self.selected / "manifest.json", self.selected / "package.tar"):
            with self.subTest(path=path.name):
                data = path.read_bytes()
                path.write_bytes(data + b"private-marker")
                errors = StringIO()
                with redirect_stderr(errors):
                    self.assertEqual(service.scan(self.registry, self.runtime), 1)
                self.assertNotIn("private-marker", errors.getvalue())
                self.assertEqual(deployment.history(self.registry), [])
                self.assertFalse(self.runtime.starts)
                path.write_bytes(data)
        with patch.object(deployment, "process", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                service.scan(self.registry, self.runtime)
        pending, = deployment.history(self.registry)
        self.assertEqual(pending["status"], "PENDING")
        self.registry = Registry(self.registry.config)
        self.registry.client.query = Mock(return_value=self.build)
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        active, = deployment.history(self.registry)
        self.assertEqual(active["status"], "ACTIVE")
        first, = self.runtime.starts
        self.assertEqual(first.review_sha256, self.approved)
        self.assertEqual(first.manifest_sha256, self.context["manifestSha256"])
        self.assertEqual(first.package_sha256, self.context["packageSha256"])
        self.assertEqual(self.runtime.instances[first.attempt]["package"], self.package(b"combined"))
        self.registry.client.query.reset_mock()
        self.assertEqual(self.promote(self.approved, "--approve-test"), 0)
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.registry.client.query.assert_not_called()
        self.assertEqual(self.runtime.starts, [first])

    def test_review_failure_and_conflicting_replacement_do_not_block_other_refs(self):
        self.create(target=False)
        self.configure_test()
        self.document["manual"]["focusAndContrast"] = "FAIL"
        failed = self.save()
        self.assertEqual(self.promote(failed, "--approve-test"), 0)
        self.document["manual"]["focusAndContrast"] = "PASS"
        replacement = self.save()
        self.assertEqual(self.promote(replacement, "--approve-test"), 2)
        self.assertEqual(self.promote(replacement), 2)
        self.document["manual"]["focusAndContrast"] = "FAIL"
        self.assertEqual(self.save(), failed)
        original = self.build
        ref = "refs/heads/review"
        git(self.repo, "update-ref", ref, self.row["sha"])
        self.qualify(ref, self.row["sha"], number=43)
        self.registry.client.query.side_effect = lambda path: original if "/42/" in path else self.build
        self.assertEqual(self.promote(self.approved, "--approve-test"), 0)
        with redirect_stderr(StringIO()):
            self.assertEqual(service.scan(self.registry, self.runtime), 1)
        active, = deployment.history(self.registry)
        self.assertEqual((active["ref"], active["status"]), (ref, "ACTIVE"))
        self.registry.client.query.reset_mock()
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.registry.client.query.assert_not_called()

    def test_conflicting_deposits_during_reconciliation_keep_the_first_commit(self):
        self.create(target=False)
        self.configure_test()
        with self.registry.transaction() as db:
            db.execute("UPDATE attempts SET status='running', result=NULL WHERE id=?", (self.row["id"],))
        running, = self.registry.history()
        read = review.read_review
        loaded, resume = Event(), Event()

        def delayed_read(root, attempt, digest):
            document = read(root, attempt, digest)
            if digest == self.approved:
                loaded.set()
                self.assertTrue(resume.wait(15))
            return document

        with patch.object(review, "read_review", side_effect=delayed_read), ThreadPoolExecutor(max_workers=1) as pool:
            late = pool.submit(deployment.approve_test, self.registry, running, self.approved)
            try:
                self.assertTrue(loaded.wait(15))
                self.document["measurements"]["detectionMs"] += 1
                approved = self.save()
                self.assertEqual(self.promote(approved, "--approve-test"), 0)
            finally:
                resume.set()
            with self.assertRaises(ValueError):
                late.result()
        self.registry.client.lookup = Mock(return_value=[])
        self.registry.client.query.reset_mock()
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.registry.client.query.assert_not_called()
        self.assertEqual(deployment.history(self.registry), [])
        self.registry.client.lookup.return_value = [(running, "finished", self.row["url"], "SUCCESS")]
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        active, = deployment.history(self.registry)
        self.assertEqual((active["status"], active["review_sha256"]), ("ACTIVE", approved))

    def test_watcher_race_does_not_retry_a_failed_start(self):
        self.create(target=False)
        self.configure_test()
        self.assertEqual(self.promote(self.approved, "--approve-test"), 0)
        self.runtime.health.return_value = False
        barrier = Barrier(2, timeout=30)
        enqueue = deployment.enqueue_pass

        def replay(*args, **kwargs):
            barrier.wait()
            return enqueue(*args, **kwargs)

        with (patch.object(deployment, "enqueue_pass", side_effect=replay), redirect_stderr(StringIO()),
              ThreadPoolExecutor(max_workers=2) as pool):
            scans = [pool.submit(service.scan, self.registry, self.runtime) for _ in range(2)]
            self.assertEqual(sorted(scan.result() for scan in scans), [0, 1])
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        self.assertEqual(len(self.runtime.starts), 1)
        self.assertFalse(self.runtime.instances)
        self.assertEqual(deployment.history(self.registry)[0]["status"], "FAILED")

    def test_retry_admitted_during_review_invalidates_the_result(self):
        self.create(target=False)
        self.configure_test()
        self.assertEqual(self.promote(self.approved, "--approve-test"), 0)

        def supersede(path):
            self.registry.retry(self.row["id"])
            return self.build

        self.registry.client.query.side_effect = supersede
        with redirect_stderr(StringIO()):
            self.assertEqual(service.scan(self.registry, self.runtime), 1)
        self.assertEqual(deployment.history(self.registry), [])
        self.assertFalse(self.runtime.starts)

    def test_only_configured_explicit_pass_queues_the_combined_package(self):
        self.create()
        self.assertEqual(self.promote(self.approved), 0)
        self.assertEqual(deployment.history(self.registry), [])
        (self.home / "test-runtime.json").write_text("{}")
        self.assertEqual(self.promote("f" * 64), 2)
        self.assertEqual(deployment.history(self.registry), [])
        self.assertEqual(self.promote(self.approved), 0)
        item, = deployment.history(self.registry)
        self.assertEqual(item["status"], "PENDING")
        self.assertEqual(item["phase"], "combined")
        self.assertEqual(service.scan(self.registry, self.runtime), 0)
        first, = self.runtime.starts
        self.assertEqual(self.runtime.instances[first.attempt]["package"], self.package(b"combined"))
        self.assertEqual(first.tested_sha, self.context["testedSha"])
        self.assertEqual(first.package_sha256, hashlib.sha256(self.package(b"combined")).hexdigest())
        self.queue()
        self.assertTrue(self.process())
        self.assertEqual(self.runtime.starts, [first])
        self.registry.client.query.side_effect = OSError()
        self.assertTrue(self.process())
        item, = deployment.history(Registry(self.registry.config))
        self.assertEqual((item["status"], item["url"]), ("ACTIVE", "http://127.0.0.1:20001"))

    def test_isolated_branches_and_serialized_replay(self):
        self.create(target=False)
        self.queue()

        def replay(candidate, url):
            self.assertTrue(deployment.process(Registry(self.registry.config), self.runtime))
            return True

        self.runtime.version.side_effect = replay
        self.assertTrue(self.process())
        self.assertEqual(len(self.runtime.starts), 1)
        ref = "refs/heads/review"
        git(self.repo, "update-ref", ref, self.row["sha"])
        self.qualify(ref, self.row["sha"])
        self.queue()
        self.assertTrue(self.process())
        first, second = self.runtime.instances.values()
        for field in ("port", "network", "volume", "sentinel"):
            self.assertNotEqual(first[field], second[field])
        self.assertEqual(second["package"], self.package(b"source"))
        self.assertEqual([item["status"] for item in deployment.history(self.registry)], ["ACTIVE"] * 2)

    def test_failed_checks_preserve_the_active_package_and_allow_explicit_retry(self):
        self.create(target=False)
        self.queue()
        self.assertTrue(self.process())
        healthy, = deployment.history(self.registry)
        resources = self.runtime.instances.copy()
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        for probe in ("health", "version", "smoke"):
            with self.subTest(probe=probe):
                self.queue()
                check = getattr(self.runtime, probe)
                check.side_effect = OSError("private-marker")
                self.assertFalse(self.process())
                current, failed = deployment.history(self.registry)
                self.assertEqual(current, healthy)
                self.assertEqual(self.runtime.instances, resources)
                self.assertEqual(failed["status"], "FAILED")
                self.assertEqual(failed["reason"], probe.capitalize() + " check failed")
                self.assertNotIn("private-marker", str(failed))
                check.side_effect = None
        self.queue()
        self.assertTrue(self.process())
        self.assertEqual(set(self.runtime.instances), {self.row["id"]})
        self.assertEqual([item["status"] for item in deployment.history(self.registry)], ["RETIRED", "ACTIVE"])

    def test_replayed_pass_survives_failed_cleanup_and_restarts_once(self):
        self.create(target=False)
        self.queue()
        self.runtime.health.return_value = False
        with patch.object(self.runtime, "remove", side_effect=OSError()):
            self.assertFalse(self.process())
            failed, = deployment.history(self.registry)
            self.assertEqual((failed["status"], failed["cleanup"]), ("FAILED", 1))
            self.runtime.health.return_value = True
            self.queue()
            self.queue()
            self.assertFalse(self.process())
            self.assertEqual(len(self.runtime.starts), 1)
        self.registry = Registry(self.registry.config)
        self.registry.client.query = Mock(return_value=self.build)
        with patch.object(self.runtime, "remove", wraps=self.runtime.remove) as remove:
            self.assertTrue(self.process())
            self.assertTrue(self.process())
            remove.assert_called_once_with(self.runtime.starts[0])
        self.assertEqual(len(self.runtime.starts), 2)
        active, = deployment.history(self.registry)
        self.assertEqual((active["status"], active["cleanup"], active["url"]),
                         ("ACTIVE", 0, "http://127.0.0.1:20002"))

    def test_removed_ref_does_not_block_an_authorized_branch(self):
        self.create(target=False)
        self.queue()
        self.runtime.health.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.process()
        self.runtime.health.side_effect = None
        orphan, = self.runtime.starts
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        self.queue()
        ref = "refs/heads/review"
        git(self.repo, "update-ref", ref, self.row["sha"])
        self.qualify(ref, self.row["sha"])
        self.queue()
        self.registry = Registry(replace(self.registry.config, refs=(ref,)))
        self.registry.client.query = Mock(return_value=self.build)
        with patch.object(self.runtime, "remove", side_effect=OSError()):
            self.assertFalse(self.process())
        self.assertEqual([item.ref for item in self.runtime.starts], [orphan.ref, ref])
        self.assertTrue(self.process())
        self.assertEqual(set(self.runtime.instances), {self.row["id"]})
        self.assertEqual([item["status"] for item in deployment.history(self.registry)],
                         ["FAILED", "FAILED", "ACTIVE"])
        self.assertEqual(deployment.history(self.registry, pending=True), [])

    def test_recover_after_interruption_and_failed_cleanup(self):
        self.create(target=False)
        self.queue()
        self.runtime.health.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.process()
        interrupted, = deployment.history(self.registry)
        self.assertEqual(interrupted["status"], "STARTING")
        self.registry = Registry(self.registry.config)
        self.registry.client.query = Mock(return_value=self.build)
        self.runtime.health.side_effect = None
        with patch.object(self.runtime, "remove", side_effect=OSError()):
            self.assertFalse(self.process())
        self.assertTrue(self.process())
        self.assertEqual(set(self.runtime.instances), {self.row["id"]})
        self.assertEqual(deployment.history(self.registry)[0]["status"], "ACTIVE")

    def test_superseded_during_smoke_even_when_retry_keeps_the_same_sha(self):
        self.create(target=False)
        self.queue()

        def retry(candidate, url):
            self.registry.retry(candidate.attempt)
            return True

        self.runtime.smoke.side_effect = retry
        self.assertFalse(self.process())
        self.assertFalse(self.runtime.instances)
        self.queue()
        self.assertFalse(self.process())
        self.assertEqual(len(self.runtime.starts), 1)

    def test_late_success_cannot_replace_newer_active_retry(self):
        self.create(target=False)
        old = self.row, self.build, self.approved
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        self.queue()
        self.assertTrue(self.process())
        healthy, = deployment.history(self.registry)
        self.row, self.build, self.approved = old
        self.queue()
        self.assertFalse(self.process())
        current, failed = deployment.history(self.registry)
        self.assertEqual(current, healthy)
        self.assertEqual(failed["status"], "FAILED")
        self.assertEqual(set(self.runtime.instances), {healthy["attempt"]})
        self.assertEqual(len(self.runtime.starts), 1)

    def test_reject_unsafe_addresses_before_probes_and_resume_cleanup(self):
        self.create(target=False)
        for url in ("http://0.0.0.0:8010", f"http://127.0.0.1:{self.registry.config.port}",
                    "http://127.0.0.1:8000/private-marker"):
            with self.subTest(url=url):
                self.queue()
                with (patch.object(self.runtime, "start", return_value=url),
                      patch.object(self.runtime, "remove", side_effect=OSError())):
                    self.assertFalse(self.process())
                failed, = deployment.history(self.registry)
                self.assertEqual((failed["status"], failed["cleanup"]), ("FAILED", 1))
                self.assertNotIn(url, str(failed))
                self.runtime.health.assert_not_called()
                self.assertTrue(self.process())
                self.assertEqual(deployment.history(self.registry)[0]["cleanup"], 0)

    def test_recheck_git_after_smoke(self):
        self.create(target=False)
        self.queue()

        def advance(candidate, url):
            git(self.repo, "update-ref", candidate.ref, git(self.repo, "rev-parse", "HEAD~1"))
            return True

        self.runtime.smoke.side_effect = advance
        self.assertFalse(self.process())
        self.assertFalse(self.runtime.instances)
        self.assertEqual(deployment.history(self.registry)[0]["status"], "FAILED")

    def test_published_target_moves_during_smoke_then_requires_a_new_review(self):
        self.create(synchronized=True)
        self.queue()
        self.assertTrue(self.process())
        healthy, = deployment.history(self.registry)
        resources = self.runtime.instances.copy()
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        self.queue()
        old_review = self.approved

        def advance(_candidate, _url):
            git(self.origin, "commit", "--allow-empty", "-m", "New target")
            return True

        self.runtime.smoke.side_effect = advance
        self.assertFalse(self.process())
        current, failed = deployment.history(self.registry)
        self.assertEqual(current, healthy)
        self.assertEqual(failed["status"], "FAILED")
        self.assertEqual(self.runtime.instances, resources)
        self.assertEqual(self.promote(old_review), 2)
        self.runtime.smoke.side_effect = None
        self.qualify(self.row["ref"], self.row["sha"], number=44)
        self.assertEqual(self.promote(old_review), 2)
        self.queue()
        self.assertTrue(self.process())
        self.assertEqual(set(self.runtime.instances), {self.row["id"]})

    def test_published_retry_invalidates_previous_target_review_before_next_scan(self):
        self.create(synchronized=True)
        parent = self.row
        git(self.origin, "commit", "--allow-empty", "-m", "New target")
        self.qualify(parent["ref"], parent["sha"], number=43)
        verdict, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(verdict, "PASS")
        git(self.origin, "update-ref", parent["target_ref"], parent["target_sha"])
        self.registry.retry(parent["id"])
        git(self.origin, "update-ref", self.row["target_ref"], self.row["target_sha"])
        promotion.tips(self.registry.config, self.row)
        with self.subTest("review"):
            self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "BLOCKED")
        with self.subTest("previous decision"), self.assertRaises(ValueError):
            deployment.enqueue_pass(self.registry, self.row, details)
        self.assertEqual(deployment.history(self.registry), [])

    def test_returning_target_requires_new_evidence_and_review(self):
        self.create(synchronized=True)
        self.queue()
        self.assertTrue(self.process())
        healthy, = deployment.history(self.registry)
        first, build, approval = self.row, self.build, self.approved
        verdict, details = promotion.decision(self.registry, first, approval)
        self.assertEqual(verdict, "PASS")
        previous = [(first, build, approval, self.selected)]
        ref, sha = first["ref"], first["sha"]
        git(self.origin, "commit", "--allow-empty", "-m", "New target")
        self.qualify(ref, sha, number=43)
        self.queue()
        previous.append((self.row, self.build, self.approved, self.selected))
        git(self.origin, "update-ref", first["target_ref"], first["target_sha"])
        promotion.tips(self.registry.config, first)
        with patch.object(self.registry.client, "query", return_value=build):
            self.assertEqual(promotion.decision(self.registry, first, approval)[0], "BLOCKED")
        with self.assertRaises(ValueError):
            deployment.enqueue_pass(self.registry, first, details)
        self.qualify(ref, sha, number=44)
        self.assertIsNone(self.row["parent"])
        self.assertEqual(self.row["target_sha"], first["target_sha"])
        with self.registry.transaction(False) as db:
            self.assertEqual(deployment.current_attempt(db, ref), self.row)
        self.assertFalse(self.process())
        current, failed = deployment.history(self.registry)
        self.assertEqual(current, healthy)
        self.assertEqual(failed["status"], "FAILED")
        manifest = self.selected / "manifest.json"
        original = manifest.read_bytes()
        for row, build, digest, folder in previous:
            with patch.object(self.registry.client, "query", return_value=build):
                self.assertEqual(promotion.decision(self.registry, row, digest)[0], "BLOCKED")
            self.assertEqual(self.promote(digest), 2)
            manifest.write_bytes((folder / "manifest.json").read_bytes())
            self.assertEqual(self.promote(self.approved), 2)
            manifest.write_bytes(original)
        self.assertEqual(set(self.runtime.instances), {healthy["attempt"]})
        self.queue()
        self.assertTrue(self.process())
        self.assertEqual(set(self.runtime.instances), {self.row["id"]})

    def test_unavailable_origin_at_activation_preserves_last_healthy_instance(self):
        self.create(synchronized=True)
        self.queue()
        self.assertTrue(self.process())
        healthy, = deployment.history(self.registry)
        resources = self.runtime.instances.copy()
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        self.queue()

        def disconnect(_candidate, _url):
            self.origin.rename(self.home / "unavailable")
            return True

        self.runtime.smoke.side_effect = disconnect
        self.assertFalse(self.process())
        current, failed = deployment.history(self.registry)
        self.assertEqual(current, healthy)
        self.assertEqual((failed["status"], failed["cleanup"]), ("FAILED", 0))
        self.assertEqual(self.runtime.instances, resources)

    def test_cannot_record_a_review_after_target_advances_between_scans(self):
        self.create(synchronized=True)
        self.configure_test()
        git(self.origin, "commit", "--allow-empty", "-m", "New target")
        self.assertEqual(self.promote(self.approved, "--approve-test"), 2)
        with self.registry.transaction(False) as db:
            self.assertIsNone(db.execute("SELECT 1 FROM sqlite_master WHERE name='test_reviews'").fetchone())
        self.assertEqual(deployment.history(self.registry), [])

    def test_git_outage_preserves_active_and_resumes_retired_cleanup_once(self):
        self.create(synchronized=True)
        self.queue()
        self.assertTrue(self.process())
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        self.queue()
        with patch.object(self.runtime, "remove", side_effect=OSError()):
            self.assertFalse(self.process())
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=44)
        self.queue()
        before = deployment.history(self.registry)
        self.assertEqual([(item["status"], item["cleanup"]) for item in before],
                         [("RETIRED", 1), ("ACTIVE", 0), ("PENDING", 0)])
        resources = self.runtime.instances.copy()
        retired, active = self.runtime.starts
        self.assertEqual(set(resources), {retired.attempt, active.attempt})
        unavailable = self.home / "unavailable"
        self.origin.rename(unavailable)
        self.registry.reconcile = Mock()
        with patch.object(self.runtime, "remove", wraps=self.runtime.remove) as remove:
            for _ in range(2):
                self.assertEqual(service.scan(self.registry, self.runtime), 1)
                self.assertEqual(deployment.history(self.registry), before)
                self.assertEqual(self.runtime.instances, resources)
                remove.assert_not_called()
            unavailable.rename(self.origin)
            git(self.origin, "commit", "--allow-empty", "-m", "Supersede pending promotion")
            self.assertEqual(service.scan(self.registry, self.runtime), 1)
            self.assertEqual(service.scan(self.registry, self.runtime), 0)
            remove.assert_called_once_with(retired)
        self.assertEqual(self.runtime.starts, [retired, active])
        self.assertEqual(self.runtime.instances, {active.attempt: resources[active.attempt]})
        old, current, failed = deployment.history(self.registry)
        self.assertEqual((old["status"], old["cleanup"]), ("RETIRED", 0))
        self.assertEqual(current, before[1])
        self.assertEqual(failed["status"], "FAILED")
        self.assertFalse(deployment.history(self.registry, pending=True))

    def test_incomplete_package_and_altered_manifests_despite_jenkins_success(self):
        self.create()
        for path in (self.selected / "package.tar", self.folder / "manifest.json", self.selected / "manifest.json"):
            with self.subTest(path=path):
                self.queue()
                data = path.read_bytes()
                path.write_bytes(data[:-512] if path.suffix == ".tar" else data + b" ")
                self.assertFalse(self.process())
                self.assertFalse(self.runtime.starts)
                self.assertEqual(self.promote(self.approved), 2)
                path.write_bytes(data)
        self.queue()

        def change(candidate, url):
            (self.selected / "manifest.json").write_bytes(b"{}")
            return True

        self.runtime.smoke.side_effect = change
        self.assertFalse(self.process())
        self.assertFalse(self.runtime.instances)
