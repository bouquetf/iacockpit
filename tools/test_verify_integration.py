"""Check integration evidence in disposable Git repositories."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class IntegrationTest(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True,
                                       stderr=subprocess.PIPE).strip()

    def commit(self, path, data):
        (self.root / path).write_bytes(data)
        self.git("add", path)
        self.git("commit", "-m", path)
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.git("init", "-b", "master")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.commit("root", b"root")
        self.git("switch", "-c", "story/test")
        self.first = self.commit("one", b"one")
        self.tip = self.commit("two", b"\x00two")
        self.git("switch", "master")
        self.before = self.commit("other", b"unrelated")
        self.git("merge", "--squash", "story/test")
        self.git("commit", "-m", "squash")
        self.integrated = self.git("rev-parse", "HEAD")
        self.target = self.commit("other", b"later")
        self.git("update-ref", "refs/remotes/origin/master", self.target)

    def check(self, expected, ref="refs/heads/story/test", tip=None, target=None):
        original = self.git("rev-parse", ref)
        tool = Path(__file__).with_name("verify_integration.py").resolve()
        result = subprocess.run([sys.executable, "-B", str(tool), ref, tip or self.tip,
                                 self.before, self.integrated, target or self.target],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, expected, result.stderr)
        self.assertEqual(self.git("rev-parse", ref), original)

    def test_squash_and_replayed_source(self):
        self.check(True)
        self.git("switch", "-c", "replayed", self.before)
        self.git("cherry-pick", self.first, self.tip)
        replayed = self.git("rev-parse", "HEAD")
        self.git("switch", "master")
        self.check(True, "refs/heads/replayed", replayed)
        self.git("update-ref", "refs/remotes/origin/replayed", replayed)
        self.check(True, "refs/remotes/origin/replayed", replayed)

    def test_partial_or_extra_changes(self):
        self.git("branch", "partial", self.first)
        self.check(False, "refs/heads/partial", self.first)
        self.git("switch", "story/test")
        extra = self.commit("two", b"\x00changed")
        self.git("switch", "master")
        self.check(False, tip=extra)

    def test_active_branch_and_changed_target(self):
        self.check(False, target=self.integrated)
        self.check(False, "refs/heads/master", self.target)
        self.git("worktree", "add", "linked", "story/test")
        self.check(False)

    def test_changed_tip_even_when_content_is_identical(self):
        self.git("switch", "story/test")
        self.git("commit", "--allow-empty", "-m", "New work")
        self.git("switch", "master")
        self.check(False)

    def test_symbolic_ref_and_unintegrated_range(self):
        self.git("symbolic-ref", "refs/remotes/origin/alias", "refs/heads/story/test")
        self.check(False, "refs/remotes/origin/alias")
        self.integrated = self.tip
        self.check(False)
