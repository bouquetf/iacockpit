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

    def test_batch_scope_and_summary(self):
        self.task("002", "001")
        self.task("003")
        for batch in (["002"], ["001", "001"], ["004"]):
            with self.assertRaises(ValueError):
                self.cmd("debut", "--lot", *batch, "--objectif", "Outcome")
        with self.assertRaises(ValueError):
            self.cmd("debut", "--lot", "001")
        self.cmd("debut", "--lot", "002", "001", "--objectif", "Outcome")
        with self.assertRaises(ValueError):
            self.cmd("debut", "--lot", "003", "--objectif", "Changed")
        summary = self.cmd("synthese")
        self.assertIn("Scope 001, 002", summary)
        self.assertIn("pending", summary)
        self.assertFalse((self.root / "cycles/001/resultat.json").exists())
        self.close("003")
        with self.assertRaisesRegex(ValueError, "outside"):
            self.audit("one", "NO GO")

    def test_summary_reads_existing_receipt_and_final_result(self):
        self.cmd("debut", "--lot", "001", "--objectif", "Outcome")
        self.close("001")
        (self.root / "cycles/001/task-001.md").write_text("Verified")
        self.audit("new", "GO")
        summary = self.cmd("synthese")
        self.assertIn("Recorded verdict GO", summary)
        self.assertIn("001 · closed", summary)
        self.assertIn("[task-001.md](./task-001.md)", summary)
        self.assertNotIn("missing receipt", summary)

    def test_batch_refuses_new_already_closed_task(self):
        self.cmd("debut", "--lot", "001", "--objectif", "Outcome")
        self.close("001")
        self.task("002")
        self.close("002")
        with self.assertRaisesRegex(ValueError, "outside"):
            self.audit("new", "GO")

    def test_preflight_separates_local_closure_from_remote_proof(self):
        story = self.root.with_name("059")
        story.mkdir()
        (story / "story.md").write_text("## Dépendances\n#027", encoding="utf-8")
        with patch("cycle.subprocess.run") as check, patch("cycle.subprocess.check_output") as remote:
            check.return_value.returncode = 1
            check.return_value.stdout = "missing proof"
            with self.assertRaisesRegex(ValueError, "missing proof"):
                cycle.preflight(story)
            self.assertNotIn("docs/stories/029-done/story.md", check.call_args.args[0])
            self.assertIn("docs/stories/027-done/story.md", check.call_args.args[0])
            check.return_value.returncode = 0
            check.return_value.stdout = '{"status":"ready","baseSha":"abc","installed":"0.8.1"}'
            remote.return_value = "def refs/heads/master"
            with self.assertRaisesRegex(ValueError, "Remote master changed"):
                cycle.preflight(story)
            remote.return_value = "abc refs/heads/master"
            self.assertEqual(["027"], cycle.preflight(story)["prerequisites"])
            self.assertEqual(["027", "029"], cycle.preflight(story, "B03")["prerequisites"])
            self.assertIn("docs/stories/029-done/story.md", check.call_args.args[0])
            with self.assertRaisesRegex(ValueError, "Unknown operation"):
                cycle.preflight(story, "unknown")

    def test_preflight_excludes_informational_reference(self):
        story = self.root.with_name("074")
        story.mkdir()
        (story / "story.md").write_text("## Dépendances\n#064 independently of #065", encoding="utf-8")
        with patch("cycle.subprocess.run") as check, patch("cycle.subprocess.check_output") as remote:
            check.return_value.returncode = 0
            check.return_value.stdout = '{"status":"ready","baseSha":"abc","installed":"0.8.1"}'
            remote.return_value = "abc refs/heads/master"
            self.assertEqual(["064"], cycle.preflight(story)["prerequisites"])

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

    def partial_pause(self):
        self.cmd("debut")
        folder = self.root / "cycles/001"
        cycle.save(folder / "resultat.json", dict(decision="PAUSE", validationGlobale=False,
                                                  audit=None, verdict=None, humanDecisionRequired=True))
        (folder / "bilan-partiel.md").write_text("Partial report")
        (folder / "transmis.md").write_text("Sent")
        return folder

    def notes(self):
        self.partial_pause()
        folder = self.root / "cycles/002"
        folder.mkdir()
        for name in ("suivi.md", "transmis.md", "bilan-partiel.md", "guide.md"):
            (folder / name).write_text("Notes")
        cycle.save(folder / "documentation.json", dict(kind="documentation", after="001"))
        return folder

    def test_notes_reserve_number_but_do_not_replace_formal_cycle(self):
        folder = self.notes()
        before = {p: p.read_bytes() for p in folder.iterdir()}
        for number, flags in (("002", ["--nouvelle"]), ("001", [])):
            with self.assertRaises(ValueError):
                self.restart(number, *flags)
        self.restart("001", "--nouvelle")
        plan = json.loads((self.root / "cycles/003/plan.json").read_bytes())
        self.assertEqual((plan["approvedAfter"], plan["documentation"], plan["attempt"]), ("001", ["002"], 1))
        self.assertIn("REPRISE", self.cmd("debut"))
        self.assertEqual(self.audit("new", "NO GO")["decision"], "CONTINUER")
        self.assertEqual(before, {p: p.read_bytes() for p in folder.iterdir()})

    def test_partial_pause_requires_handoff_and_same_checkout(self):
        folder = self.partial_pause()
        (folder / "transmis.md").write_text(" ")
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle")
        (folder / "transmis.md").write_text("Sent")
        self.head = "different"
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle")
        self.head = "abc"
        self.restart("001", "--nouvelle")

    def test_partial_report_cannot_replace_audited_report(self):
        self.cmd("debut")
        self.audit("blocked", "NO GO", "- Blocage externe : oui")
        folder = self.root / "cycles/001"
        (folder / "bilan-partiel.md").write_text("Partial")
        (folder / "transmis.md").write_text("Sent")
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle")

    def test_ambiguous_notes_do_not_hide_interrupted_work(self):
        folder = self.notes()
        for name in ("plan.json", "resultat.json", "bilan.md", "proof.bin"):
            path = folder / name
            path.write_text("{}")
            with self.assertRaises(ValueError):
                self.restart("001", "--nouvelle")
            path.unlink()
        marker = folder / "documentation.json"
        marker.write_text('{"kind":"documentation","after":"009"}')
        with self.assertRaises(ValueError):
            self.restart("001", "--nouvelle")
        marker.unlink()
        with self.assertRaisesRegex(ValueError, "Missing cycle plan"):
            self.cmd("debut")
        self.assertFalse((self.root / "cycles/003").exists())

    def test_resume_rechecks_the_original_operation(self):
        story = self.root.with_name("059")
        self.root.rename(story)
        for options in (["--operation", "B03"], []):
            with contextlib.chdir(self.workspace), patch("cycle.preflight", return_value={}) as check, \
                 patch("sys.argv", ["cycle.py", "debut", "059", *options]), \
                 patch("subprocess.check_output", side_effect=[str(self.workspace), "main", self.head]), \
                 contextlib.redirect_stdout(io.StringIO()):
                cycle.main()
                check.assert_called_once_with(Path("docs/stories/059"), "B03")

    def test_external_blocker(self):
        self.cmd("debut")
        self.assertEqual(self.audit("blocked","NO GO","- Blocage externe : oui")["decision"], "PAUSE")

    def close(self, num):
        (self.tasks / f"task-{num}.md").rename(self.tasks / f"task-{num}-done.md")

    def cmd(self, *args):
        buf = io.StringIO()
        git = [str(self.workspace), "main", self.head]
        with contextlib.chdir(self.workspace), patch("cycle.preflight", return_value={}), \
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
