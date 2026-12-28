import hashlib
import json
import tempfile
import time
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from tracking import blob_id, publish


class TrackingTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.output = self.root / "output"
        self.catalog = self.root / "docs" / "stories"
        self.project = str(uuid.uuid4())
        self.snapshot = self.output / f"{self.project}.json"
        self.reference = self.output / f"{self.project}.baseline.json"
        self.events = self.output / f"{self.project}.events.json"
        self.revision = "a" * 40
        self.add_story("001")
        self.add_story("002", "001")

    def add_story(self, number, dependency=""):
        folder = self.catalog / number
        cycle = folder / "cycles" / "001"
        cycle.mkdir(parents=True)
        (folder / "story.md").write_text(
            "## Critères\n- [ ] secret-marker\n## Dépendances\n" + ("#" + dependency if dependency else ""),
            encoding="utf-8")
        (cycle / "plan.json").write_text(json.dumps({
            "git": {"head": self.revision}, "attempt": 1,
            "taches": {"001": {}}, "terminees": [],
        }), encoding="utf-8")

    def collect(self):
        publish(self.root, self.output, self.project)
        raw = self.snapshot.read_text(encoding="utf-8")
        self.assertNotIn("secret-marker", raw)
        return json.loads(raw)["stories"]

    def test_baseline_changes_and_evidence(self):
        wave = self.catalog / "plan-implementation.md"
        wave.write_text("| 1 | #001 | **V0.1** |", encoding="utf-8")
        current = self.collect()
        original = self.reference.read_bytes()
        self.assertEqual(["001"], current[1]["plan"]["dependencies"])
        self.assertEqual(["Wave 1", "V0.1"], current[0]["plan"]["milestones"])
        cycle = self.catalog / "001" / "cycles" / "001"
        audit = "2026-12-27-1459-aaaaaaa"
        validation = self.catalog / "001" / "validation" / audit
        validation.mkdir(parents=True)
        (validation / "index.md").write_text("secret-marker", encoding="utf-8")
        (cycle / "task-001.md").write_text("Gradle, axe, secret-marker", encoding="utf-8")
        (cycle / "resultat.json").write_text(json.dumps({
            "attempt": 1, "cloturees": ["001"], "audit": audit, "verdict": "GO",
        }), encoding="utf-8")
        wave.write_text("| 2 | #001 | **V0.2** |", encoding="utf-8")
        (self.catalog / "002").rename(self.catalog / "withdrawn")
        self.add_story("003")
        updated = self.collect()
        self.assertEqual(["001", "003"], [story["plan"]["id"] for story in updated])
        self.assertEqual(["Wave 2", "V0.2"], updated[0]["plan"]["milestones"])
        self.assertEqual(["001"], updated[0]["completed"])
        self.assertEqual(["001"], updated[0]["receipts"])
        self.assertEqual("GO", updated[0]["cycleVerdict"])
        self.assertIsNone(updated[0]["verdict"])
        self.assertFalse(updated[0]["integrated"])
        self.assertEqual(["plan", "result", "audit", "task-001"],
                         [proof["name"] for proof in updated[0]["evidence"]])
        self.assertEqual(["Gradle", "axe"], updated[0]["evidence"][-1]["mentions"])
        self.assertEqual(original, self.reference.read_bytes())

    def test_duplicate_late_foreign_and_superseded_events(self):
        self.collect()
        first = {"source": "ci", "id": "1", "projectId": self.project, "story": "001",
                 "cycle": "001", "attempt": 1, "revision": self.revision, "sequence": 1,
                 "checks": "PASSED", "expiresAt": int(time.time() * 1000) + 60000,
                 "preview": f"https://preview.example.org/{self.project}/001/001/1/{self.revision}/"}
        merged = dict(first, source="git", integrated=True)
        self.events.write_text(json.dumps([first, merged, first]), encoding="utf-8")
        story = self.collect()[0]
        self.assertTrue(story["integrated"])
        self.assertEqual(first["preview"], story["preview"])
        second = dict(first, id="2", attempt=2, revision="b" * 40, sequence=2, checks="PENDING")
        foreign = dict(first, projectId=str(uuid.uuid4()), sequence=3, id="3")
        self.events.write_text(json.dumps([second, foreign, merged, first, second]), encoding="utf-8")
        story = self.collect()[0]
        self.assertEqual(2, story["attempt"])
        self.assertFalse(story["integrated"])
        self.assertEqual("PENDING", story["checks"])
        self.assertIsNone(story["preview"])
        self.assertEqual("b" * 40, story["revision"])

    def test_retry_rejects_late_success_receipt_and_merge_even_with_higher_sequence(self):
        cycle = self.catalog / "001" / "cycles" / "001"
        (cycle / "task-001.md").write_text("Gradle", encoding="utf-8")
        (cycle / "resultat.json").write_text(json.dumps({
            "attempt": 1, "revision": self.revision, "verdict": "GO", "cloturees": ["001"],
        }), encoding="utf-8")
        self.collect()
        first = dict(source="ci", id="late", projectId=self.project, story="001", cycle="001",
                     attempt=1, revision=self.revision, sequence=99, checks="PASSED",
                     expiresAt=int(time.time() * 1000) + 60000,
                     preview=f"https://example.org/{self.project}/001/001/1/{self.revision}/")
        second = dict(first, id="retry", attempt=2, revision="b" * 40, sequence=1, checks="PENDING")
        self.events.write_text(json.dumps([first]), encoding="utf-8")
        original = self.collect()[0]
        self.assertEqual("GO", original["verdict"])
        self.assertEqual(["001"], original["receipts"])
        merged = dict(first, source="git", integrated=True)
        for batch in ([second], [second, first, merged], [merged, first, second]):
            self.events.write_text(json.dumps(batch), encoding="utf-8")
            story = self.collect()[0]
            self.assertEqual(2, story["attempt"])
            self.assertEqual("b" * 40, story["revision"])
            self.assertEqual("PENDING", story["checks"])
            for key in ("preview", "verdict", "audit", "integrationRevision"):
                self.assertIsNone(story[key])
            for key in ("receipts", "evidence", "completed"):
                self.assertEqual([], story[key])

    def test_git_failure_keeps_base_separate_and_delivery_unknown(self):
        (self.root / ".git").touch()
        with patch("tracking.subprocess.run", side_effect=OSError):
            story = self.collect()[0]
        self.assertEqual(self.revision, story["baseRevision"])
        self.assertIsNone(story["revision"])
        self.assertIsNone(story["integrationRevision"])
        self.assertIsNone(story["integrated"])

    def closed_story(self, result_revision=None):
        (self.root / ".git").touch()
        folder = (self.catalog / "001").rename(self.catalog / "001-done")
        cycle = folder / "cycles" / "001"
        result = cycle / "resultat.json"
        data = {"attempt": 1, "verdict": "GO"}
        if result_revision:
            data["revision"] = result_revision
        result.write_text(json.dumps(data), encoding="utf-8")
        receipt = cycle / "task-001.md"
        receipt.write_text("Gradle", encoding="utf-8")
        candidate, closure = "b" * 40, "c" * 40

        def added(path, story):
            blob = blob_id(path.read_bytes())
            return f":000000 100644 {'0' * 40} {blob} A\tdocs/stories/{story}/cycles/001/{path.name}"

        log = [f"{closure} 001", added(result, "001-done"), f"{candidate} 001",
               added(result, "001"), added(receipt, "001"), added(cycle / "plan.json", "001")]
        git = self.enterContext(patch("tracking.subprocess.run"))
        git.return_value.stdout = "\n".join(log)
        return candidate, closure, receipt

    def test_closed_story_matches_candidate_and_rejects_an_edited_receipt(self):
        candidate, closure, receipt = self.closed_story()
        story = self.collect()[0]
        self.assertEqual(self.revision, story["baseRevision"])
        self.assertEqual(candidate, story["revision"])
        self.assertEqual(closure, story["integrationRevision"])
        self.assertTrue(story["integrated"])
        self.assertEqual(["001"], story["receipts"])
        receipt.write_text("Gradle and Docker", encoding="utf-8")
        edited = self.collect()[0]
        self.assertEqual([], edited["receipts"])
        self.assertNotIn("task-001", [item["name"] for item in edited["evidence"]])

    def test_grouped_closure_preserves_each_candidate_and_requires_a_complete_move(self):
        (self.root / ".git").touch()
        candidates = {"001": "b" * 40, "025": "c" * 40, "030": "d" * 40, "056": "e" * 40}
        closure = "f" * 40
        moves, implementations = [], []
        zero = "0" * 40
        for number, candidate in candidates.items():
            if number != "001":
                self.add_story(number)
            folder = (self.catalog / number).rename(self.catalog / f"{number}-done")
            cycle = folder / "cycles" / "001"
            result = cycle / "resultat.json"
            result.write_text(json.dumps({"attempt": 1, "verdict": "GO", "story": number}), encoding="utf-8")
            implementations.append(f"{candidate} {number}")
            for path in (result, cycle / "plan.json"):
                blob = blob_id(path.read_bytes())
                source = f"docs/stories/{number}/cycles/001/{path.name}"
                implementations.append(f":000000 100644 {zero} {blob} A\t{source}")
            blob = blob_id(result.read_bytes())
            source = f"docs/stories/{number}/cycles/001/resultat.json"
            target = f"docs/stories/{number}-done/cycles/001/resultat.json"
            moves.extend([f":000000 100644 {zero} {blob} A\t{target}",
                          f":100644 000000 {blob} {zero} D\t{source}"])

        git = self.enterContext(patch("tracking.subprocess.run"))

        def snapshot(changes):
            git.return_value.stdout = "\n".join([f"{closure} 056", *changes, *implementations])
            return {story["plan"]["id"]: story for story in self.collect()}

        stories = snapshot(moves)
        self.assertEqual(5, len(stories))
        integrated = {key for key, story in stories.items() if story["integrated"]}
        self.assertEqual(set(candidates), integrated)
        self.assertFalse(set(stories["002"]["plan"]["dependencies"]) - integrated)
        for number, revision in candidates.items():
            story = stories[number]
            self.assertEqual(revision, story["revision"])
            self.assertEqual(closure, story["integrationRevision"])
            self.assertEqual(["plan", "result"], [item["name"] for item in story["evidence"]])

        # An archive copy without the matching deletion cannot establish a grouped move.
        incomplete = snapshot([moves[0], *moves[2:]])
        self.assertFalse(incomplete["001"]["integrated"])
        self.assertTrue(incomplete["025"]["integrated"])
        self.assertFalse(snapshot(moves[:-2])["030"]["integrated"])
        result = self.catalog / "030-done" / "cycles" / "001" / "resultat.json"
        result.write_text('{"attempt": 1}', encoding="utf-8")
        self.assertFalse(snapshot(moves)["030"]["integrated"])

    def success(self, revision, sequence, attempt=1):
        return dict(source="ci", id=f"{attempt}-{sequence}", projectId=self.project, story="001",
                    cycle="001", attempt=attempt, revision=revision, sequence=sequence, checks="PASSED",
                    expiresAt=int(time.time() * 1000) + 60000,
                    preview=f"https://preview.example.org/{self.project}/001/001/{attempt}/{revision}/")

    def replay(self, *batch):
        self.events.write_text(json.dumps(batch), encoding="utf-8")
        return self.collect()[0]

    def test_unbound_cycle_verdict_survives_ci_only_for_the_same_attempt(self):
        folder = self.catalog / "001"
        cycle = folder / "cycles" / "001"
        audit = "2026-12-27-1459-aaaaaaa"
        validation = folder / "validation" / audit
        validation.mkdir(parents=True)
        (validation / "index.md").write_text("Audit", encoding="utf-8")
        (cycle / "task-001.md").write_text("Gradle", encoding="utf-8")
        data = {"attempt": 1, "verdict": "GO avec réserves", "audit": audit, "cloturees": ["001"]}
        (cycle / "resultat.json").write_text(json.dumps(data), encoding="utf-8")
        initial = self.collect()[0]
        self.assertIsNone(initial["revision"])
        self.assertEqual(audit, initial["audit"])
        self.assertEqual(4, len(initial["evidence"]))
        self.assertEqual(["001"], initial["receipts"])

        # Even a CI revision identical to the plan base cannot bind the cycle verdict.
        first = self.success(self.revision, 1)
        current = self.replay(first)
        self.assertEqual(current, self.replay(first, first))
        self.assertEqual(self.revision, current["revision"])
        self.assertEqual("PASSED", current["checks"])
        self.assertEqual(first["preview"], current["preview"])
        other = self.success("b" * 40, 2)
        conflict = self.replay(other, first)
        for key in ("revision", "checks", "preview", "expiresAt", "integrated"):
            self.assertIsNone(conflict[key], key)
        retry = dict(self.success("c" * 40, 1, attempt=2), checks="PENDING")
        latest = self.replay(retry, first, other, first)
        self.assertEqual(2, latest["attempt"])
        self.assertIsNone(latest["preview"])
        for story in (initial, current, conflict):
            self.assertEqual("GO_WITH_RESERVATIONS", story["cycleVerdict"])
            self.assertIsNone(story["verdict"])
        self.assertIsNone(latest["cycleVerdict"])
        self.assertIsNone(latest["verdict"])
        for story in (current, conflict, latest):
            self.assertIsNone(story["audit"])
            self.assertIsNone(story["integrationRevision"])
            self.assertFalse(story["integrated"])
            for key in ("receipts", "evidence", "completed"):
                self.assertEqual([], story[key], key)

    def test_invalid_result_attempt_cannot_match_the_plan(self):
        result = self.catalog / "001" / "cycles" / "001" / "resultat.json"
        for attempt in (True, 1.0, None):
            with self.subTest(attempt=attempt):
                result.write_text(json.dumps({"attempt": attempt, "verdict": "GO"}), encoding="utf-8")
                story = self.collect()[0]
                self.assertIsNone(story["cycleVerdict"])
                self.assertIsNone(story["verdict"])
                self.assertEqual([], story["evidence"])

    def test_explicit_revision_binds_only_the_matching_candidate(self):
        result = self.catalog / "001" / "cycles" / "001" / "resultat.json"
        result.write_text(json.dumps({"attempt": 1, "verdict": "GO"}), encoding="utf-8")
        self.collect()
        first = self.success("b" * 40, 1)
        self.assertEqual("GO", self.replay(first)["cycleVerdict"])
        result.write_text(json.dumps({"attempt": 1, "verdict": "GO", "revision": first["revision"]}),
                          encoding="utf-8")
        confirmed = self.replay(first, self.success(self.revision, 99))
        self.assertEqual(first["revision"], confirmed["revision"])
        self.assertEqual(first["preview"], confirmed["preview"])
        self.assertEqual("GO", confirmed["verdict"])
        self.assertIsNone(confirmed["cycleVerdict"])

    def test_conflicting_ci_cannot_replace_a_closed_candidate(self):
        candidate, closure, _ = self.closed_story()
        original = self.collect()[0]
        self.assertEqual("GO", original["verdict"])
        self.assertEqual(closure, original["integrationRevision"])
        wrong = self.success(self.revision, 99)
        self.assertEqual(original, self.replay(wrong, wrong))
        matching = self.success(candidate, 1)
        expected = self.replay(matching)
        self.assertEqual(matching["preview"], expected["preview"])
        self.assertEqual("PASSED", expected["checks"])
        self.assertEqual(expected, self.replay(matching, wrong, wrong))
        self.assertEqual(expected, self.replay(wrong, matching, wrong))
        merged = dict(matching, source="git", integrated=True)
        self.assertEqual(original, self.replay(merged, wrong))
        # The gateway needs the matching expiry to distinguish expired and missing previews.
        expired = dict(matching, id="expired", sequence=2, expiresAt=1)
        self.assertEqual(1, self.replay(expired, wrong, matching)["expiresAt"])
        retry = self.success("d" * 40, 1, attempt=2)
        current = self.replay(retry, wrong, matching)
        self.assertEqual(2, current["attempt"])
        self.assertEqual(retry["revision"], current["revision"])
        self.assertEqual(retry["preview"], current["preview"])
        self.assertIsNone(current["integrationRevision"])
        self.assertIsNone(current["verdict"])

    def test_conflicting_result_and_closure_do_not_authorize_a_preview(self):
        candidate, _, _ = self.closed_story(result_revision=self.revision)
        self.collect()
        for revision in (self.revision, candidate):
            story = self.replay(self.success(revision, 1))
            self.assertIsNone(story["cycleVerdict"])
            self.assertIsNone(story["verdict"])
            for key in ("revision", "checks", "preview", "expiresAt", "integrated"):
                self.assertIsNone(story[key], key)

    def test_conflicting_ci_without_an_established_candidate_is_unavailable(self):
        self.collect()
        first = self.success("b" * 40, 1)
        second = self.success(self.revision, 99)
        for batch in ((first, second), (second, first, second)):
            story = self.replay(*batch)
            for key in ("revision", "checks", "preview", "expiresAt", "integrated"):
                self.assertIsNone(story[key], key)
            self.assertEqual([], story["evidence"])
        merged = dict(first, source="git", integrated=True)
        story = self.replay(merged, second)
        self.assertEqual(first["revision"], story["integrationRevision"])
        self.assertIsNone(story["checks"])
        self.assertIsNone(story["preview"])

    def test_conflicting_sequence_cannot_hide_behind_a_higher_sequence(self):
        self.collect()
        original = self.snapshot.read_bytes()
        first = self.success("b" * 40, 1)
        duplicate_order = dict(first, id="other", checks="FAILED")
        wrong = self.success(self.revision, 99)
        for batch in ((first, duplicate_order, wrong), (wrong, first, duplicate_order)):
            with self.assertRaisesRegex(ValueError, "Ambiguous event order"):
                self.replay(*batch)
            self.assertEqual(original, self.snapshot.read_bytes())

    def test_replanned_attempt_without_new_result_has_no_previous_receipt(self):
        cycle = self.catalog / "001" / "cycles" / "001"
        (cycle / "task-001.md").write_text("Gradle", encoding="utf-8")
        (cycle / "resultat.json").write_text(json.dumps({"attempt": 1, "verdict": "GO"}), encoding="utf-8")
        plan = cycle / "plan.json"
        plan.write_text(json.dumps({**json.loads(plan.read_text()), "attempt": 2}), encoding="utf-8")
        story = self.collect()[0]
        self.assertIsNone(story["verdict"])
        self.assertIsNone(story["cycleVerdict"])
        self.assertEqual([], story["receipts"])
        self.assertEqual([], story["evidence"])
        (cycle / "resultat.json").write_text(json.dumps({
            "attempt": 2, "revision": "b" * 40, "verdict": "GO",
        }), encoding="utf-8")
        updated = self.collect()[0]
        self.assertEqual("GO", updated["verdict"])
        self.assertEqual("b" * 40, updated["revision"])
        self.assertEqual([], updated["receipts"])

    def test_replaced_cycle_files_cannot_change_the_proofs_or_bind_a_different_candidate(self):
        for closed in (False, True):
            with self.subTest(closed=closed):
                if closed:
                    self.closed_story()
                cycle = self.catalog / ("001-done" if closed else "001") / "cycles" / "001"
                plan = cycle / "plan.json"
                result = cycle / "resultat.json"
                plan.write_bytes(b'\xef\xbb\xbf{\r\n"attempt":1}')
                result.write_bytes(b'\xef\xbb\xbf{\r\n"attempt":1,"verdict":"GO"}')
                original = {"plan": plan.read_bytes(), "result": result.read_bytes()}
                next_plan = b'{"attempt":2}'
                next_result = b'{"attempt":2,"verdict":"NO GO"}'
                candidate = "b" * 40
                history = {
                    ("001", "cycles/001/plan.json", False): (blob_id(next_plan), candidate),
                    ("001", "cycles/001/resultat.json", False): (blob_id(next_result), candidate),
                    ("001", "cycles/001/resultat.json", True): (blob_id(next_result), "c" * 40),
                }
                loads = json.loads

                def replace_after_parsing(data):
                    parsed = loads(data)
                    if isinstance(parsed, dict) and parsed.get("verdict") == "GO":
                        plan.write_bytes(next_plan)
                        result.write_bytes(next_result)
                    return parsed

                with patch("tracking.integration_history", return_value=history):
                    with patch("tracking.json.loads", side_effect=replace_after_parsing):
                        story = self.collect()[0]
                    self.assertEqual(1, story["attempt"])
                    self.assertIsNone(story["revision"])
                    self.assertIsNone(story["integrationRevision"])
                    self.assertIsNone(story["verdict"])
                    self.assertEqual("GO", story["cycleVerdict"])
                    proofs = {item["name"]: item["digest"] for item in story["evidence"]}
                    for name, data in original.items():
                        self.assertEqual(hashlib.sha256(data).hexdigest(), proofs[name])
                    retry = self.collect()[0]
                    self.assertEqual(2, retry["attempt"])
                    self.assertEqual(candidate if closed else None, retry["revision"])
                    self.assertEqual("NO_GO", retry["verdict" if closed else "cycleVerdict"])
                    retry_proofs = {item["name"]: item["digest"] for item in retry["evidence"]}
                    self.assertEqual(hashlib.sha256(next_result).hexdigest(), retry_proofs["result"])

    def test_closed_result_keeps_bom_for_git_and_raw_line_endings_for_digest(self):
        candidate, _, receipt = self.closed_story()
        data = b'\xef\xbb\xbf{\r\n"attempt":1,"verdict":"GO"}'
        (receipt.parent / "resultat.json").write_bytes(data)
        blob = blob_id(data.replace(b"\r\n", b"\n"))
        history = {
            ("001", "cycles/001/resultat.json", False): (blob, candidate),
            ("001", "cycles/001/resultat.json", True): (blob, "c" * 40),
        }
        with patch("tracking.integration_history", return_value=history):
            story = self.collect()[0]
        self.assertEqual(candidate, story["revision"])
        self.assertEqual("GO", story["verdict"])
        self.assertEqual(hashlib.sha256(data).hexdigest(), story["evidence"][0]["digest"])

    def test_failed_snapshot_replacement_keeps_previous_snapshot_and_removes_temporary_file(self):
        self.collect()
        original = self.snapshot.read_bytes()
        self.add_story("003")
        with patch.object(Path, "replace", side_effect=PermissionError), self.assertRaises(PermissionError):
            self.collect()
        self.assertEqual(original, self.snapshot.read_bytes())
        self.assertCountEqual([self.snapshot, self.reference], self.output.iterdir())
        self.assertEqual(3, len(self.collect()))

    def test_interrupted_baseline_can_be_retried_and_stays_pinned(self):
        def interrupt(data, stream):
            stream.write('{"project')
            stream.flush()
            raise InterruptedError()

        with patch("tracking.json.dump", side_effect=interrupt), self.assertRaises(InterruptedError):
            self.collect()
        self.assertEqual([], list(self.output.iterdir()))
        initial = self.collect()
        original = self.reference.read_bytes()
        baseline = json.loads(original)
        self.assertEqual(self.project, baseline["projectId"])
        self.assertEqual([story["plan"] for story in initial], baseline["baseline"])
        self.add_story("003")
        for _ in range(2):
            self.assertEqual(["001", "002", "003"], [story["plan"]["id"] for story in self.collect()])
            self.assertEqual(original, self.reference.read_bytes())
            snapshot = json.loads(self.snapshot.read_bytes())
            self.assertEqual(baseline["baselineAt"], snapshot["baselineAt"])
            self.assertEqual(baseline["baseline"], snapshot["baseline"])

    def test_baseline_created_during_serialization_is_not_overwritten(self):
        winner = json.dumps({"projectId": self.project, "baselineAt": 1, "baseline": []}).encode()
        dump = json.dump

        def finish_second(data, stream):
            dump(data, stream)
            self.reference.write_bytes(winner)

        with patch("tracking.json.dump", side_effect=finish_second), self.assertRaises(FileExistsError):
            self.collect()
        self.assertEqual([self.reference], list(self.output.iterdir()))
        self.assertEqual(winner, self.reference.read_bytes())
        self.collect()
        self.assertEqual([], json.loads(self.snapshot.read_bytes())["baseline"])
        self.assertEqual(winner, self.reference.read_bytes())

    def test_missing_or_truncated_baseline_never_resets_a_published_plan(self):
        self.collect()
        original = self.snapshot.read_bytes()
        self.add_story("003")
        self.reference.unlink()
        with self.assertRaisesRegex(ValueError, "Missing baseline"):
            self.collect()
        self.assertFalse(self.reference.exists())
        self.assertEqual(original, self.snapshot.read_bytes())
        self.reference.write_bytes(b'{"project')
        with self.assertRaises(json.JSONDecodeError):
            self.collect()
        self.assertEqual(b'{"project', self.reference.read_bytes())
        self.assertEqual(original, self.snapshot.read_bytes())

    def test_corruption_never_replaces_the_last_snapshot(self):
        self.collect()
        original = self.snapshot.read_bytes()
        self.events.write_text("{", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.collect()
        self.assertEqual(original, self.snapshot.read_bytes())


if __name__ == "__main__":
    unittest.main()
