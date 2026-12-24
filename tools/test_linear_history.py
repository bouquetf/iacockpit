"""Exercise the hook against real Git reference updates in a disposable repository."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class LinearHistoryTest(unittest.TestCase):
    def test_rejects_embedded_merge_even_on_fast_forward(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            def git(*args, check=True):
                return subprocess.run(["git", *args], cwd=directory, check=check,
                                      capture_output=True, text=True)

            git("init", "-b", "master")
            git("config", "user.name", "Test")
            git("config", "user.email", "test@example.invalid")
            shutil.copytree(root / ".githooks", Path(directory) / ".githooks")
            git("config", "core.hooksPath", ".githooks")
            install = [sys.executable, "-B", str(root / "tools/linear_history.py")]
            for _ in range(2):
                subprocess.run(install, cwd=directory, check=True)
            self.assertEqual(git("config", "--get", "core.hooksPath", check=False).returncode, 1)
            self.assertEqual(git("config", "--get", "merge.ff").stdout.strip(), "only")
            self.assertEqual(git("config", "--get", "pull.ff").stdout.strip(), "only")
            git("commit", "--allow-empty", "-m", "root")
            git("branch", "story/test")
            git("switch", "-c", "candidate")
            git("commit", "--allow-empty", "-m", "one")
            git("switch", "-c", "side", "master")
            git("commit", "--allow-empty", "-m", "two")
            git("merge", "--no-ff", "candidate", "-m", "merge")
            for branch in ("master", "story/test"):
                git("update-ref", "refs/heads/" + branch, "candidate")
                result = git("update-ref", "refs/heads/" + branch, "side", check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Non-linear history rejected", result.stderr)
                self.assertEqual(git("rev-parse", branch).stdout, git("rev-parse", "candidate").stdout)
            hook = Path(directory) / ".git/hooks/reference-transaction"
            hook.write_bytes(b"custom")
            self.assertNotEqual(subprocess.run(install, cwd=directory, capture_output=True).returncode, 0)
            self.assertEqual(hook.read_bytes(), b"custom")
