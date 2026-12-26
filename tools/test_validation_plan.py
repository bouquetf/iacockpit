"""Exercise the local scheduling contract without any shared infrastructure."""

import json
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import validation_plan as planner
from validation_evidence import encode
from validation_reservations import coordinate, status


def fixture():
    return dict(version=1, risks=["application", "tracking"],
                inputs=dict(application={"app": "content"}, quality={"rules": "v1"},
                            tracking={"summary": "first"}),
                dependencies={"lib": "1"}, reference="base", command="check",
                tools="1", profile="default", environment="local", proofs={}, reviewed=None,
                frozen=False, agreement=True, budget=True, history=[], current={},
                measurements=[], unavailable=[])


def attach(data, risk, control, **changes):
    groups = planner.RISKS if planner.plan(data)["full"] else planner.SCOPES[risk]
    request = planner.snapshot(data, groups, control)
    report = json.dumps(dict(dict(control=control, complete=True, exit=0), **changes))
    data["proofs"][control] = dict(proof=request.proof(report.encode()), report=report)


def candidate(**changes):
    data = fixture()
    data.update(changes)
    for risk in data["risks"]:
        for control in planner.RISKS[risk]:
            attach(data, risk, control)
    data.update(frozen=True, reviewed=planner.plan(data)["candidate"])
    return data


