"""Exercise the actual CLI in disposable stories with simulated Git identity."""
import contextlib
import hashlib
import io
import json
from functools import cached_property
from itertools import product
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import cycle

class LoopTest(unittest.TestCase):
    branch = "main"
    head = "abc"

    @cached_property
    def workspace(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        root = directory / "docs/stories/001"
        tasks = root / "story"
        tasks.mkdir(parents=True)
        (root / "story.md").write_text("Story 001")
        (tasks / "task-001.md").write_text(self.task_text(), encoding="utf8")
        return directory

    @property
    def root(self):
        return self.workspace / "docs/stories/001"

    @property
    def tasks(self):
        return self.root / "story"

    @staticmethod
    def task_text(dep=None):
        deptext = "Tâche #" + dep if dep else "Aucune"
        return "- Dépend de : " + deptext

    def task(self, num, dep=None):
        (self.tasks / f"task-{num}.md").write_text(self.task_text(dep), encoding="utf8")

    def test_quality_assignments(self):
        for label in ("Relecture", "Relecture indépendante", "Relecteur"):
            for separator, quote in ((" · ", "`"), ("\n- ", "")):
                body = f"- Responsable : {quote}fix_backend{quote}{separator}{label} : {quote}qa_architecture{quote}"
                (self.tasks / "task-001.md").write_text(body, encoding="utf8")
                task = cycle.inventory(self.root)["taches"]["001"]
                self.assertEqual((task["responsable"], task["relecture"]), ("fix_backend", "qa_architecture"))

    def test_assignment_038_and_invalid_profiles(self):
        self.assertEqual(cycle.assignment("- Responsable : fix_contrat\n- Relecteur : qa_regression", "038"),
                         ["fix_contrat", "qa_regression"])
        for body in ("- Constats : M01", "Responsable : fix_backend",
                     "Responsable : x\nRelecture : y", "Responsable : fix_missing\nRelecture : qa_statique",
                     "Responsable : fix_backend\nRelecture : qa_statique\nRelecteur : qa_metier"):
            with self.assertRaises(ValueError):
                cycle.assignment(body, "038")

    def restart(self, number="001", *flags):
        return self.cmd("debut", "--accord", number, "--objectif", "Fix the blocker", *flags)

    def test_mandate_allows_one_explicit_continuation_after_delivery(self):
        self.cmd("debut", "--mandat", "  Fix the blocker  ")
        self.assertIn("REPRISE", self.cmd("debut"))
        self.close("001")
        self.task("002", "001")
        result = self.audit("first", "NO GO")
        self.assertEqual(result["decision"], "CONTINUER")
        self.assertIs(result["humanDecisionRequired"], False)
        first = self.root / "cycles/001"
        self.assertEqual(json.loads((first / "plan.json").read_bytes())["mandate"], "Fix the blocker")
        for report in ("bilan.md", "transmis.md"):
            for content in ("", "  \n", "Report"):
                with self.assertRaises(ValueError):
                    self.cmd("debut", "--poursuivre", "001")
                (first / report).write_text(content)
        for flags in ((), ("--poursuivre", "1"), ("--poursuivre", "002"),
                      ("--mandat", "New scope")):
            with self.assertRaises(ValueError):
                self.cmd("debut", *flags)
        self.cmd("debut", "--poursuivre", "001")
        second = json.loads((self.root / "cycles/002/plan.json").read_bytes())
        self.assertEqual((second["attempt"], second["continuedAfter"], second["objective"]),
                         (2, "001", "Fix the blocker"))
        self.assertNotIn("approvedAfter", second)
        self.assertEqual(second["ordre"], ["002"])
        self.close("002")
        self.task("003")
        result = self.audit("second", "NO GO")
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["cycle-budget"]))
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        for number in ("001", "002"):
            with self.assertRaises(ValueError):
                self.cmd("debut", "--poursuivre", number)
        self.assertFalse((self.root / "cycles/003").exists())

    def test_continuation_requires_the_reported_target_and_exact_task_inventory(self):
        self.cmd("debut", "--mandat", "Fix the blocker")
        self.close("001")
        self.task("002", "001")
        self.audit("first", "NO GO")
        self.delivered()

        def refused(message):
            with self.assertRaisesRegex(ValueError, message):
                self.cmd("debut", "--poursuivre", "001")
            self.assertFalse((self.root / "cycles/002").exists())

        for field in ("branch", "head"):
            with self.subTest(field=field), patch.object(self, field, "other"):
                refused("Git target")
        for path, error in ((self.root / "story.md", "Story changed"),
                            (self.tasks / "task-001-done.md", "Task inventory"),
                            (self.tasks / "task-002.md", "Task inventory")):
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(original + b"\nChanged scope")
                refused(error)
                path.write_bytes(original)
        self.task("003")
        refused("Task inventory")

    def start_with_completed_task(self):
        self.close("001")
        self.task("002")
        self.cmd("debut", "--mandat", "Preserve completed tasks")
        self.close("002")
        self.task("003", "002")
        return self.tasks / "task-001-done.md"

    def assert_completed_drift_blocks_continuation(self):
        result = self.audit("first", "NO GO")
        self.assertEqual(result["nouvelles"], ["003"])
        self.assertEqual(result["cloturees"], ["002"])
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["completed-changed"]))
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())

    def test_completed_task_reopened_before_report_is_not_new(self):
        self.start_with_completed_task().rename(self.tasks / "task-001.md")
        self.assert_completed_drift_blocks_continuation()

    def test_completed_task_modified_before_report(self):
        self.start_with_completed_task().write_bytes(b"Changed scope")
        self.assert_completed_drift_blocks_continuation()

    def test_completed_task_deleted_before_report(self):
        self.start_with_completed_task().unlink()
        self.assert_completed_drift_blocks_continuation()

    def test_completed_task_added_outside_the_plan(self):
        self.start_with_completed_task()
        self.task("004")
        self.close("004")
        self.assert_completed_drift_blocks_continuation()

    def test_completed_task_stays_protected_across_both_attempts(self):
        prompt = self.start_with_completed_task()
        original = prompt.read_bytes()
        first = json.loads((self.root / "cycles/001/plan.json").read_bytes())
        self.assertEqual(first["completedFingerprints"], {"001": hashlib.sha256(original).hexdigest()})
        result = self.audit("first", "NO GO")
        self.assertEqual((result["cloturees"], result["nouvelles"]), (["002"], ["003"]))
        self.assertIs(result["humanDecisionRequired"], False)
        self.delivered()
        prompt.write_bytes(original + b"\n")
        with self.assertRaisesRegex(ValueError, "Task inventory"):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())
        prompt.write_bytes(original)
        self.cmd("debut", "--poursuivre", "001")
        second = json.loads((self.root / "cycles/002/plan.json").read_bytes())
        self.assertEqual(second["ordre"], ["003"])
        self.assertEqual(second["completedFingerprints"], result["taskInventory"]["completedFingerprints"])
        self.close("003")
        prompt.unlink()
        with self.assertRaisesRegex(ValueError, "Completed tasks changed"):
            self.audit("second", "GO")
        self.assertFalse((self.root / "cycles/002/resultat.json").exists())
        prompt.write_bytes(original)
        self.assertEqual(json.loads(self.cmd("bilan", "--audit", "second"))["decision"], "RENDRE")

    def test_completed_task_missing_from_legacy_plan_requires_manual_continuation(self):
        self.start_with_completed_task()
        path = self.root / "cycles/001/plan.json"
        plan = json.loads(path.read_bytes())
        del plan["completedFingerprints"]
        path.write_text(json.dumps(plan), encoding="utf8")
        result = self.audit("first", "NO GO")
        self.assertEqual(result["decision"], "CONTINUER")
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())
        self.restart()

    def test_completed_task_inventory_at_report_cannot_replace_the_initial_baseline(self):
        self.start_with_completed_task()
        self.audit("first", "NO GO")
        self.delivered()
        path = self.root / "cycles/001/plan.json"
        plan = json.loads(path.read_bytes())
        del plan["completedFingerprints"]
        for baseline in ({}, {"completedFingerprints": {}}, {"completedFingerprints": {"001": "changed"}}):
            with self.subTest(baseline=baseline):
                path.write_text(json.dumps({**plan, **baseline}), encoding="utf8")
                with self.assertRaises(ValueError):
                    self.cmd("debut", "--poursuivre", "001")
                self.assertFalse((self.root / "cycles/002").exists())
        self.restart()

    def test_continuation_checks_open_and_closed_http_examples(self):
        initial = self.tasks / "task-001-examples.http"
        initial.write_bytes(b"GET /original\r\n")
        self.cmd("debut", "--mandat", "Initial scope")
        closed = initial.rename(self.tasks / "task-001-examples-done.http")
        self.close("001")
        self.task("002", "001")
        pending = self.tasks / "task-002-examples.http"
        pending.write_bytes(b"GET /correction\n")
        result = self.audit("first", "NO GO")
        self.assertEqual(result["decision"], "CONTINUER")
        self.delivered()

        def refused():
            with self.assertRaisesRegex(ValueError, "Task inventory"):
                self.cmd("debut", "--poursuivre", "001")
            self.assertFalse((self.root / "cycles/002").exists())

        for path, other in ((closed, initial), (pending, self.tasks / "task-002-examples-done.http")):
            original = path.read_bytes()
            path.write_bytes(original + b"GET /changed\n")
            refused()
            path.unlink()
            refused()
            other.write_bytes(original)
            refused()
            path.write_bytes(original)
            refused()
            other.unlink()
        self.cmd("debut", "--poursuivre", "001")
        self.assertIn("REPRISE", self.cmd("debut"))
        pending.rename(self.tasks / "task-002-examples-done.http")
        self.close("002")
        self.assertEqual(self.audit("second", "GO")["decision"], "RENDRE")

    def test_continuation_rechecks_initial_http_inventory_after_delivery(self):
        initial = self.tasks / "task-001-examples.http"
        initial.write_bytes(b"GET /original\n")
        self.cmd("debut", "--mandat", "Initial scope")
        closed = initial.rename(self.tasks / "task-001-examples-done.http")
        self.close("001")
        self.task("002", "001")
        (self.tasks / "task-002-examples.http").write_bytes(b"GET /correction\n")
        result = self.audit("first", "NO GO")
        self.assertIs(result["humanDecisionRequired"], False)
        self.delivered()
        path = self.root / "cycles/001/plan.json"
        original = path.read_bytes()
        plan = json.loads(original)
        digest = plan.pop("exampleFingerprints")[initial.name]
        for change in ({}, {"exampleFingerprints": None}, {"exampleFingerprints": {}},
                       {"exampleFingerprints": {initial.name: "0" * 64}},
                       {"exampleFingerprints": {closed.name: digest}}):
            with self.subTest(change=change):
                path.write_text(json.dumps({**plan, **change}), encoding="utf8")
                with self.assertRaises(ValueError):
                    self.cmd("debut", "--poursuivre", "001")
                self.assertFalse((self.root / "cycles/002").exists())
        path.write_bytes(original)
        self.cmd("debut", "--poursuivre", "001")
        second = json.loads((self.root / "cycles/002/plan.json").read_bytes())
        self.assertEqual(second["exampleFingerprints"], result["taskInventory"]["exampleFingerprints"])
        self.assertEqual(second["ordre"], ["002"])

    def test_legacy_report_without_plan_fingerprint_requires_manual_continuation(self):
        self.cmd("debut", "--mandat", "Initial scope")
        result = self.audit("first", "NO GO")
        self.delivered()
        result.pop("planFingerprint", None)
        (self.root / "cycles/001/resultat.json").write_text(json.dumps(result), encoding="utf8")
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())
        self.restart()

    def test_mandate_pauses_when_an_initial_http_example_changes(self):
        example = self.tasks / "task-001-examples.http"
        example.write_bytes(b"GET /initial\n")
        self.cmd("debut", "--mandat", "Initial scope")
        example.write_bytes(b"GET /changed\n")
        result = self.audit("first", "NO GO")
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["example-changed"]))
        self.assertIs(result["humanDecisionRequired"], True)

    def test_mandate_checks_http_example_content_at_closure(self):
        example = self.tasks / "task-001-examples.http"
        example.write_bytes(b"GET /initial\n")
        self.cmd("debut", "--mandat", "Initial scope")
        closed = example.rename(self.tasks / "task-001-examples-done.http")
        closed.write_bytes(b"GET /changed\n")
        self.close("001")
        self.task("002")
        result = self.audit("first", "NO GO")
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["example-changed"]))

    def test_mandate_rejects_go_when_a_completed_http_example_disappears(self):
        self.close("001")
        example = self.tasks / "task-001-examples-done.http"
        example.write_bytes(b"GET /original\n")
        self.cmd("debut", "--mandat", "Initial scope")
        example.unlink()
        with self.assertRaisesRegex(ValueError, "HTTP examples changed"):
            self.audit("first", "GO")
        self.assertFalse((self.root / "cycles/001/resultat.json").exists())

    def test_legacy_mandate_without_example_fingerprints_can_finish_manually(self):
        self.cmd("debut", "--mandat", "Initial scope")
        plan = self.root / "cycles/001/plan.json"
        legacy = json.loads(plan.read_bytes())
        del legacy["exampleFingerprints"]
        plan.write_text(json.dumps(legacy), encoding="utf8")
        result = self.audit("first", "NO GO")
        self.assertEqual(result["decision"], "CONTINUER")
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.restart()
        (self.tasks / "task-001-examples-done.http").write_bytes(b"GET /manual\n")
        self.close("001")
        self.assertEqual(self.audit("second", "GO")["decision"], "RENDRE")

    def test_legacy_inventory_without_example_fingerprints_requires_approval(self):
        self.cmd("debut", "--mandat", "Initial scope")
        result = self.audit("first", "NO GO")
        self.delivered()
        result["taskInventory"].pop("exampleFingerprints", None)
        (self.root / "cycles/001/resultat.json").write_text(json.dumps(result), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Task inventory"):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())
        self.restart()

    def test_mandate_does_not_override_a_pause_or_carry_over_to_a_new_series(self):
        self.cmd("debut", "--mandat", "Initial scope")
        result = self.audit("first", "NO GO", "- Blocage externe : oui")
        self.assertEqual(result["decision"], "PAUSE")
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.restart("001", "--nouvelle")
        result = self.audit("second", "NO GO")
        self.assertEqual(result["decision"], "CONTINUER")
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "002")

    def test_new_series_mandate_requires_explicit_approval_after_pause(self):
        self.cmd("debut")
        self.audit("blocked", "NO GO", "- Blocage externe : oui")
        self.delivered()
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle", "--mandat", "Different objective")
        self.restart("001", "--nouvelle", "--mandat", "Fix the blocker")
        result = self.audit("unblocked", "NO GO")
        self.assertEqual((result["attempt"], result["mandate"]), (1, "Fix the blocker"))
        self.delivered()
        self.cmd("debut", "--poursuivre", "002")
        self.close("001")
        result = self.audit("last", "GO")
        self.assertEqual(result["decision"], "RENDRE")
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "003")

    def test_mandate_rejects_an_audit_changed_after_the_report(self):
        self.cmd("debut", "--mandat", "Initial scope")
        self.assertIs(self.audit("first", "NO GO")["humanDecisionRequired"], False)
        self.delivered()
        index = self.root / "validation/first/index.md"
        with index.open("a", encoding="utf8") as audit:
            audit.write("- Blocage externe : oui\n")
        with self.assertRaisesRegex(ValueError, "Audit changed"):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())

    def test_mandate_pauses_when_an_original_open_prompt_changes_before_the_report(self):
        self.cmd("debut", "--mandat", "Initial scope")
        with (self.tasks / "task-001.md").open("a", encoding="utf8") as prompt:
            prompt.write("\nExpanded scope")
        self.task("002")
        result = self.audit("first", "NO GO")
        self.assertEqual(result["nouvelles"], ["002"])
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["prompt-changed"]))
        self.assertIs(result["humanDecisionRequired"], True)
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())

    def test_optional_task_cannot_hide_a_changed_initial_prompt(self):
        prompt = self.tasks / "task-001.md"
        original = prompt.read_bytes()
        self.cmd("debut", "--mandat", "Initial scope")
        first = self.root / "cycles/001"
        (first / "reserves.md").write_text("Optional follow-up")
        audit = self.root / "validation/optional"
        audit.mkdir(parents=True)
        (audit / "index.md").write_text("# Story 001 - GO avec réserves\n", encoding="utf8")
        prompt.write_bytes(original + b"\nExpanded scope")
        args = ("bilan", "--audit", "optional", "--facultatives")
        with self.assertRaisesRegex(ValueError, "Open prompts changed"):
            self.cmd(*args)
        self.assertFalse((first / "resultat.json").exists())
        prompt.write_bytes(original)
        self.assertEqual(json.loads(self.cmd(*args))["decision"], "RENDRE_AVEC_RESERVES")

    def test_story_changed_before_report_needs_a_decision(self):
        self.cmd("debut", "--mandat", "Initial scope")
        (self.root / "story.md").write_text("New scope")
        with self.assertRaisesRegex(ValueError, "Story changed"):
            self.cmd("debut")
        result = self.audit("first", "NO GO")
        self.assertEqual((result["decision"], result["reasons"]), ("PAUSE", ["story-changed"]))
        self.assertIs(result["humanDecisionRequired"], True)

    def test_changed_story_blocks_both_positive_verdicts_until_restored(self):
        story = self.root / "story.md"
        original = story.read_bytes()
        self.cmd("debut", "--mandat", "Initial scope")
        self.close("001")
        story.write_bytes(b"New scope")
        for name, verdict in (("ready", "GO"), ("optional", "GO avec réserves")):
            with self.subTest(verdict=verdict):
                with self.assertRaisesRegex(ValueError, "Story changed"):
                    self.audit(name, verdict)
                self.assertFalse((self.root / "cycles/001/resultat.json").exists())
        story.write_bytes(original)
        self.assertEqual(json.loads(self.cmd("bilan", "--audit", "ready"))["decision"], "RENDRE")

    def test_continuation_rejects_inconsistent_results(self):
        self.cmd("debut", "--mandat", "Fix the blocker")
        original = self.audit("first", "NO GO")
        self.delivered()
        report = self.root / "cycles/001/resultat.json"
        for field, value in (("humanDecisionRequired", True), ("verdict", "GO"), ("decision", "PAUSE"),
                             ("attempt", 2), ("attempt", True), ("mandate", "Other"),
                             ("restantes", []), ("taskInventory", None)):
            with self.subTest(field=field):
                report.write_text(json.dumps({**original, field: value}), encoding="utf8")
                with self.assertRaises(ValueError):
                    self.cmd("debut", "--poursuivre", "001")
        self.assertFalse((self.root / "cycles/002").exists())

    def test_ambiguous_or_misplaced_start_options_are_rejected(self):
        for args in (("plan", "--mandat", "Fix"), ("bilan", "--poursuivre", "001"),
                     ("debut", "--poursuivre", "001"), ("debut", "--mandat", " "),
                     ("debut", "--mandat", "Fix", "--mandat", "Other")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.cmd(*args)
        self.cmd("debut", "--mandat", "Fix the blocker")
        for flags in (("--mandat", "Other"), ("--poursuivre", "001")):
            with self.assertRaises(ValueError):
                self.cmd("debut", *flags)
        self.audit("first", "NO GO")
        self.delivered()
        for flags in (("--mandat", "Fix"), ("--objectif", "Fix"), ("--accord", "001"),
                      ("--nouvelle",), ("--facultatives",), ("--audit", "first"),
                      ("--poursuivre", "001")):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                self.cmd("debut", "--poursuivre", "001", *flags)
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle", "--mandat", "Fix the blocker")
        self.restart()
        plan = json.loads((self.root / "cycles/002/plan.json").read_bytes())
        self.assertEqual(plan["approvedAfter"], "001")
        self.assertNotIn("continuedAfter", plan)
        self.assertNotIn("mandate", plan)

    def test_user_choice_is_bound_to_the_last_report(self):
        with self.assertRaises(ValueError):
            self.restart()
        self.cmd("debut")
        with self.assertRaises(ValueError):
            self.restart()
        self.assertTrue(self.audit("first", "NO GO")["humanDecisionRequired"])
        with self.assertRaises(ValueError):
            self.restart()
        self.delivered()
        for flags in ((), ("--nouvelle",), ("--accord", "001", "--objectif", "  "),
                      ("--accord", "002", "--objectif", "Fix")):
            with self.assertRaises(ValueError):
                self.cmd("debut", *flags)
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle")
        self.restart()
        plan = json.loads((self.root / "cycles/002/plan.json").read_text(encoding="utf8"))
        self.assertEqual((plan["approvedAfter"], plan["objective"]), ("001", "Fix the blocker"))

    def test_renumbering_and_budget_survive_restart(self):
        for name, old, new in (("first","001","002"), ("second","002","003")):
            self.cmd("debut") if name == "first" else self.restart()
            self.close(old)
            self.task(new)
            result = self.audit(name, "NO GO", f"| [M{new}](M{new}.md) |\n- Cause stable : api.contract")
            self.delivered()
        self.assertEqual(result["decision"], "PAUSE")
        self.assertEqual(set(result["reasons"]), {"cycle-budget", "recurring-finding"})
        with self.assertRaises(ValueError):
            self.cmd("debut")
        self.restart("002", "--nouvelle")
        self.assertEqual(self.audit("third","NO GO","| [N11](N11.md) |")["attempt"], 1)

    def test_external_blocker(self):
        self.cmd("debut")
        self.assertEqual(self.audit("blocked","NO GO","- Blocage externe : oui")["decision"], "PAUSE")

    def close(self, num):
        (self.tasks / f"task-{num}.md").rename(self.tasks / f"task-{num}-done.md")

    def cmd(self, *args):
        buf = io.StringIO()
        git = [str(self.workspace), self.branch, self.head]
        with contextlib.chdir(self.workspace), \
             patch("sys.argv", ["cycle.py", args[0], "story-1", *args[1:]]), \
             patch("subprocess.check_output", side_effect=git), contextlib.redirect_stdout(buf):
            cycle.main()
        return buf.getvalue()

    def audit(self, name, verdict, issue=""):
        d = self.root / "validation" / name
        d.mkdir(parents=True)
        (d / "index.md").write_text(f"# Story 001 — {verdict}\n" + issue, encoding="utf8")
        return json.loads(self.cmd("bilan", "--audit", name))

    def delivered(self):
        folder = sorted((self.root / "cycles").iterdir())[-1]
        (folder/"bilan.md").write_text("Summary")
        (folder/"transmis.md").write_text("Sent")

    def test_external_blocker_pauses_with_open_tasks(self):
        self.cmd("debut")
        result = self.audit("first", "NO GO", "- Blocage externe : oui")
        self.assertEqual(result["decision"], "PAUSE")
        self.assertEqual(result["reasons"], ["external-blocker"])
        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut")
        self.restart("001", "--nouvelle")
        self.close("001")
        self.assertEqual(self.audit("second", "GO")["decision"], "RENDRE")

    def test_policy_changes_only_when_opening_a_cycle(self):
        self.cmd("debut")
        plan = self.root / "cycles/001/plan.json"
        data = json.loads(plan.read_bytes())
        self.assertEqual(data.pop("diagnosticsPolicy"), "errors-v1")
        legacy = json.dumps(data).encode()
        plan.write_bytes(legacy)
        self.assertIn("REPRISE", self.cmd("debut"))
        self.assertEqual(self.audit("old", "NO GO")["diagnosticsPolicy"], "strict")
        self.delivered()
        self.restart()
        self.assertEqual(plan.read_bytes(), legacy)
        self.assertEqual(self.audit("new", "NO GO")["diagnosticsPolicy"], "errors-v1")

    def test_unknown_policy_prevents_go_and_resume(self):
        self.cmd("debut")
        self.close("001")
        plan = self.root / "cycles/001/plan.json"
        data = json.loads(plan.read_bytes())
        del data["diagnosticsPolicy"]
        audit = self.root / "validation/new/index.md"
        audit.parent.mkdir(parents=True)
        audit.write_text("# Story 001 - GO", encoding="utf8")

        def snapshot():
            return {p: p.read_bytes() for p in self.workspace.rglob("*") if p.is_file()}

        cases = [(value,) for value in ("future", "regressions-v2", None, [])]
        cases.extend(product(("future", "strict", "regressions-v1"), repeat=2))
        for values in cases:
            fields = ", ".join(f'"diagnosticsPolicy": {json.dumps(value)}' for value in values)
            plan.write_text("{" + fields + ", " + json.dumps(data)[1:], encoding="utf-8-sig")
            error = "Duplicate diagnostics policy" if len(values) > 1 else "Unsupported diagnostics policy"
            for args in (("debut",), ("bilan", "--audit", "new")):
                with self.subTest(values=values, action=args[0]):
                    before = snapshot()
                    with patch("cycle.save") as save, patch("builtins.print") as output:
                        with self.assertRaisesRegex(ValueError, error):
                            self.cmd(*args)
                        output.assert_not_called()
                        save.assert_not_called()
                    self.assertEqual(snapshot(), before)
        data["diagnosticsPolicy"] = "strict"
        plan.write_text(json.dumps(data), encoding="utf-8-sig")
        self.assertIn("REPRISE", self.cmd("debut"))
        self.assertEqual(self.audit("known", "GO")["decision"], "RENDRE")

    def test_next_cycle_then_go(self):
        self.cmd("debut")
        self.close("001")
        self.task("002", "001")
        result = self.audit("first", "NO GO", "| [B01](B01.md) |")
        self.assertEqual((result["decision"], result["nouvelles"]), ("CONTINUER", ["002"]))
        with self.assertRaises(ValueError):
            self.cmd("debut")
        self.delivered()
        self.restart()
        self.close("002")
        with self.assertRaises(ValueError):
            self.cmd("bilan", "--audit", "first")
        self.assertEqual(self.audit("second", "GO")["decision"], "RENDRE")

        self.delivered()
        with self.assertRaises(ValueError):
            self.cmd("debut")

    def test_mandatory_reserve(self):
        self.cmd("debut")
        self.assertEqual(self.audit("a", "GO avec réserves")["decision"], "INCOHERENCE")

    def test_resume_and_changed_target(self):
        self.cmd("debut")
        self.assertIn("REPRISE", self.cmd("debut"))
        self.head = "def"
        with self.assertRaises(ValueError):
            self.cmd("debut")

    def test_no_progress(self):
        for name, decision in [("a","CONTINUER"), ("b","PAUSE")]:
            self.cmd("debut") if name == "a" else self.restart()
            self.assertEqual(self.audit(name, "NO GO", "| [M01](M01.md) |")["decision"], decision)

            self.delivered()

    def test_all_done(self):
        self.close("001")
        self.cmd("debut")
        self.assertEqual(self.audit("a", "GO avec réserves")["decision"], "RENDRE_AVEC_RESERVES")

    def test_unknown_dependency_and_cycle(self):
        self.task("001", "002")
        with self.assertRaises(ValueError):
            self.cmd("plan")
        self.task("002", "001")
        with self.assertRaises(ValueError):
            self.cmd("plan")

    def test_inconsistent_go(self):
        self.cmd("debut")
        self.assertEqual(self.audit("a", "GO")["decision"], "INCOHERENCE")

    def test_no_action(self):
        self.close("001")
        self.cmd("debut")
        self.assertEqual(self.audit("a", "NO GO")["decision"], "PAUSE")

if __name__ == "__main__":
    unittest.main()
