"""Verify Python collection and isolation without starting a shared service."""

from pathlib import Path
import hashlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, call, patch

from . import python_checks as checks
from .isolation import Sandbox, run_python


def proof():
    suite = dict(collected=1, tests=1, failures=0, errors=0, skipped=0, expectedFailures=0,
                 unexpectedSuccesses=0, durationMs=0, exitCode=0)
    return dict(image=checks.IMAGE, version=checks.VERSION, git="2.39.5", tools=suite, loop=suite.copy())


class PythonTests(unittest.TestCase):
    def test_discovery(self):
        with tempfile.TemporaryDirectory() as root:
            script = checks.DISCOVER.replace('os.chdir("/tmp/src")', '')
            path = Path(root) / "test_fixture.py"
            for body, expected in (("", 1), ("print('private')", 0), ("self.fail()", 1),
                                   ("self.skipTest('skip')", 1), ("raise Exception()", 1)):
                with self.subTest(body=body):
                    path.write_text("import unittest\nclass Test(unittest.TestCase):\n"
                                    "    def test_one(self):\n        " + body if body else "")
                    result = subprocess.run([sys.executable, "-I", "-B", "-c", script, "."],
                                            cwd=root, capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, expected, result.stderr)
                    self.assertEqual(len(result.stdout.split()), 7)

    @patch("ci.isolation.candidate", return_value=(b"archive", dict(testedSha="a" * 40)))
    @patch("ci.isolation.check_collision")
    @patch("ci.isolation.run_python")
    @patch("ci.isolation.docker")
    def test_failure_prevents_network_creation(self, docker, run, collision, candidate):
        evidence = Mock(data=dict(requestedSha="a" * 40, attempt="test", targetSha="", phase="source"))
        sandbox = Sandbox("owner", evidence)
        failed = proof()
        loop = failed["loop"]
        assert isinstance(loop, dict)
        loop.update(failures=1, exitCode=1)
        run.return_value = failed
        sandbox.prepare(Mock(), Mock())
        candidate.assert_called_once_with(unittest.mock.ANY, "a" * 40, "", False)
        self.assertEqual(sandbox.run("quick", Mock()), ("incomplete Python suite", dict(python=failed), None))
        self.assertEqual(evidence.data["testedSha"], "a" * 40)
        self.assertEqual(evidence.data["sourceSha256"], hashlib.sha256(b"archive").hexdigest())
        evidence.save.assert_called_once()
        docker.assert_not_called()

    def test_collection(self):
        success = (0, b"1 1 0 0 0 0 0")
        for end, valid in ((success, True), ((1, success[1]), False), ((0, b"2 1 0 0 0 0 0"), False),
                           ((0, b"0 0 0 0 0 0 0"), False), ((0, b"1 1 0 0 1 0 0"), False)):
            bounded = Mock(side_effect=[(0, b"Python 3.13.7"), (0, b"git version 2.39.5"), success, end])
            actual = checks.collect("id", Mock(), bounded)
            self.assertEqual(checks.complete(actual), valid)
            self.assertEqual([entry.args[1][-1] for entry in bounded.call_args_list[2:]],
                             ["tools", ".agents/skills/story-loop-fr/scripts"])

    @patch("ci.isolation.docker", return_value="id")
    @patch("ci.isolation.bounded", side_effect=[(0, b"Python 3.13.7"), (0, b"git version 2.39.5"),
                                               (0, b"private output")])
    def test_invalid_output_still_cleans_up(self, bounded, docker):
        with self.assertRaisesRegex(ValueError, "^Missing Python counters$"):
            run_python("test", ["--label", "owner"], b"archive", Mock())
        args = docker.call_args_list[0].args
        self.assertEqual(args[:6], ("create", "--pull=never", "--network", "none", "--label", "owner"))
        self.assertIn(checks.IMAGE, args)
        self.assertIn("--read-only", args)
        self.assertIn(call("exec", "-i", "id", "tar", "-xf", "-", "-C", "/tmp/src", data=b"archive"),
                      docker.call_args_list)
        self.assertEqual(docker.call_args, call("rm", "-fv", "id"))