class PlanTest(unittest.TestCase):
    def test_inventory_and_independent_work(self):
        data = fixture()
        data["unavailable"] = ["links", "runtime"]
        result = planner.plan(data)
        self.assertEqual(["unit", "independent-review"], result["parallel"])
        self.assertEqual(["runtime", "publication"], result["missing_external"])
        self.assertCountEqual(["links", "runtime"], result["unavailable"])
        for risks in ([], ["application", "private-unknown"]):
            result = planner.plan(dict(data, risks=risks))
            self.assertTrue(result["full"])
            self.assertEqual(set(planner.RISKS), set(result["inventory"]))
            self.assertNotIn("private-unknown", str(result))
            self.assertFalse(result["final_ready"])

    def test_full_coverage_binds_unknown_risks_to_every_proof(self):
        data = dict(fixture(), risks=["private-A", "application"], frozen=True)
        for risk, controls in planner.RISKS.items():
            for control in controls:
                attach(data, risk, control)
        data["reviewed"] = planner.plan(data)["candidate"]
        data["risks"].reverse()
        self.assertTrue(planner.plan(data)["final_ready"])
        for risks in (["application", "private-B"], []):
            data["risks"] = risks
            data["reviewed"] = planner.plan(data)["candidate"]
            result = planner.plan(data)
            self.assertFalse(result["reused"])
            self.assertFalse(result["final_ready"])
            self.assertNotIn("private", str(result))

    def test_isolated_and_mixed_changes(self):
        for group, reused in (("tracking", {"unit", "integration", "runtime"}),
                              ("application", {"links", "documentation", "publication"}),
                              ("quality", set())):
            data = candidate()
            data["inputs"][group]["new"] = "change"
            result = planner.plan(data)
            self.assertEqual(reused, set(result["reused"]))
            self.assertFalse(result["final_ready"])
            self.assertIn("independent-review", result["parallel"])
            data["inputs"]["application"]["app"] = "mixed"
            data["inputs"]["tracking"]["summary"] = "mixed"
            self.assertFalse(planner.plan(data)["reused"])

    def test_dependency_unknown_and_metadata(self):
        data = candidate()
        for key in (*planner.METADATA, "dependencies"):
            for value in (None, {"lib": "2"} if key == "dependencies" else "new"):
                result = planner.plan(dict(data, **{key: value}))
                self.assertFalse(result["reused"])
                self.assertEqual(value is None, bool(result["unknown"]))
                self.assertFalse(result["final_ready"])
        data["inputs"]["tracking"] = None
        self.assertEqual(["unit", "integration", "runtime"], planner.plan(data)["reused"])

    def test_review_and_freeze_are_bound_to_candidate(self):
        data = fixture()
        data["risks"] = ["application"]
        attach(data, "application", "unit")
        self.assertEqual([], planner.plan(data)["targeted"])
        data["reviewed"] = planner.plan(data)["candidate"]
        self.assertEqual(["integration"], planner.plan(data)["targeted"])
        attach(data, "application", "integration")
        self.assertFalse(planner.plan(dict(data, frozen=True))["final_ready"])
        attach(data, "application", "runtime")
        self.assertFalse(planner.plan(data)["final_ready"])
        data["frozen"] = True
        self.assertTrue(planner.plan(data)["final_ready"])
        data["inputs"]["application"]["app"] = "correction"
        self.assertEqual(["unit", "independent-review"], planner.plan(data)["parallel"])

    def test_no_partial_success(self):
        data = candidate()
        proof = data["proofs"]["unit"]
        for item in (None, {}, dict(proof, report=proof["report"][:-1]),
                     dict(proof, proof=dict(proof["proof"], complete=1)),
                     dict(proof, proof=dict(proof["proof"], status="fail"))):
            data["proofs"]["unit"] = item
            self.assertEqual(["unit"], planner.plan(data)["parallel"])
            self.assertFalse(planner.plan(data)["final_ready"])
        for changes in (dict(complete=False), dict(exit=1), dict(exit=False)):
            attach(data, "application", "unit", **changes)
            self.assertFalse(planner.plan(data)["final_ready"])

    def test_recurrence_across_series_and_single_resume(self):
        data = fixture()
        cause = {"external": dict(evidence=["notice"], actions=["request"])}
        data.update(history=[cause, {}, {"other": dict(evidence=[], actions=[])}], current=cause)
        self.assertEqual(["await-new-evidence-or-action"], planner.plan(data)["pause"])
        self.assertFalse(planner.plan(data)["parallel"])
        for key in ("evidence", "actions"):
            fresh = {"external": dict(cause["external"], **{key: ["new"]})}
            result = planner.plan(dict(data, current=fresh))
            self.assertEqual([key], result["progress"])
            self.assertFalse(result["pause"])
            self.assertTrue(result["parallel"])
            self.assertTrue(planner.plan(dict(data, current=fresh, history=[fresh]))["pause"])
        for key in ("agreement", "budget"):
            paused = planner.plan(dict(candidate(), **{key: False}))
            self.assertIn(key, paused["pause"])
            self.assertFalse(paused["final_ready"])

    def test_overlap_and_unavailable_counts(self):
        row = dict(phase="fast", source="simulated", elapsed=[[5, 10], [0, 7]],
                   waiting=[[1, 4]], calls=2, retries=1, avoided=3, tokens=None)
        review = dict(row, phase="review", elapsed=[[2, 12]], waiting=[[2, 5]], calls=None)
        observed = dict(row, source="observed", elapsed=None, waiting=None)
        result = planner.measures([row, review, observed])
        self.assertEqual(10, result[0]["elapsed_ms"])
        self.assertIsNone(result[-2]["elapsed_ms"])
        self.assertEqual(dict(phase="cycle", source="simulated", elapsed_ms=12,
                              waiting_ms=4, retries=2, avoided=6, calls=None, tokens=None), result[-1])
        for invalid in (dict(row, elapsed=[[3, 2]]), dict(row, calls=True)):
            with self.assertRaises(ValueError):
                planner.measures([invalid])

    def test_waits_must_fit_the_phase_union(self):
        row = dict(phase="fast", source="observed", elapsed=[[8, 10], [4, 6], [1, 4]],
                   waiting=[[2, 5], [8, 10]], calls=None, retries=None, avoided=None, tokens=None)
        self.assertEqual(5, planner.measures([row])[0]["waiting_ms"])
        for wait in ([0, 2], [9, 11], [5, 9], [6, 8], [7, 7]):
            with self.subTest(wait=wait), self.assertRaises(ValueError):
                planner.measures([dict(row, waiting=[wait])])

    def test_schema_refusal_and_redaction(self):
        for invalid in (dict(version=True), dict(version=2), dict(unknown=1),
                        dict(frozen=1), dict(unavailable=["private"]), dict(inputs={})):
            with self.assertRaises(ValueError):
                planner.plan(dict(fixture(), **invalid))
        with self.assertRaises(ValueError):
            planner.parse('{"a":1,"a":2}')
        result = planner.plan(dict(fixture(), command="private command"))
        self.assertNotIn("private", str(result))
        self.assertFalse({"verdict", "promotion", "GO"} & result.keys())

    def test_guide_and_workflow_entry_points(self):
        root = Path(__file__).resolve().parents[1]
        guide = (root / "docs/guides/validation-locale.md").read_text(encoding="utf-8")
        example = planner.parse(guide.split("```json")[1].split("```")[0])
        self.assertEqual(["unit", "links", "independent-review"], planner.plan(example)["parallel"])
        for entry in ("story-quality-fr/SKILL.md", "story-task-fr/SKILL.md",
                      "story-loop-fr/references/reprise.md"):
            instructions = (root / ".agents/skills" / entry).read_text(encoding="utf-8")
            self.assertIn("python -B tools/validation_plan.py demande.json", instructions)
            self.assertIn("validation-locale.md", instructions)
        self.assertIn("Un seul auteur par espace", (
            root / ".agents/skills/story-task-fr/SKILL.md").read_text(encoding="utf-8"))

    def test_three_paired_local_probes(self):
        for pair in range(1, 4):
            data = candidate()
            data["inputs"]["tracking"]["summary"] = "edited"
            samples = []
            for reuse in (False, True):
                start = time.perf_counter_ns()
                result = planner.plan(data if reuse else dict(data, proofs={}))
                elapsed = (time.perf_counter_ns() - start) / 1_000_000
                calls = sum(map(len, result["inventory"].values())) - len(result["reused"])
                samples.append(dict(simulated_checks=calls, observed_plan_ms=elapsed))
            self.assertEqual([6, 3], [sample["simulated_checks"] for sample in samples])
            print(json.dumps(dict(pair=pair, before=samples[0], after=samples[1])))


