import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

complete = runpy.run_path(str(Path(__file__).with_name("complete_stories.py")))["complete"]

layers = runpy.run_path(str(Path(__file__).resolve().parents[1]
                           / ".agents/skills/story-plan-fr/scripts/plan.py"))["layers"]


def git(*args):
    subprocess.run(["git", *args], check=True, stdout=subprocess.DEVNULL)


class CompletionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        git("init", "-q", "-b", "master")
        self.root = Path("docs/stories")
        self.folder = self.root / "001"
        self.tasks = self.folder / "story"
        self.tasks.mkdir(parents=True)
        (self.tasks / "task-001-done.md").touch()
        self.result = self.folder / "cycles/001/resultat.json"
        self.result.parent.mkdir(parents=True)
        self.result.write_text('{"verdict":"GO","decision":"RENDRE","restantes":[]}')
        (self.folder / "story.md").write_text("## Dépendances\n", encoding="utf-8")
        self.other = self.root / "002/story.md"
        self.other.parent.mkdir()
        self.other.write_text("## Dépendances\n[#001](../001/story.md#test)\n", encoding="utf-8")
        self.commit()

    def commit(self):
        git("add", ".")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org",
            "commit", "-qm", "test: create fixture")
        git("update-ref", "refs/remotes/origin/master", "HEAD")

    def candidate(self):
        target = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        git("switch", "-q", "-c", "story/001-delivery")
        self.result.write_text('{"verdict":"GO","decision":"RENDRE","restantes":[],"audit":"delivery"}')
        index = self.folder / "validation/delivery/index.md"
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text("# Story 001 GO")
        for filename in ("bilan.md", "transmis.md"):
            (self.result.parent / filename).write_text("Reported")
        self.commit()
        git("update-ref", "refs/remotes/origin/master", target)
        return target

    def test_prepare_in_delivery_branch_without_moving_master(self):
        target = self.candidate()
        complete(["001"], prepare_on=target)
        self.assertEqual(layers(self.root), [["002"]])
        self.assertIn("001-done/story.md", self.other.read_text(encoding="utf-8"))
        self.assertEqual(subprocess.check_output(["git", "rev-parse", "master"], text=True).strip(), target)

    def test_prepare_rejects_stale_base_other_story_and_partial_handoff(self):
        target = self.candidate()
        for ids, base in ((["001"], "0" * 40), (["002"], target), (["001", "002"], target)):
            with self.assertRaises(ValueError):
                complete(ids, prepare_on=base)
        (self.result.parent / "transmis.md").write_text(" ")
        self.commit()
        git("update-ref", "refs/remotes/origin/master", target)
        with self.assertRaises(ValueError):
            complete(["001"], prepare_on=target)
        self.assertTrue(self.folder.exists())

    def test_prepare_refuses_reformatted_existing_audit(self):
        index = self.folder / "validation/delivery/index.md"
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text("# Story 001 GO ")
        self.commit()
        target = self.candidate()
        with self.assertRaisesRegex(ValueError, "already present"):
            complete(["001"], prepare_on=target)

    def test_prepare_refuses_inconsistent_evidence(self):
        target = self.candidate()
        (self.folder / "validation/delivery/index.md").write_text("# Story 001 NO GO")
        self.commit()
        git("update-ref", "refs/remotes/origin/master", target)
        with self.assertRaisesRegex(ValueError, "mismatch"):
            complete(["001"], prepare_on=target)

    def test_prepare_refuses_non_linear_history(self):
        target = self.candidate()
        git("switch", "-q", "-c", "other", target)
        Path("other").touch()
        self.commit()
        git("switch", "-q", "story/001-delivery")
        git("-c", "user.name=Test", "-c", "user.email=test@example.org", "merge", "-q", "--no-edit", "other")
        git("update-ref", "refs/remotes/origin/master", target)
        with self.assertRaisesRegex(ValueError, "linear"):
            complete(["001"], prepare_on=target)

    def test_completed_dependency_and_idempotence(self):
        self.assertEqual(layers(self.root), [["001"], ["002"]])
        complete(["001"])
        self.assertIn("../001-done/story.md#test", self.other.read_text(encoding="utf-8"))
        self.assertEqual(layers(self.root), [["002"]])
        self.assertTrue((self.root / "001-done/cycles/001/resultat.json").exists())
        self.commit()
        complete(["001"])

    def test_collision_and_duplicate(self):
        (self.root / "001-done").mkdir()
        (self.root / "001-done/story.md").touch()
        self.commit()
        with self.assertRaises(ValueError):
            complete(["001"])
        with self.assertRaises(ValueError):
            layers(self.root)

    def test_new_cycle_prevents_completion(self):
        (self.folder / "cycles/002").mkdir()
        (self.folder / "cycles/002/plan.json").touch()
        self.commit()
        with self.assertRaises(FileNotFoundError):
            complete(["001"])
        self.assertTrue(self.folder.exists())

    def test_pending_requires_recorded_optional_decision(self):
        (self.tasks / "task-002.md").touch()
        self.commit()
        with self.assertRaises(ValueError):
            complete(["001"])
        self.result.write_text(json.dumps(dict(verdict="GO avec réserves",
                                               decision="RENDRE_AVEC_RESERVES", restantes=["002"])))
        self.commit()
        complete(["001"])
        self.assertTrue((self.root / "001-done/story/task-002.md").exists())

    def test_dirty_or_unmerged_checkout(self):
        Path("local").touch()
        with self.assertRaises(ValueError):
            complete(["001"])
        self.commit()
        git("update-ref", "refs/remotes/origin/master", "HEAD^")
        with self.assertRaises(ValueError):
            complete(["001"])
