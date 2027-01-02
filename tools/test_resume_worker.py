"""Exercise the local handoff with synthetic control decisions and a stub agent."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from tools import resume_worker as worker, test_resume_story as fixtures
else:
    import resume_worker as worker
    import test_resume_story as fixtures


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.codex = self.home / "fake"
        self.ready = {"story": "079", "status": "ready", "reason": "verified"}
        self.claim = dict(self.ready, status="claimed", token="a" * 32)
        self.wait = {"story": "075", "status": "waiting", "reason": "external_pending"}
        self.call = self.enterContext(patch.object(worker, "call"))
        self.scope = self.enterContext(patch.object(worker.resume, "handoff_scope", return_value={
            "run": "run-one", "story": "079", "cycle": "001", "revision": "a" * 40,
            "wait": "event-one", "dependency": "075", "proof": [1, "b" * 40]}))
        self.finish = self.enterContext(patch.object(worker.resume, "finish"))
        self.run = self.enterContext(patch.object(worker, "run"))

    def states(self):
        raw = (self.home / "status.json").read_text(encoding="utf-8")
        self.assertNotIn(self.claim["token"], raw)
        return json.loads(raw)["stories"]

    def test_only_a_claim_launches_the_agent_and_records_its_result(self):
        self.call.side_effect = [[self.wait, self.ready], [self.claim], []]

        def execute(argv, timeout):
            self.assertEqual(argv[:4], [str(self.codex), "exec", "--sandbox", "workspace-write"])
            self.assertIn("#079", argv[-1])
            self.assertIn(json.dumps(self.scope.return_value, sort_keys=True), argv[-1])
            self.assertNotIn("#075", argv[-1])
            self.assertGreater(timeout, 0)
            Path(argv[argv.index("--output-last-message") + 1]).write_text('{"outcome":"completed"}')

        self.run.side_effect = execute
        worker.tick(self.home, self.codex)
        self.run.assert_called_once()
        self.finish.assert_called_once_with(self.home / "state.sqlite", "079", self.claim["token"], "completed")
        self.assertEqual(self.states()["075"]["status"], "waiting")
        self.assertEqual(self.states()["079"]["status"], "completed")

    def test_lost_race_and_stop_never_launch(self):
        self.call.side_effect = [[self.ready], [dict(self.ready, status="reserved")], [self.ready]]
        worker.tick(self.home, self.codex)
        (self.home / "STOP").touch()
        worker.tick(self.home, self.codex)
        self.run.assert_not_called()
        self.assertEqual(self.call.call_count, 3)

    def test_uncertain_agent_outcome_keeps_reservation(self):
        self.call.side_effect = [[self.ready], [self.claim]]
        self.run.side_effect = subprocess.TimeoutExpired("fake", 10)
        worker.tick(self.home, self.codex)
        self.assertEqual(self.call.call_count, 2)
        self.assertEqual(self.states()["079"]["reason"], "check-reservation")

    def test_invalidated_reservation_never_reaches_agent(self):
        self.call.side_effect = [[self.ready], [self.claim]]
        self.scope.side_effect = ValueError("Replaced policy")
        worker.tick(self.home, self.codex)
        self.run.assert_not_called()
        self.finish.assert_not_called()

    def test_stop_after_claim_reports_outstanding_reservation(self):
        def stop(*args):
            (self.home / "STOP").touch()
            return [self.claim]

        self.call.side_effect = lambda *args: [self.ready] if args[1] == "check" else stop()
        worker.tick(self.home, self.codex)
        self.assertEqual(self.states()["079"]["status"], "reserved")
        self.run.assert_not_called()
        self.finish.assert_not_called()

    def test_ambiguous_result_never_completes(self):
        self.call.side_effect = [[self.ready], [self.claim]]

        def execute(argv, timeout):
            result = Path(argv[argv.index("--output-last-message") + 1])
            result.write_text('{"outcome":"blocked","outcome":"completed"}')

        self.run.side_effect = execute
        worker.tick(self.home, self.codex)
        self.finish.assert_not_called()
        self.assertEqual(self.states()["079"]["reason"], "check-reservation")

    def test_master_refresh_never_forces_a_claim(self):
        self.call.side_effect = [[dict(self.wait, reason="master_mismatch")], [self.wait]]
        worker.tick(self.home, self.codex)
        self.assertEqual(self.run.call_args.args[0][:2], ["git", "fetch"])
        self.assertEqual(self.states()["075"]["status"], "waiting")

    def test_first_publication_uses_the_complete_refreshed_check(self):
        self.call.side_effect = [[dict(self.wait, reason="master_mismatch")],
                                 [self.ready, self.wait], [self.claim]]

        def handoff(*args):
            self.assertEqual(self.states(), {
                "079": {"status": "claimed", "reason": "verified"},
                "075": {"status": "waiting", "reason": "external_pending"},
            })
            return "completed"

        with patch.object(worker, "handoff", side_effect=handoff) as agent:
            worker.tick(self.home, self.codex)
        agent.assert_called_once()

    def test_slow_agent_does_not_consume_the_next_story(self):
        second = dict(self.ready, story="075")
        self.call.side_effect = [[self.ready, second], [self.claim], [dict(second, status="reserved")]]
        self.run.side_effect = subprocess.TimeoutExpired("stub", 3600)
        worker.tick(self.home, self.codex)
        self.assertEqual(self.states()["079"]["reason"], "check-reservation")
        self.assertEqual(self.states()["075"]["status"], "reserved")
        self.run.assert_called_once()
        self.finish.assert_not_called()


class LocalIntegrationTests(unittest.TestCase):
    def home_with_outstanding_reservation(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        (home / "rules.json").write_text(json.dumps([fixtures.RULE]), encoding="utf-8")
        previous = dict(fixtures.RULE, story="075", run="run-2", wait="wait-2")
        self.enterContext(patch.object(worker.resume.secrets, "token_hex", side_effect=["b" * 32, "c" * 32]))
        worker.resume.reserve(home / "state.sqlite", previous, (1, 3, "signal"))
        self.enterContext(patch.object(worker.resume, "dashboard", return_value=[fixtures.snapshot()]))
        return home

    def assert_publication(self, home, status, reason):
        raw = (home / "status.json").read_text(encoding="utf-8")
        self.assertNotIn("b" * 32, raw)
        self.assertNotIn("c" * 32, raw)
        self.assertNotIn(fixtures.PRIVATE, raw)
        self.assertEqual(json.loads(raw)["stories"], {
            "079": {"status": status, "reason": reason},
            "075": {"status": "reserved", "reason": "reconciliation_required"},
        })

    def test_failed_worker_preserves_reservations_until_rules_recover(self):
        home = self.home_with_outstanding_reservation()
        ledger = home / "state.sqlite"
        worker.resume.reserve(ledger, fixtures.RULE, (1, 3, fixtures.PRIVATE))
        original = ledger.read_bytes()
        rules = home / "rules.json"
        valid = rules.read_text(encoding="utf-8")
        codex = home / "stub"
        codex.touch()
        pending = {story: {"status": "reserved", "reason": "reconciliation_required"}
                   for story in ("075", "079")}
        blocked = {"coordinator": {"status": "blocked", "reason": "check-inputs"}}
        with (patch.object(worker, "sys") as runtime,
              patch("sys.argv", ["worker", "--home", str(home), "--codex", str(codex)]),
              patch.object(worker, "run", return_value=b"https://github.com/bouquetf/iacockpit.git") as run,
              patch.object(worker, "handoff") as agent,
              patch.object(worker.resume, "finish") as finish):
            runtime.flags.isolated = runtime.dont_write_bytecode = True
            for content, code, expected in ((valid, 0, pending), ("{", 2, blocked | pending), (valid, 0, pending)):
                rules.write_text(content, encoding="utf-8")
                self.assertEqual(code, worker.main())
                raw = (home / "status.json").read_text(encoding="utf-8")
                self.assertNotIn("b" * 32, raw)
                self.assertNotIn("c" * 32, raw)
                self.assertNotIn(fixtures.PRIVATE, raw)
                self.assertEqual(expected, json.loads(raw)["stories"])
                self.assertEqual(original, ledger.read_bytes())
                run.assert_called_once_with(["git", "remote", "get-url", "origin"])
                run.reset_mock()
            agent.assert_not_called()
            finish.assert_not_called()

    def test_unlisted_reservation_stays_visible_during_handoff(self):
        home = self.home_with_outstanding_reservation()

        def execute(argv, timeout):
            self.assertIn("#079", argv[-1])
            self.assert_publication(home, "claimed", "verified")
            Path(argv[argv.index("--output-last-message") + 1]).write_text('{"outcome":"completed"}')

        with patch.object(worker, "run", side_effect=execute) as agent:
            worker.tick(home, home / "stub")
            self.assert_publication(home, "completed", "agent-result")
            worker.tick(home, home / "stub")
        agent.assert_called_once()
        self.assert_publication(home, "completed", "recorded")

    def test_stop_after_claim_keeps_both_reservations_visible(self):
        home = self.home_with_outstanding_reservation()
        publish = worker.publish

        def stop_after_publication(folder, states):
            publish(folder, states)
            (folder / "STOP").touch()

        with (patch.object(worker, "publish", side_effect=stop_after_publication),
              patch.object(worker, "run") as agent):
            worker.tick(home, home / "stub")
        agent.assert_not_called()
        self.assertEqual([(item["story"], item["status"]) for item in worker.call(home, "check")],
                         [("079", "reserved"), ("075", "reserved")])
        self.assert_publication(home, "reserved", "reconciliation_required")

    def test_dependency_handoff_rechecks_session_after_git_over_two_passes(self):
        def execute(argv, timeout):
            scope = dict(fixtures.DEPENDENCY, proof=[1, fixtures.MASTER])
            self.assertIn(json.dumps(scope, sort_keys=True), argv[-1])
            self.assertNotIn(fixtures.PRIVATE, argv[-1])
            result = Path(argv[argv.index("--output-last-message") + 1])
            result.write_text('{"outcome":"completed"}')

        cases = {"stable": fixtures.snapshot(fixtures.DEPENDENCY), **fixtures.session_changes()}
        for case, replacement in cases.items():
            with self.subTest(case=case), TemporaryDirectory() as folder:
                home = Path(folder).resolve()
                (home / "rules.json").write_text(json.dumps([fixtures.DEPENDENCY]), encoding="utf-8")
                status = home / "status.json"
                # The worker publishes the claim just before the final handoff check.
                with (fixtures.dependency_reads(replacement, status.exists) as reads,
                      patch.object(worker, "run", side_effect=execute) as agent,
                      patch.object(worker.resume, "finish", wraps=worker.resume.finish) as finish):
                    worker.tick(home, home / "stub")
                    worker.tick(home, home / "stub")
                    state = json.loads(status.read_text(encoding="utf-8"))["stories"]["079"]
                    if case == "stable":
                        agent.assert_called_once()
                        finish.assert_called_once()
                        self.assertEqual({"status": "completed", "reason": "recorded"}, state)
                    else:
                        agent.assert_not_called()
                        finish.assert_not_called()
                        self.assertEqual({"status": "reserved", "reason": "reconciliation_required"}, state)
                    self.assertEqual(4, reads.count("ls-remote"))
                    self.assertEqual(["ls-remote", "rev-parse", "ls-tree", "cat-file", "dashboard"], reads[-5:])

    def test_reopened_session_cannot_reuse_previous_wait(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        (home / "rules.json").write_text(json.dumps([fixtures.RULE]), encoding="utf-8")
        row = fixtures.snapshot()
        wait, signal = row["History"]
        row["History"] = [wait, dict(wait, eventId="stop", type="session.stopped", sequence=2),
                          dict(wait, eventId="resume", type="session.resumed", sequence=3),
                          dict(signal, sequence=4)]
        with (patch.object(worker.resume, "dashboard", return_value=[row]),
              patch.object(worker, "run") as agent):
            worker.tick(home, home / "stub")
        agent.assert_not_called()
        self.assertFalse((home / "state.sqlite").exists())

    def test_one_handoff_over_two_passes_with_a_real_ledger(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        (home / "rules.json").write_text(json.dumps([fixtures.RULE]), encoding="utf-8")
        self.enterContext(patch.object(worker.resume, "dashboard", return_value=[fixtures.snapshot()]))

        def execute(argv, timeout):
            self.assertIn(fixtures.RULE["run"], argv[-1])
            self.assertIn(fixtures.RULE["wait"], argv[-1])
            self.assertNotIn(fixtures.PRIVATE, argv[-1])
            path = Path(argv[argv.index("--output-last-message") + 1])
            path.write_text('{"outcome":"completed"}')

        with patch.object(worker, "run", side_effect=execute) as agent:
            worker.tick(home, home / "stub")
            worker.tick(home, home / "stub")
        agent.assert_called_once()
        self.assertEqual(worker.call(home, "check")[0]["status"], "completed")

    def test_scope_change_after_claim_leaves_reservation(self):
        home = Path(self.enterContext(TemporaryDirectory())).resolve()
        rules = home / "rules.json"
        rules.write_text(json.dumps([fixtures.RULE]), encoding="utf-8")
        self.enterContext(patch.object(worker.resume, "dashboard", return_value=[fixtures.snapshot()]))
        with (patch.object(worker, "publish", side_effect=lambda *_: rules.write_text("[]")),
              patch.object(worker, "run") as agent):
            worker.tick(home, home / "stub")
        agent.assert_not_called()
        self.assertEqual(worker.call(home, "check")[0]["status"], "reserved")
