"""Exercise role boundaries and review independence."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from workflow import check_requirements, check_missions


class RequirementTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.docs = Path(directory.name)
        self.story = self.docs / "stories/001"
        self.tasks = self.story / "story"
        self.tasks.mkdir(parents=True)
        self.spec = self.docs / "specification/topic.md"
        self.spec.parent.mkdir()
        self.spec.write_text("### NFR-A11Y-001\n### NFR-PERF-002\n", encoding="utf-8")
        self.declare(self.story / "story.md", "NFR-A11Y-001 NFR-PERF-002")
        self.declare(self.tasks / "task-001-done.md", "NFR-A11Y-001")
        self.declare(self.tasks / "task-002.md", "NFR-PERF-002")

    @staticmethod
    def declare(path, values):
        path.write_text(f"- NFR: {values}\n", encoding="utf-8")

    def test_completed_and_open_tasks(self):
        check_requirements(self.docs, "001")

    def test_missing_or_unrelated_assignment(self):
        for value in ("NONE", "NFR-OTHER-003", "invalid"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.declare(self.tasks / "task-002.md", value)
                check_requirements(self.docs, "001")

    def test_missing_and_duplicate_source(self):
        for text in ("", "### NFR-A11Y-001\n### NFR-A11Y-001"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.spec.write_text(text, encoding="utf-8")
                check_requirements(self.docs, "001")

    def test_legacy_and_explicit_exclusion(self):
        (self.story / "story.md").write_text("# Legacy", encoding="utf-8")
        check_requirements(self.docs, "001")
        self.declare(self.story / "story.md", "NONE")
        for path in self.tasks.glob("*.md"):
            self.declare(path, "NONE")
        check_requirements(self.docs, "001")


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

    def test_independent_readers(self):
        for role in ("iaflow_pr_reviewer", "iaflow_alignment_verifier"):
            profiles = self.profiles | {role}
            reader = self.review() | dict(role=role)
            check_missions([self.author(), reader], profiles)
            for delta in [dict(id="a"), dict(scope="006"), dict(reviews="x"), dict(paths=["src"])]:
                with self.subTest(role=role, delta=delta), self.assertRaises(ValueError):
                    check_missions([self.author(), reader | delta], profiles)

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
