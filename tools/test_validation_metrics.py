"""Regression tests for the pre-reuse validation benchmark."""

import json
import unittest
from unittest.mock import patch

import validation_metrics as metrics


class ValidationMetricsTest(unittest.TestCase):
    def test_complete_replays(self):
        rows = []
        with patch.object(metrics.subprocess, "run", wraps=metrics.subprocess.run) as compiler:
            metrics.benchmark(rows.append)
        calls = [call for call in compiler.call_args_list if call.args and call.args[0] == [metrics.sys.executable, *metrics.COMMAND]]
        self.assertEqual(len(calls), 18)
        self.assertEqual([row["pair"] for row in rows], [1] * 3 + [2] * 3 + [3] * 3)
        self.assertEqual([row["status"] for row in rows], ["fail", "pass", "pass"] * 3)
        for row in rows:
            self.assertEqual(row["version"], 1)
            self.assertEqual((row["calls"], row["rerun"], row["reused"]), (2, 2, 0))
            self.assertIsNone(row["tokens"])
            self.assertEqual(row["sources"]["tokens"], "unavailable")
            self.assertGreaterEqual(row["duration_ns"], 0)
        self.assertEqual(rows[1]["inputs"], rows[2]["inputs"])
        self.assertNotEqual(rows[0]["inputs"]["edited"], rows[1]["inputs"]["edited"])
        self.assertEqual(rows[0]["inputs"]["stable"], rows[1]["inputs"]["stable"])
        self.assertNotIn("flag = True", json.dumps(rows))

    def test_compiler_failure_on_edited_defect_stops_benchmark(self):
        rows = []
        failure = metrics.subprocess.CompletedProcess([], 1, stderr=b"MemoryError: /private/path")
        run = metrics.subprocess.run

        def fail_on_defect(*args, **kwargs):
            if kwargs.get("input") == metrics.PHASES["defect"]["edited"]:
                return failure
            return run(*args, **kwargs)

        with patch.object(metrics.subprocess, "run", side_effect=fail_on_defect):
            with self.assertRaisesRegex(RuntimeError, "Unexpected compiler exit code"):
                metrics.benchmark(rows.append)
        row, = rows
        self.assertEqual((row["pair"], row["phase"], row["status"]), (1, "defect", "error"))
        self.assertEqual(row["results"], {"stable": True})
        self.assertEqual((row["calls"], row["rerun"], row["reused"]), (2, 2, 0))
        self.assertNotIn("private", json.dumps(row))

    def test_zero_tokens_reuse_and_retry(self):
        def retry(name, source, run):
            self.assertEqual(source, metrics.FIXED[name])
            return name == "stable" or run() or run()

        rows = []
        with patch.object(metrics, "compile_source", side_effect=[False, True]) as compiler:
            metrics.measure_phase(1, "replay", retry, clock=iter([10, 52]).__next__,
                                  tokens=0, emit=rows.append)
        row, = rows
        self.assertEqual(row["duration_ns"], 42)
        self.assertEqual(row["tokens"], 0)
        self.assertEqual(row["sources"]["tokens"], "caller")
        self.assertEqual(compiler.call_count, 2)
        self.assertEqual((row["calls"], row["rerun"], row["reused"]), (2, 1, 1))

    def test_interrupted_phase_emits_partial_results_without_private_details(self):
        rows = []
        with patch.object(metrics, "compile_source", side_effect=[True, OSError("/private/path")]):
            with self.assertRaises(OSError):
                metrics.measure_phase(1, "correction", clock=iter([5, 15]).__next__, emit=rows.append)
        row, = rows
        self.assertEqual(row["duration_ns"], 10)
        self.assertEqual(row["status"], "error")
        self.assertEqual(row["results"], {"stable": True})
        self.assertEqual(row["calls"], 2)
        self.assertNotIn("private", json.dumps(row))