class ReservationTest(unittest.TestCase):
    path: Path
    data: dict
    plan: dict

    def prepare_reservation(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "state.json"
        self.data = candidate()
        self.plan = planner.plan(self.data)

    def test_concurrent_requests_and_confirmed_interruption(self):
        self.prepare_reservation()
        self.assertEqual(0, status(self.path)["revision"])
        coordinate(self.path, self.plan, "sync", 0)
        barrier = threading.Barrier(2)

        def reserve(_):
            barrier.wait(timeout=10)
            return coordinate(self.path, self.plan, "reserve", 1)["action"]

        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertCountEqual(["start", "join"], workers.map(reserve, range(2)))
        self.assertEqual("join", coordinate(self.path, self.plan, "reserve", 1)["action"])
        self.assertEqual(dict(action="start", revision=2),
                         coordinate(self.path, self.plan, "retry-after-stop", 1))
        with self.assertRaises(ValueError):
            coordinate(self.path, self.plan, "retry-after-stop", 1)

    def test_budget_restoration_requires_confirmed_stop(self):
        self.prepare_reservation()
        coordinate(self.path, self.plan, "sync", 0)
        self.assertEqual("start", coordinate(self.path, self.plan, "reserve", 1)["action"])
        paused = planner.plan(dict(self.data, budget=False))
        coordinate(self.path, paused, "sync", 1)
        coordinate(self.path, self.plan, "sync", 2)
        with self.assertRaises(ValueError):
            coordinate(self.path, self.plan, "reserve", 3)
        self.assertEqual(dict(action="start", revision=4),
                         coordinate(self.path, self.plan, "retry-after-stop", 3))
        self.assertEqual("join", coordinate(self.path, self.plan, "reserve", 4)["action"])

    def assert_return_requires_stop(self, *intermediate):
        coordinate(self.path, self.plan, "sync", 0)
        self.assertEqual(dict(action="start", revision=1),
                         coordinate(self.path, self.plan, "reserve", 1))
        for revision, plan in enumerate((*intermediate, self.plan), 1):
            self.assertEqual(dict(action="synced", revision=revision + 1),
                             coordinate(self.path, plan, "sync", revision))
        current = len(intermediate) + 2
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "Invalid reservation"):
            coordinate(self.path, self.plan, "reserve", current)
        self.assertTrue(status(self.path)["stop_required"])
        for operation in ("sync", "reserve", "retry-after-stop"):
            with self.assertRaisesRegex(ValueError, "Stale revision"):
                coordinate(self.path, self.plan, operation, 1)
        self.assertEqual(before, self.path.read_bytes())

        barrier = threading.Barrier(2)

        def retry(_):
            barrier.wait(timeout=10)
            try:
                return coordinate(self.path, self.plan, "retry-after-stop", current)
            except ValueError as error:
                return str(error)

        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertCountEqual([dict(action="start", revision=current + 1), "Stale revision"],
                                  workers.map(retry, range(2)))
            self.assertEqual(["join", "join"], list(workers.map(
                lambda _: coordinate(self.path, self.plan, "reserve", current + 1)["action"], range(2))))

    def test_return_after_budget_loss_and_application_change(self):
        self.prepare_reservation()
        changed = candidate()
        changed["inputs"]["application"]["app"] = "replacement"
        self.assert_return_requires_stop(planner.plan(dict(self.data, budget=False)), planner.plan(changed))

    def test_return_after_command_change(self):
        self.prepare_reservation()
        self.assert_return_requires_stop(planner.plan(dict(self.data, command="replacement")))

    def test_return_after_multiple_replacements(self):
        self.prepare_reservation()
        self.assert_return_requires_stop(planner.plan(dict(self.data, command="second")),
                                         planner.plan(dict(self.data, command="third")))

    def test_each_replaced_reservation_requires_its_own_stop(self):
        self.prepare_reservation()
        second = planner.plan(candidate(command="second"))
        third = planner.plan(candidate(command="third"))
        for revision, plan in enumerate((self.plan, second, third), 1):
            coordinate(self.path, plan, "sync", revision - 1)
            self.assertEqual("start", coordinate(self.path, plan, "reserve", revision)["action"])
        for revision, plan in zip((4, 6, 8), (self.plan, second, third)):
            coordinate(self.path, plan, "sync", revision - 1)
            with self.assertRaisesRegex(ValueError, "Invalid reservation"):
                coordinate(self.path, plan, "reserve", revision)
            self.assertEqual(dict(action="start", revision=revision + 1),
                             coordinate(self.path, plan, "retry-after-stop", revision))

    def test_replacement_and_late_request(self):
        self.prepare_reservation()
        coordinate(self.path, self.plan, "sync", 0)
        coordinate(self.path, self.plan, "reserve", 1)
        self.data["inputs"]["application"]["app"] = "replacement"
        replacement = planner.plan(self.data)
        coordinate(self.path, replacement, "sync", 1)
        for plan, operation, revision in ((self.plan, "sync", 1), (self.plan, "reserve", 1),
                                          (self.plan, "reserve", 2), (replacement, "reserve", 2)):
            with self.assertRaises(ValueError):
                coordinate(self.path, plan, operation, revision)
        self.assertFalse(status(self.path)["reserved"])
        self.assertEqual(replacement["candidate"], status(self.path)["candidate"])

    def test_legacy_first_sync_upgrades_only_on_write(self):
        self.prepare_reservation()
        legacy = dict(version=1, revision=1, candidate=self.plan["candidate"], ready=True,
                      reserved=False, stop_required=False)
        self.path.write_bytes(encode(legacy))
        self.assertEqual(dict(action="synced", revision=1), coordinate(self.path, self.plan, "sync", 1))
        self.assertEqual(encode(legacy), self.path.read_bytes())
        self.assertEqual("start", coordinate(self.path, self.plan, "reserve", 1)["action"])
        self.assertEqual(2, json.loads(self.path.read_bytes())["version"])
        legacy.update(reserved=True)
        self.path.write_bytes(encode(legacy))
        self.assertEqual("join", coordinate(self.path, self.plan, "reserve", 1)["action"])
        coordinate(self.path, planner.plan(dict(self.data, command="other")), "sync", 1)
        coordinate(self.path, self.plan, "sync", 2)
        with self.assertRaisesRegex(ValueError, "Invalid reservation"):
            coordinate(self.path, self.plan, "reserve", 3)

    def test_uncertain_history_is_rejected_without_writing(self):
        self.prepare_reservation()
        legacy = dict(version=1, revision=3, candidate=self.plan["candidate"], ready=True,
                      reserved=False, stop_required=False)
        for state in (legacy, dict(legacy, version=2, pending_stops=[self.plan["candidate"]]),
                      dict(legacy, version=2, pending_stops=["invalid"])):
            self.path.write_bytes(encode(state))
            with self.assertRaises(ValueError):
                coordinate(self.path, self.plan, "reserve", 3)
            self.assertEqual(encode(state), self.path.read_bytes())

    def test_cli_and_invalid_state(self):
        self.prepare_reservation()
        source = self.path.with_name("input.json")
        source.write_text(json.dumps(self.data), encoding="utf-8")
        for args, code in ((["--status"], 0), ([str(source), "--sync", "0"], 0),
                           ([str(source), "--reserve", "1"], 0), (["--status"], 2)):
            if code:
                self.path.write_text("private", encoding="utf-8")
            output = StringIO()
            with (patch.object(planner, "STATE", self.path), patch("sys.argv", ["plan", *args]),
                  redirect_stdout(output), redirect_stderr(output)):
                self.assertEqual(code, planner.main())
            self.assertNotIn("private", output.getvalue())


if __name__ == "__main__":
    unittest.main()
