"""Exercise role boundaries and review independence."""
import unittest

from workflow import check_missions


class GovernanceTests(unittest.TestCase):
    profiles = frozenset({"fix_backend", "qa_statique", "qa_correction"})

    @staticmethod
    def author():
        return dict(id="a", role="fix_backend", paths=["src/main"], scope="005", minutes=5)

    @staticmethod
    def review():
        return dict(id="b", role="qa_statique", paths=[], scope="005", minutes=5, reviews="a")

    def test_assignment(self):
        check_missions([self.author(), self.review()], self.profiles)

    def test_invalid_review(self):
        for delta in [dict(id="a"), dict(scope="006"), dict(reviews="x"), dict(paths=["src"]),
                      dict(role="unknown"), dict(minutes=0)]:
            with self.assertRaises(ValueError):
                check_missions([self.author(), self.review() | delta], self.profiles)

    def test_invalid_paths(self):
        for path in ["..", ".", ".git/config", "/tmp/file", "D:/path", "src/*", "src/../file"]:
            with self.assertRaises(ValueError):
                check_missions([self.author() | dict(paths=[path])], self.profiles)
        with self.assertRaises(ValueError):
            check_missions([self.author() | dict(role="qa_correction")], self.profiles)
