"""Exercise story resumption without a real dashboard, remote, or agent."""

from contextlib import closing, contextmanager, redirect_stdout, redirect_stderr
import io
import json
import multiprocessing
from pathlib import Path
import sqlite3
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from tools import resume_story as resume
else:
    import resume_story as resume

RULE = dict(run="run-1", story="079", cycle="001", revision="a" * 40,
            wait="wait-1", dependency=None)
PRIVATE = "private content; do not execute or print"
REAL_DASHBOARD = resume.dashboard
DEPENDENCY = dict(RULE, dependency="075")
MASTER = "b" * 40
PATHS = ["docs/stories/075-done/story.md", "ci/independent/pair_operator.py",
         "ci/pair_authority.py", "ci/observation_host.py"]


def snapshot(rule=RULE, *, ready=True):
    scope = dict(runId=rule["run"], story=rule["story"], cycle=rule["cycle"],
                 revision=rule["revision"], type="phase.changed")
    phase = "wait.dependency" if rule["dependency"] else "wait.external"
    wait = dict(scope, eventId=rule["wait"], sequence=1, phase=phase, message=PRIVATE)
    row = dict(RunID=rule["run"], Story=rule["story"], Cycle=rule["cycle"],
               Revision=rule["revision"], Phase=phase, Session="running", Decision=None,
               History=[wait], Wait=wait.copy(), Worktree=PRIVATE)
    if not rule["dependency"] and ready:
        row.pop("Wait")
        row["Phase"] = "resume.ready"
        row["History"].append(dict(scope, eventId="signal", sequence=3, phase="resume.ready",
                                   causationId=rule["wait"], evidence=PRIVATE))
    return row


def git_responses(sha, mode="100644", source="def observe_batch(x, *, operator): pass"):
    tree = "\n".join(f"{mode} blob {'d' * 40}    2048\t{path}" for path in PATHS)
    return [f"{sha}\trefs/heads/master", sha, tree, source]


def session_changes():
    row = snapshot(DEPENDENCY)
    moved = dict(row["Wait"], sequence=2)
    return {
        "decision": dict(row, Decision={"status": "pending"}),
        "stopped": dict(row, Session="stopped"),
        "run": dict(row, RunID="another-run"),
        "cycle": dict(row, Cycle="002"),
        "revision": dict(row, Revision="c" * 40),
        "wait": snapshot(dict(DEPENDENCY, wait="another-wait")),
        "sequence": dict(row, Wait=moved, History=[moved]),
        "unavailable": OSError(PRIVATE),
    }


@contextmanager
def dependency_reads(replacement, during):
    current = snapshot(DEPENDENCY)
    reads = []
    responses = dict(zip(("ls-remote", "rev-parse", "ls-tree", "cat-file"), git_responses(MASTER)))

    def dashboard():
        reads.append("dashboard")
        if isinstance(current, Exception):
            raise current
        return [current]

    def git(_program, command, *_args):
        nonlocal current
        reads.append(command)
        if command == "ls-remote" and during():
            # Replace the live row without changing the snapshot already returned.
            current = replacement
        return responses[command]

    with (patch.object(resume, "dashboard", side_effect=dashboard),
          patch.object(resume, "read_command", side_effect=git)):
        yield reads


def concurrent_claim(home, barrier, queue):
    def read_dashboard():
        if dashboard.call_count == 1:
            barrier.wait(timeout=10)
        return [snapshot()]

    with patch.object(resume, "dashboard", side_effect=read_dashboard) as dashboard:
        rows = list(resume.inspect(home, home / "state.sqlite", "claim", None))
        queue.put(rows[0]["status"])


class ResumeTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.rules = self.home / "rules.json"
        self.state = self.home / "state.sqlite"
        self.policy(RULE)
        self.command = self.enterContext(patch.object(resume.subprocess, "run",
                                                     side_effect=AssertionError("Unexpected command")))
        self.dashboard = self.enterContext(patch.object(resume, "dashboard", return_value=[snapshot()]))

    def policy(self, *rules):
        self.rules.write_text(json.dumps(rules), encoding="utf-8")

    def invoke(self, action="check", *args, code=0):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            actual = resume.main([action, "--home", str(self.home), *args])
        self.assertEqual(code, actual)
        self.assertNotIn(PRIVATE, stdout.getvalue() + stderr.getvalue())
        self.assertEqual("", stderr.getvalue())
        return json.loads(stdout.getvalue())["results"]

    def test_check_does_not_create_state_or_copy_dashboard_text(self):
        with patch.object(resume, "dashboard", new=REAL_DASHBOARD):
            self.command.side_effect = None
            self.command.return_value.stdout = json.dumps({"Stories": [snapshot()]}).encode()
            self.assertEqual([dict(story="079", status="ready", reason="verified")], self.invoke())
            args, kwargs = self.command.call_args
            self.assertEqual((("iaflow", "dashboard", "status", "--json"),), args)
            self.assertEqual(30, kwargs["timeout"])
            self.assertFalse(kwargs.get("shell"))
        self.assertFalse(self.state.exists())

    def test_mixed_waits_and_decisions_are_independent(self):
        other = dict(RULE, story="060", wait="wait-2")
        third = dict(RULE, story="075", wait="wait-3")
        self.policy(RULE, other, third)
        self.dashboard.return_value = [snapshot(ready=False), dict(snapshot(other), Decision={}), snapshot(third)]
        results = self.invoke("claim")
        self.assertEqual(["waiting", "blocked", "claimed"], [row["status"] for row in results])
        self.assertEqual("decision_pending", results[1]["reason"])
        self.assertEqual(["075"], [row["story"] for row in results if "token" in row])
        self.assertEqual([results[0]], self.invoke("check", "--story", "079"))

    def test_invalid_or_duplicate_rules_never_supply_commands(self):
        for entry in (dict(RULE, action=PRIVATE), dict(RULE, dependency="../075"), dict(RULE, story=7),
                      dict(RULE, revision="a" * 7), dict(RULE, wait=PRIVATE), dict(RULE, cycle=1)):
            with self.subTest(entry=entry):
                self.policy(entry)
                self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        self.policy(RULE, RULE)
        self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        for invalid in ("{", "{}", '[{"story":"079","story":"002"}]'):
            self.rules.write_text(invalid, encoding="utf-8")
            self.assertEqual("blocked", self.invoke("claim", code=2)[0]["status"])
        self.dashboard.assert_not_called()
        self.assertFalse(self.state.exists())

    def test_failed_check_reports_only_matching_open_reservations(self):
        for story in ("079", "075", "060", "061"):
            token = resume.reserve(self.state, dict(RULE, story=story), (1, 3, PRIVATE))
            if story in ("060", "061"):
                resume.finish(self.state, story, token, "completed" if story == "060" else "blocked")
        original = self.state.read_bytes()
        pending = [dict(story=story, status="reserved", reason="reconciliation_required")
                   for story in ("079", "075")]
        failure = dict(story=None, status="blocked", reason="request_failed")
        self.assertCountEqual(pending, self.invoke())
        self.rules.write_text("{", encoding="utf-8")
        self.assertCountEqual([failure, *pending], self.invoke(code=2))
        self.assertCountEqual([failure, pending[0]], self.invoke("check", "--story", "079", code=2))
        self.assertEqual([dict(failure, story="060")], self.invoke("check", "--story", "060", code=2))
        self.assertEqual([failure], self.invoke("claim", code=2))
        self.policy(RULE)
        self.assertCountEqual(pending, self.invoke("claim"))
        self.dashboard.assert_not_called()
        self.assertEqual(original, self.state.read_bytes())

    def test_failed_check_does_not_create_or_repair_the_ledger(self):
        self.rules.write_text("{", encoding="utf-8")
        failure = [dict(story=None, status="blocked", reason="request_failed")]
        self.assertEqual(failure, self.invoke(code=2))
        self.assertFalse(self.state.exists())
        self.state.write_bytes(b"broken")
        self.assertEqual(failure, self.invoke(code=2))
        self.assertEqual(b"broken", self.state.read_bytes())
        self.dashboard.assert_not_called()

    def test_requires_exact_running_session_without_decision(self):
        for key in ("RunID", "Story", "Cycle", "Revision", "Session", "Decision", "Phase"):
            with self.subTest(key=key):
                self.dashboard.return_value = [dict(snapshot(), **{key: "changed"})]
                self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        self.dashboard.return_value = [snapshot(), snapshot()]
        self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        self.assertFalse(self.state.exists())

    def test_other_session_of_same_story_cannot_compete_or_await_a_decision(self):
        other = snapshot(dict(RULE, run="other", cycle="002"))
        for row, reason in ((other, "session_mismatch"),
                            (dict(other, Session="stopped", Decision={}), "decision_pending")):
            with self.subTest(reason=reason):
                self.dashboard.return_value = [row, snapshot()]
                self.assertEqual([dict(story="079", status="blocked", reason=reason)], self.invoke())
        self.dashboard.return_value = [snapshot(), dict(other, Session="stopped")]
        self.assertEqual("claimed", self.invoke("claim")[0]["status"])

    def test_history_requires_a_matching_decision_record_in_the_same_scope(self):
        row = snapshot()
        wait, signal = row["History"]
        request = dict(wait, eventId="request", type="decision.requested", sequence=2)
        record = dict(wait, eventId="answer", type="decision.recorded", sequence=3, causationId="request")
        signal["sequence"] = 4
        self.dashboard.return_value = [row]
        for reply in ([], [dict(record, causationId="another")], [dict(record, cycle="002")],
                      [dict(record, revision="b" * 40)]):
            with self.subTest(reply=reply):
                row["History"] = [wait, request, *reply, signal]
                self.assertEqual("decision_pending", self.invoke()[0]["reason"])
        row["History"] = [wait, request, record, signal]
        self.assertEqual("ready", self.invoke()[0]["status"])
        row["History"] = [wait, dict(request, cycle="000"), signal]
        self.assertEqual("ready", self.invoke()[0]["status"])

    def test_requires_exact_wait_and_causal_last_signal(self):
        for index in (0, 1):
            fields = ["runId", "story", "cycle", "revision", "phase", "sequence", "type"]
            for field in fields + ["eventId" if index == 0 else "causationId"]:
                with self.subTest(index=index, field=field):
                    row = snapshot()
                    row["History"][index][field] = 2 if field == "sequence" else "changed"
                    if field == "sequence":
                        row["History"][1 - index]["sequence"] = 2
                    self.dashboard.return_value = [row]
                    self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        for position in (1, 2):
            row = snapshot()
            row["History"].insert(position, dict(row["History"][0], eventId="other", sequence=position * 2))
            self.dashboard.return_value = [row]
            self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        row = snapshot()
        self.dashboard.return_value = [dict(row, Wait=row["History"][0])]
        self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        self.assertFalse(self.state.exists())

    def test_recheck_loses_authority_without_releasing_reservation(self):
        changed = snapshot()
        changed["History"][-1]["eventId"] = "different"
        for index, row in enumerate((changed, dict(snapshot(), Revision="b" * 40),
                                     dict(snapshot(), Decision={"text": PRIVATE}), snapshot(ready=False))):
            with self.subTest(case=index):
                rule = dict(RULE, story=f"{index:03}")
                self.policy(rule)
                row["Story"] = rule["story"]
                for event in row["History"]:
                    event["story"] = rule["story"]
                self.dashboard.side_effect = [[snapshot(rule)], [row]]
                result = self.invoke("claim", "--story", rule["story"])[0]
                self.assertEqual("reserved", result["status"])
                self.assertNotIn("token", result)
                self.assertEqual("reserved", self.invoke("claim", "--story", rule["story"])[0]["status"])

    def test_revocation_during_second_read_keeps_reservation_visible(self):
        def revoke():
            if self.state.exists():
                self.policy()
            return [snapshot()]

        self.dashboard.side_effect = revoke
        self.assertEqual("recheck_failed", self.invoke("claim")[0]["reason"])
        self.assertEqual([dict(story="079", status="reserved", reason="reconciliation_required")],
                         self.invoke())

    def test_process_interruption_after_commit_never_redispatches(self):
        self.dashboard.side_effect = [[snapshot()], KeyboardInterrupt()]
        with self.assertRaises(KeyboardInterrupt):
            self.invoke("claim")
        self.dashboard.side_effect = AssertionError("Should only read the ledger")
        self.assertEqual("reserved", self.invoke("claim")[0]["status"])
        self.assertNotIn(PRIVATE.encode(), self.state.read_bytes())

    def test_interruption_before_schema_creation_allows_first_claim(self):
        with closing(sqlite3.connect(self.state)) as db:
            db.execute("BEGIN IMMEDIATE")
        self.assertEqual(0, self.state.stat().st_size)
        self.assertEqual("ready", self.invoke()[0]["status"])
        self.assertEqual(0, self.state.stat().st_size)
        self.assertEqual("claimed", self.invoke("claim")[0]["status"])
        self.assertEqual("reserved", self.invoke("claim")[0]["status"])

    def test_unknown_or_corrupt_ledger_is_not_initialized(self):
        with closing(sqlite3.connect(self.state)) as db:
            db.execute("CREATE TABLE unrelated (id INTEGER)")
        for content in (self.state.read_bytes(), b"broken"):
            self.state.write_bytes(content)
            self.assertEqual("blocked", self.invoke("claim", code=2)[0]["status"])
            self.assertEqual(content, self.state.read_bytes())
        self.dashboard.assert_not_called()

    def test_handoff_requires_the_exact_outstanding_reservation(self):
        token = self.invoke("claim")[0]["token"]
        self.assertEqual(dict(RULE, proof=[1, 3, "signal"]), resume.handoff_scope(self.home, "079", token))
        for story, supplied in (("078", token), ("079", "0" * 32)):
            with self.assertRaises(ValueError):
                resume.handoff_scope(self.home, story, supplied)
        resume.finish(self.state, "079", token, "completed")
        with self.assertRaises(ValueError):
            resume.handoff_scope(self.home, "079", token)

    def test_handoff_rechecks_policy_and_proof_before_releasing_scope(self):
        token = self.invoke("claim")[0]["token"]
        changed_signal = snapshot()
        changed_signal["History"][-1]["eventId"] = "new-signal"
        changed_rule = dict(RULE, cycle="002")
        for rules, rows in (([], [snapshot()]), ([changed_rule], [snapshot(changed_rule)]),
                            ([RULE], [changed_signal]), ([RULE], [dict(snapshot(), Decision={})]),
                            ([RULE], [snapshot(), snapshot(dict(RULE, run="other"))])):
            with self.subTest(rules=rules, rows=rows):
                self.policy(*rules)
                self.dashboard.return_value = rows
                with self.assertRaises(ValueError):
                    resume.handoff_scope(self.home, "079", token)
        self.assertEqual("reserved", self.invoke()[0]["status"])

    def test_handoff_rejects_completion_during_dashboard_read(self):
        token = self.invoke("claim")[0]["token"]

        def finish():
            resume.finish(self.state, "079", token, "blocked")
            return [snapshot()]

        self.dashboard.side_effect = finish
        with self.assertRaises(ValueError):
            resume.handoff_scope(self.home, "079", token)
        self.assertEqual("blocked", self.invoke()[0]["status"])

    def test_two_processes_get_one_handoff(self):
        context = multiprocessing.get_context("spawn")
        barrier, queue = context.Barrier(2), context.Queue()
        self.addCleanup(queue.close)
        workers = [context.Process(target=concurrent_claim, args=(self.home, barrier, queue)) for _ in range(2)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=20)
            self.assertEqual(0, worker.exitcode)
        self.assertCountEqual(["claimed", "reserved"], [queue.get(timeout=2) for _ in workers])

    def test_finish_is_bound_to_the_claim_and_cannot_rewrite_outcome(self):
        token = self.invoke("claim")[0]["token"]
        for story, supplied in (("078", token), ("079", "0" * 32)):
            self.invoke("finish", "--story", story, "--token", supplied, "--outcome", "blocked", code=2)
        self.assertNotIn("token", self.invoke("claim")[0])
        args = ["--story", "079", "--token", token, "--outcome"]
        self.assertEqual("completed", self.invoke("finish", *args, "completed")[0]["status"])
        self.invoke("finish", *args, "blocked", code=2)
        self.assertEqual("completed", self.invoke("claim")[0]["status"])
        next_rule = dict(RULE, wait="new-wait")
        self.policy(next_rule)
        self.dashboard.return_value = [snapshot(next_rule)]
        next_token = self.invoke("claim")[0]["token"]
        self.invoke("finish", "--story", "079", "--token", next_token, "--outcome", "blocked")
        self.assertEqual("blocked", self.invoke("claim")[0]["status"])

    def dependency(self):
        self.policy(DEPENDENCY)
        self.dashboard.return_value = [snapshot(DEPENDENCY)]
        self.paths = PATHS
        self.sha = MASTER

    git = staticmethod(git_responses)

    def test_claim_withholds_token_when_session_changes_during_git(self):
        self.dependency()
        token = "e" * 32
        self.enterContext(patch.object(resume.secrets, "token_hex", return_value=token))
        for case, replacement in session_changes().items():
            path = self.home / f"{case}.sqlite"
            with self.subTest(case=case), dependency_reads(replacement, path.exists) as reads:
                claim = resume.claim(self.home, path, DEPENDENCY, (1, MASTER))
                self.assertEqual(dict(story="079", status="reserved", reason="recheck_failed"), claim)
                self.assertEqual(["dashboard", "ls-remote", "rev-parse", "ls-tree", "cat-file", "dashboard"],
                                 reads)
                self.assertEqual(json.dumps([1, MASTER]), resume.reserved_proof(path, DEPENDENCY, token))
                self.assertEqual("reconciliation_required", resume.ledger(path, {})["079"]["reason"])

    def test_dependency_requires_the_exact_active_wait_and_regular_files(self):
        self.dependency()
        wait = self.dashboard.return_value[0]["Wait"]
        wait["eventId"] = "other"
        self.assertEqual("blocked", self.invoke("claim")[0]["status"])
        wait["eventId"] = RULE["wait"]
        for responses in ([self.git(self.sha)[0], "c" * 40], self.git(self.sha, mode="120000"),
                          self.git(self.sha, source="# def observe_batch(operator): pass"),
                          self.git(self.sha, source="def observe_batch(wrong): pass")):
            with patch.object(resume, "read_command", side_effect=responses):
                self.assertIn(self.invoke("claim")[0]["status"], ("waiting", "blocked"))
        for path in self.paths:
            responses = self.git(self.sha)
            responses[2] = responses[2].replace(path, "missing")
            with patch.object(resume, "read_command", side_effect=responses):
                self.assertEqual("waiting", self.invoke("claim")[0]["status"])
        self.assertFalse(self.state.exists())

    def test_git_is_read_only_and_pinned_to_the_verified_master(self):
        self.dependency()
        with patch.object(resume, "read_command", side_effect=self.git(self.sha) * 2) as command:
            self.assertEqual("claimed", self.invoke("claim")[0]["status"])
            self.assertEqual([("git", "ls-remote", "origin", "refs/heads/master"),
                              ("git", "rev-parse", "--verify", "refs/remotes/origin/master"),
                              ("git", "ls-tree", "-l", self.sha, "--", *self.paths),
                              ("git", "cat-file", "blob", f"{self.sha}:ci/observation_host.py")] * 2,
                             [call.args for call in command.call_args_list])

    def test_master_change_after_reservation_prevents_handoff(self):
        self.dependency()
        with patch.object(resume, "read_command", side_effect=self.git(self.sha) + self.git("c" * 40)):
            self.assertEqual([dict(story="079", status="reserved", reason="recheck_failed")],
                             self.invoke("claim"))

    def test_handoff_requires_the_master_saved_in_the_ledger(self):
        self.dependency()
        with patch.object(resume, "read_command", side_effect=self.git(self.sha) * 3 + self.git("c" * 40)):
            token = self.invoke("claim")[0]["token"]
            self.assertEqual(dict(RULE, dependency="075", proof=[1, self.sha]),
                             resume.handoff_scope(self.home, "079", token))
            with self.assertRaises(ValueError):
                resume.handoff_scope(self.home, "079", token)

    def test_git_failure_does_not_stop_an_independent_story(self):
        rule = dict(RULE, story="078", dependency="077")
        self.policy(rule, RULE)
        self.dashboard.return_value = [snapshot(rule), snapshot()]
        self.command.side_effect = subprocess.TimeoutExpired(PRIVATE, 30)
        self.assertEqual(["blocked", "claimed"], [row["status"] for row in self.invoke("claim")])


if __name__ == "__main__":
    unittest.main()
