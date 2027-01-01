"""Exercise the documentation classifier against real temporary Git trees."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import delivery_scope as scope
else:
    import delivery_scope as scope


class ScopeTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Review", "-c", "user.email=test@example.org",
                                        "-c", "commit.gpgsign=false", *args], cwd=self.root, text=True).strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "Fixture")
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(scope, "ROOT", self.root))
        self.git("init", "-q")
        self.source = self.root / "docs/stories/073"
        self.dest = self.source.with_name("073-done")
        self.source.mkdir(parents=True)
        (self.source / "story.md").write_text("criteria")
        (self.source / "test.json").write_text("{}")
        (self.root / scope.PLAN).write_text("open")
        self.base = self.commit()

    def check_review_only(self, result):
        self.assertTrue(result["scopeReviewRequired"])
        self.assertEqual(result["packageAction"], "none")
        self.assertEqual(set(result["requires"]), {"exact-jenkins", "independent-review", "human-approval"})
        self.assertFalse(any(result[k] for k in ("promotionAuthorized", "receiptIssued", "mergeAuthorized")))

    def test_move_with_plan_has_no_release_rights(self):
        self.source.rename(self.dest)
        (self.root / scope.PLAN).write_text("closed")
        result = scope.classify("073", self.base, self.commit())
        self.assertEqual(result["profile"], "ARCHIVE")
        self.check_review_only(result)

    def test_edited_evidence_falls_back_to_full(self):
        self.source.rename(self.dest)
        (self.dest / "test.json").write_text("changed")
        self.assertEqual(scope.classify("073", self.base, self.commit())["profile"], "FULL")

    def test_workflow_file_always_requires_full_review(self):
        self.source.rename(self.dest)
        (self.root / "AGENTS.md").write_text("new instructions")
        self.assertEqual(scope.classify("073", self.base, self.commit())["profile"], "FULL")

    def test_documentation_is_bound_to_one_story_and_one_commit(self):
        (self.source / "story.md").write_text("new scope")
        head = self.commit()
        result = scope.classify("073", self.base, head)
        self.assertEqual(result["profile"], "STORY_DOCS")
        self.check_review_only(result)
        self.assertEqual(scope.classify("074", self.base, head)["profile"], "FULL")
        (self.source / "story.md").write_text("more")
        later = self.commit()
        self.assertEqual(scope.classify("073", self.base, later)["profile"], "FULL")
        with self.assertRaises(ValueError):
            scope.classify("073", later, head)

    def test_binary_or_deleted_story_requires_full_review(self):
        (self.source / "story.md").write_bytes(b"opaque\x00")
        head = self.commit()
        self.assertEqual(scope.classify("073", self.base, head)["profile"], "FULL")
        (self.source / "story.md").unlink()
        self.assertEqual(scope.classify("073", head, self.commit())["profile"], "FULL")

    def test_only_link_rewrites_are_accepted_outside_the_archive(self):
        sibling = self.source.parent / "074/story.md"
        sibling.parent.mkdir()
        guide = self.root / "docs/functional/073.md"
        guide.parent.mkdir()
        guide.write_text("[guide](../stories/073/story.md#limits)")
        sibling.write_text("[prior](../073/story.md)")
        base = self.commit()
        self.source.rename(self.dest)
        sibling.write_text("[prior](../073-done/story.md)")
        guide.write_text("[guide](../stories/073-done/story.md#limits)")
        self.assertEqual(scope.classify("073", base, self.commit())["profile"], "ARCHIVE")
        self.git("checkout", "-q", "--detach", base)
        self.source.rename(self.dest)
        sibling.write_text("changed criteria [prior](../073-done/story.md)")
        self.assertEqual(scope.classify("073", base, self.commit())["profile"], "FULL")
