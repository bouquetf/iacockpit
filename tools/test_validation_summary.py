"""Run local and full comparisons in an isolated candidate repository."""

import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_diagnostics
import validation_summary as summary


class SummaryTest(unittest.TestCase):
    def setUp(self):
        fixture = test_diagnostics.DiagnosticTest()
        self.addCleanup(fixture.doCleanups)
        fixture.prepare_repository()
        self.target = fixture.target
        self.paths = fixture.paths
        self.destination = fixture.destination
        Path(".git/info/exclude").write_text("/build/\n")
        self.pair = list(map(Path, self.paths))
        self.old, self.new = fixture.reports()
        self.write_pair(self.pair)

    def write_pair(self, pair, profile="secret-profile"):
        for path, report in zip(pair, (self.old, self.new), strict=True):
            path.write_text(json.dumps(dict(report, profile=profile)), encoding="utf8")

    def run_cli(self, expected, *flags):
        if not summary.__file__:
            self.fail("Missing summary script")
        result = subprocess.run([sys.executable, "-B", summary.__file__, "--target", self.target,
                                 "--reports", *self.paths, *flags], capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result)
        self.assertFalse(result.stderr)
        output = json.loads(result.stdout)
        self.assertFalse(output["promotion"])
        self.assertIsNone(output["counts"]["tokens"])
        for secret in ("secret", "private", "moved file", "original.py", str(Path.cwd().parent)):
            self.assertNotIn(secret, result.stdout)
            for report in output["reports"]:
                self.assertNotIn(secret, Path(report).read_text())
        return output

    def test_errors_policy_preserves_warnings_and_pending_controls(self):
        self.old["findings"] = []
        for severity, code in (("weak", 0), ("warning", 0), ("error", 1)):
            self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, severity)]
            self.write_pair(self.pair)
            self.run_cli(1)
            result = self.run_cli(code, "--policy", "errors-v1")
            self.assertEqual(result["regressions"][0]["severity"], severity)
            if code == 0:
                self.run_cli(2, "--policy", "errors-v1", "--reports", "missing", "absent")

    def test_cache_write_failure_preserves_success_without_starting_a_wait(self):
        with patch.object(summary.validation_evidence.EvidenceStore, "save", side_effect=PermissionError) as save:
            first = summary.summarize(self.target, [self.pair])
            save.assert_called_once()
        self.assertEqual(first["counts"]["calls"], 1)
        link, = first["reports"]
        self.assertEqual(json.loads(Path(link).read_bytes())["status"], "pass")
        restored = summary.summarize(self.target, [self.pair], waiting=first.get("waiting"))
        self.assertEqual(restored["counts"]["calls"], 1)
        replay = summary.summarize(self.target, [self.pair])
        self.assertEqual(replay["counts"]["calls"], 0)
        self.assertEqual(replay["counts"]["reused"], 1)
        full = summary.summarize(self.target, [self.pair], full=True)
        self.assertEqual(full["counts"]["calls"], 1)
        for result in (first, restored, replay, full):
            self.assertEqual(result["verdict"], "pass")
            self.assertEqual(result["action"], "review" if result["full"] else "continue")
            self.assertEqual(result["counts"]["pending"], 0)
            self.assertEqual(result["reports"], [link])
            self.assertNotIn("waiting", result)
            self.assertFalse(result["promotion"])

    @staticmethod
    def fail_publication():
        write = summary.validation_evidence.atomic_write

        def publish(path, data):
            if path.parent == summary.ROOT:
                raise PermissionError
            write(path, data)

        return patch.object(summary.validation_evidence, "atomic_write", side_effect=publish)

    def check_reports(self, output, statuses):
        self.assertEqual(len(output["reports"]), len(statuses))
        for link, status in zip(output["reports"], statuses, strict=True):
            data = Path(link).read_bytes()
            self.assertEqual(Path(link).stem, summary.digest(data))
            report = json.loads(data)
            self.assertTrue(report["complete"])
            self.assertEqual(report["status"], status)

    def test_required_report_write_failure_blocks_success(self):
        for code, verdict in ((0, "pass"), (1, "regression")):
            with self.subTest(verdict=verdict):
                if code:
                    self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, "error")]
                    self.write_pair(self.pair)
                with self.fail_publication(), patch.object(summary, "transition", side_effect=AssertionError), \
                        patch.object(summary, "save_wait", side_effect=AssertionError):
                    for full in (False, True):
                        result = summary.summarize(self.target, [self.pair], full=full)
                        self.assertEqual(result["counts"]["pending"], 1)
                        self.assertEqual(result["counts"]["calls"], 1)
                        self.assertEqual(result["verdict"], "regression" if code else "pending")
                        self.assertEqual(result["action"], "review")
                        self.assertNotIn("waiting", result)
                        self.assertFalse(result["reports"])
                        self.assertFalse(result["promotion"])
                repaired = self.run_cli(code)
                self.assertEqual(repaired["action"], "continue")
                self.assertEqual(repaired["counts"]["calls"], code)
                self.assertEqual(repaired["counts"]["reused"], 1 - code)
                self.assertEqual(repaired["counts"]["pending"], 0)
                self.check_reports(repaired, [verdict])
                complete = self.run_cli(code, "--full")
                self.assertEqual(complete["verdict"], verdict)
                for key in ("verdict", "reports", "regressions"):
                    self.assertEqual(repaired[key], complete[key])

    def test_publication_failure_does_not_consume_a_mixed_wait(self):
        second = [path.with_suffix(".other") for path in self.pair]
        flags = ("--reports", *second)
        first = self.run_cli(2, *flags)
        self.check_reports(first, ["pass"])
        self.assertEqual(first["counts"]["calls"], 1)
        self.assertEqual(first["counts"]["pending"], 1)
        token = first["waiting"]
        flags += ("--waiting", token)
        for _ in range(2):
            unchanged = self.run_cli(2, *flags)
            self.assertEqual(unchanged["action"], "wait")
            self.assertEqual(unchanged["reports"], first["reports"])
            self.assertEqual(unchanged["counts"]["calls"], 0)
            self.assertEqual(unchanged["counts"]["reused"], 0)
        self.write_pair(second, "other")
        with self.fail_publication():
            failed = summary.summarize(self.target, [self.pair, second], waiting=token)
        self.assertEqual(failed["action"], "review")
        self.assertEqual(failed["counts"]["pending"], 2)
        self.assertEqual(failed["counts"]["calls"], 1)
        self.assertEqual(failed["counts"]["reused"], 1)
        self.assertFalse(failed["reports"])
        self.assertNotIn("waiting", failed)
        for action in ("resume", "already-processed"):
            result = self.run_cli(0, *flags)
            self.assertEqual(result["action"], action)
            self.assertEqual(result["counts"]["pending"], 0)
            self.assertEqual(result["counts"]["calls"], 0)
            self.assertEqual(result["counts"]["reused"], 2)
            self.check_reports(result, ["pass", "pass"])

    def test_unavailable_transition_state_blocks_success(self):
        # A directory at the database path prevents SQLite from opening a file.
        state = summary.ROOT / "state.sqlite"
        state.mkdir(parents=True)
        result = summary.summarize(self.target, [self.pair])
        self.check_reports(result, ["pass"])
        self.assertEqual(result["counts"]["pending"], 0)
        self.assertEqual(result["verdict"], "pending")
        self.assertEqual(result["action"], "review")
        self.assertFalse(result["promotion"])

    def test_wait_twice_interrupt_then_resume_once_across_processes(self):
        self.pair[1].unlink()
        first = self.run_cli(2)
        with patch.object(summary.diagnostics, "git", side_effect=AssertionError):
            waiting = summary.summarize(self.target, [self.pair], waiting=first["waiting"])
            self.assertEqual(waiting["action"], "wait")
            self.assertEqual(waiting["counts"]["calls"], 0)
        self.write_pair(self.pair)
        with patch.object(summary, "transition", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            summary.summarize(self.target, [self.pair])
        self.assertEqual(self.run_cli(0, "--waiting", first["waiting"])["action"], "resume")
        replay = self.run_cli(0)
        self.assertEqual(replay["action"], "already-processed")
        self.assertEqual(replay["counts"]["calls"], 0)
        self.assertEqual(replay["counts"]["reused"], 1)
        self.pair[1].write_bytes(b"{")
        self.assertEqual(self.run_cli(2)["action"], "wait")
        self.write_pair(self.pair)
        self.assertEqual(self.run_cli(0)["action"], "already-processed")

    def test_mixed_wait_preserves_completed_results_without_git_or_classification(self):
        missing = self.pair[1].with_suffix(".missing")
        pairs = [self.pair, [self.pair[0], missing]]
        for expected, verdict in ((2, "pending"), (1, "regression")):
            with self.subTest(verdict=verdict):
                if expected == 1:
                    self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, "error")]
                    self.write_pair(self.pair)
                first = self.run_cli(expected, "--reports", self.paths[0], str(missing))
                self.assertEqual(first["counts"]["pending"], 1)
                self.assertEqual(len(first["reports"]), 1)
                self.assertEqual(bool(first["regressions"]), expected == 1)
                for _ in range(2):
                    self.check_notification(pairs, first, "wait", first["reports"])
                    self.check_reports(first, ["regression" if verdict == "regression" else "pass"])

    def check_notification(self, pairs, first, action, links):
        with patch.object(summary.diagnostics, "git", side_effect=AssertionError), \
                patch.object(summary.diagnostics, "snapshot", side_effect=AssertionError), \
                patch.object(summary.diagnostics, "classify", side_effect=AssertionError), \
                patch.object(summary, "transition", side_effect=AssertionError), \
                patch.object(summary, "save_wait", side_effect=AssertionError):
            replay = summary.summarize(self.target, pairs, waiting=first["waiting"])
        self.assertEqual(replay["counts"]["pending"], 1)
        self.assertEqual(replay["counts"]["calls"], 0)
        self.assertEqual(replay["counts"]["reused"], 0)
        self.assertEqual(replay["action"], action)
        self.assertEqual(replay["reports"], links)
        self.assertFalse(replay["promotion"])
        self.assertNotIn("private", json.dumps(replay))
        for key in ("verdict", "regressions", "waiting"):
            self.assertEqual(replay[key], first[key])

    def test_damaged_wait_preserves_pending(self):
        self.check_damaged_wait(0)

    def test_damaged_wait_preserves_regression(self):
        self.check_damaged_wait(1)

    def check_damaged_wait(self, code):
        other = [path.with_suffix(".other") for path in self.pair]
        missing = [path.with_suffix(".missing") for path in self.pair]
        self.write_pair(other, "other")
        self.write_pair(missing, "missing")
        candidate = missing[1].read_bytes()
        missing[1].unlink()
        if code:
            self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, "error")]
            self.write_pair(self.pair)
        pairs = [self.pair, other, missing]
        flags = ("--reports", *other, "--reports", *missing)
        first = self.run_cli(code or 2, *flags)
        self.assertEqual(first["verdict"], "regression" if code else "pending")
        self.assertEqual(bool(first["regressions"]), bool(code))
        statuses = ["regression" if code else "pass", "pass"]
        self.check_reports(first, statuses)
        damaged = Path(first["reports"][0])
        intact = first["reports"][1:]
        original = damaged.read_bytes()
        read_bytes = Path.read_bytes

        def denied(path):
            if path == damaged:
                raise PermissionError("private")
            return read_bytes(path)

        with self.subTest(failure="missing"):
            damaged.unlink()
            self.check_notification(pairs, first, "review", intact)
        damaged.write_bytes(original)
        with self.subTest(failure="denied"), patch.object(Path, "read_bytes", denied):
            self.check_notification(pairs, first, "review", intact)
        with self.subTest(failure="altered"):
            damaged.write_bytes(b"private")
            self.check_notification(pairs, first, "review", intact)
        damaged.write_bytes(original)
        self.check_notification(pairs, first, "wait", first["reports"])
        self.check_reports(first, statuses)
        missing[1].write_bytes(candidate)
        full = self.run_cli(code, *flags, "--full")
        self.assertEqual(full["counts"]["calls"], 3)
        self.assertEqual(full["counts"]["reused"], 0)
        for action, calls in (("resume", code + 1), ("already-processed", code)):
            result = self.run_cli(code, *flags, "--waiting", first["waiting"])
            self.assertEqual(result["action"], action)
            self.assertEqual(result["counts"]["pending"], 0)
            self.assertEqual(result["counts"]["calls"], calls)
            self.assertEqual(result["counts"]["reused"], 3 - calls)
            for key in ("verdict", "regressions", "reports"):
                self.assertEqual(result[key], full[key])

    def test_forged_wait_cannot_restore_success_or_disclose_private_values(self):
        self.pair[1].unlink()
        token = summary.report_token(self.target, summary.freeze_reports([self.pair]))
        for payload in ((["secret"], []), ([], [{"secret": "private"}]), ([], [])):
            data = summary.encode(payload)
            waiting = summary.digest(token.encode() + data)
            summary.validation_evidence.atomic_write(summary.ROOT / "wait" / waiting, data)
            self.run_cli(2, "--waiting", waiting)

    def test_inconsistent_reports_never_pass_or_consume_a_wait(self):
        snapshot, old, new = summary.diagnostics.snapshot(self.target, False)
        moves = summary.diagnostics.renames(snapshot["reference"]["revision"], old, new)
        clean = self.pair[1].read_bytes()
        finding = test_diagnostics.DiagnosticTest.finding(self.destination, "error")
        error = summary.encode(dict(json.loads(clean), findings=[finding]))
        read_bytes = Path.read_bytes

        def read(path):
            return next(readings, final) if path == self.pair[1] else read_bytes(path)

        with patch.object(summary.diagnostics, "snapshot", return_value=(snapshot, old, new)), \
                patch.object(summary.diagnostics, "renames", return_value=moves), \
                patch.object(summary.validation_evidence, "atomic_write"), \
                patch.object(summary.validation_evidence.EvidenceStore, "save"), \
                patch.object(summary, "transition", return_value="resume") as transition, \
                patch.object(Path, "read_bytes", read):
            for full in (True, False):
                for final in (error, clean):
                    with self.subTest(full=full, returns_to_error=final == error):
                        transition.reset_mock()
                        readings = iter((error, clean))
                        result = summary.summarize(self.target, [self.pair], full=full)
                        self.assertNotEqual(result["verdict"], "pass")
                        self.assertNotEqual(result["action"], "resume")
                        transition.assert_not_called()

    def test_stable_pairs_match_full_and_only_success_is_reused(self):
        for verdict in ("pass", "regression"):
            with self.subTest(verdict=verdict):
                if verdict == "regression":
                    self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, "error")]
                    self.write_pair(self.pair)
                first = summary.summarize(self.target, [self.pair])
                replay = summary.summarize(self.target, [self.pair])
                full = summary.summarize(self.target, [self.pair], full=True)
                self.assertEqual(full["verdict"], verdict)
                self.assertEqual(full["counts"]["calls"], 1)
                self.assertEqual(first["counts"]["calls"], 1)
                self.assertEqual(replay["counts"]["calls"], int(verdict != "pass"))
                self.assertEqual(replay["counts"]["reused"], int(verdict == "pass"))
                for result in (first, replay):
                    for key in ("verdict", "reports", "regressions"):
                        self.assertEqual(result[key], full[key])

    def test_only_affected_tool_rechecked_and_full_verdict_matches(self):
        second = [path.with_suffix(".other") for path in self.pair]
        self.write_pair(second, "other")
        pairs = [self.pair, second]
        first = summary.summarize(self.target, pairs)
        self.assertEqual(first["counts"]["calls"], 2)
        self.new["findings"] = [test_diagnostics.DiagnosticTest.finding(self.destination, "error")]
        self.write_pair(second, "other")
        changed = summary.summarize(self.target, pairs)
        self.assertEqual(changed["counts"]["calls"], 1)
        self.assertEqual(changed["counts"]["reused"], 1)
        self.assertEqual(changed["regressions"][0]["control"], 1)
        full = summary.summarize(self.target, pairs, full=True)
        self.assertEqual(full["counts"]["calls"], 2)
        self.assertEqual(full["verdict"], "regression")
        self.assertEqual(changed["verdict"], full["verdict"])
        self.assertEqual(changed["reports"], full["reports"])
        self.write_pair(self.pair)
        self.run_cli(1, "--full")

    def test_full_failure_overrides_exact_cached_success(self):
        self.run_cli(0)
        failure = dict(new=[dict(id="0" * 64, severity="error")], worsened=[])
        with patch.object(summary.diagnostics, "classify", return_value=failure), \
                patch.object(summary.validation_evidence.EvidenceStore, "lookup", side_effect=AssertionError):
            result = summary.summarize(self.target, [self.pair], full=True)
            self.assertEqual(result["verdict"], "regression")
            self.assertFalse(result["promotion"])

    def test_incomplete_or_incompatible_reports_never_pass(self):
        self.run_cli(0)
        for override in (dict(complete=False), dict(fingerprint="other"), dict(version="2")):
            self.pair[1].write_text(json.dumps(dict(self.new, profile="secret-profile") | override))
            self.run_cli(2, "--full")
            self.run_cli(2)

    def test_empty_and_partial_full_coverage_cannot_pass(self):
        for full in (True, False):
            empty = summary.summarize(self.target, [], full=full)
            self.assertEqual(empty["verdict"], "pending")
            self.assertFalse(empty["promotion"])
        self.run_cli(0)
        result = self.run_cli(2, "--full", "--reports", self.paths[0], self.paths[1] + ".missing")
        self.assertEqual(result["counts"]["pending"], 1)
        self.assertEqual(result["counts"]["calls"], 1)
        self.assertEqual(result["counts"]["reused"], 0)

    def test_reject_consistently_hashed_but_failed_cached_report(self):
        self.run_cli(0)
        cache = summary.ROOT / "cache"
        path, = cache.glob("*.json")
        entry = json.loads(path.read_bytes())
        report = summary.encode(dict(status="fail", complete=True))
        entry["proof"]["report"] = summary.digest(report)
        (cache / (summary.digest(report) + ".report")).write_bytes(report)
        path.write_bytes(summary.encode(entry))
        self.assertEqual(self.run_cli(0)["counts"]["calls"], 1)


if __name__ == "__main__":
    unittest.main()
