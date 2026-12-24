"""Exercise the actual CLI in disposable stories with simulated Git identity."""
import contextlib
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
        git = [str(self.workspace), "main", self.head]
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
        self.assertEqual(data.pop("diagnosticsPolicy"), "regressions-v1")
        legacy = json.dumps(data).encode()
        plan.write_bytes(legacy)
        self.assertIn("REPRISE", self.cmd("debut"))
        self.assertEqual(self.audit("old", "NO GO")["diagnosticsPolicy"], "strict")
        self.delivered()
        self.restart()
        self.assertEqual(plan.read_bytes(), legacy)
        self.assertEqual(self.audit("new", "NO GO")["diagnosticsPolicy"], "regressions-v1")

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
