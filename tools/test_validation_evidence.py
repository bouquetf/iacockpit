"""Exercise local evidence integrity and compare incremental checks with a complete run."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import validation_metrics as metrics
from validation_evidence import EvidenceStore, Request


class ValidationEvidenceTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.store = EvidenceStore(self.root, reference="abc123")
        self.fields = dict(
            control="static-analysis", origin="index", reference="abc123",
            inputs={"main.py": b"flag = True"}, dependencies={"lib.py": b"value = 1"},
            command=b"check main.py", tools=b"checker 1", profile=b"default",
            environment=b"linux-x64", scope=b"main.py",
        )
        self.request = Request.snapshot(**self.fields)
        self.report = b'{"findings": []}'
        self.proof = self.request.proof(self.report)

    def test_shared_contract(self):
        document = Path(__file__).resolve().parents[1] / "docs/stories/contrat-preuves.md"
        example = json.loads(document.read_text(encoding="utf-8").split("```json")[1].split("```")[0])
        for name in example:
            if name == "reference" or str(example[name]).endswith("-digest"):
                example[name] = self.proof[name]
        self.store.save(self.request, example, self.report)
        self.assertEqual(self.store.lookup(self.request), self.report)
        self.assertIsNone(self.store.lookup(self.request, for_promotion=True))
        self.assertIsNone(EvidenceStore(self.root, reference="next").lookup(self.request))
        self.assertFalse(self.request.accepts(example, self.report[:-1]))
        self.assertFalse(self.request.accepts(example, self.report.replace(b"[]", b"42")))
        for key, value in (("complete", False), ("complete", 1), ("version", 0), ("version", True),
                           ("status", "fail"), ("status", "pending"), ("origin", "worktree"),
                           ("reference", "previous"), ("unknown", "field")):
            with self.subTest(key=key, value=value):
                self.assertFalse(self.request.accepts(dict(example, **{key: value}), self.report))
        del example["report"]
        with self.assertRaises(ValueError):
            self.store.save(self.request, example, self.report)

    def test_changes_invalidate_only_affected_control(self):
        other = Request.snapshot(**dict(self.fields, control="other", dependencies={}))
        self.store.save(other, other.proof(self.report), self.report)
        self.store.save(self.request, self.proof, self.report)
        changes = dict(
            origin="worktree", control="style", inputs={"main.py": b"flag = None"},
            dependencies={"lib.py": b"value = 2"}, profile=b"strict", command=b"check all",
            tools=b"checker 2", environment=b"arm", scope=b"all",
        )
        for field, value in changes.items():
            with self.subTest(field=field):
                changed = Request.snapshot(**dict(self.fields, **{field: value}))
                self.assertEqual(changed.key["reference"], self.request.key["reference"])
                self.assertIsNone(self.store.lookup(changed))
                self.assertEqual(self.store.lookup(other), self.report)
        index = self.store._index(self.request).read_bytes()
        for private in (b"main.py", b"flag = True", b"lib.py", b"value = 1"):
            self.assertNotIn(private, index)

    def test_unknown_scope_or_dependencies_are_not_snapshots(self):
        for field in ("dependencies", "scope", "profile", "environment", "origin", "inputs"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                Request.snapshot(**dict(self.fields, **{field: None}))

    def test_corruption_after_persistence_causes_a_miss(self):
        self.store.save(self.request, self.proof, self.report)
        store = EvidenceStore(self.root, reference="abc123")
        index, = self.root.glob("*.json")
        report, = self.root.glob("*.report")
        original = index.read_bytes()
        for data in (original[:-1], b"null", b'{"proof":{}}', b'{"proof":{"report":"../invalid"}}',
                     original.replace(b"true", b"false"), original.replace(b"manifest", b"missing")):
            index.write_bytes(data)
            self.assertIsNone(store.lookup(self.request))
        index.write_bytes(original)
        self.assertEqual(store.lookup(self.request), self.report)
        for data in (self.report[:-1], b"", self.report.replace(b"[]", b"42")):
            report.write_bytes(data)
            self.assertIsNone(store.lookup(self.request))
        report.unlink()
        self.assertIsNone(store.lookup(self.request))

    def test_interrupted_publication_preserves_previous_entry(self):
        self.store.save(self.request, self.proof, self.report)
        replacement = b"new report"
        replace = Path.replace

        def interrupt(path, target):
            if target.suffix == ".json":
                raise OSError("Interrupted")
            return replace(path, target)

        with patch.object(Path, "replace", interrupt), self.assertRaises(OSError):
            self.store.save(self.request, self.request.proof(replacement), replacement)
        self.assertEqual(self.store.lookup(self.request), self.report)

    def test_failed_checks_are_retried_and_local_success_cannot_replace_full_validation(self):
        run = Mock(side_effect=[False, True, False])
        self.assertFalse(self.store.check("stable", b"source", run))
        self.assertTrue(self.store.check("stable", b"source", run))
        self.assertTrue(self.store.check("stable", b"source", run))
        self.assertFalse(self.store.check("stable", b"source", run, full=True))
        self.assertEqual(run.call_count, 3)

    def test_unavailable_store_and_uncertain_snapshot_always_run(self):
        blocked = self.root / "file"
        blocked.touch()
        run = Mock(return_value=True)
        for store in (EvidenceStore(blocked, reference="abc123"), EvidenceStore(self.root, reference="")):
            for _ in range(2):
                self.assertTrue(store.check("stable", b"source", run))
        self.assertEqual(run.call_count, 4)

    def test_replay_matches_full_verdict_and_skips_only_proven_checks(self):
        rows = []
        full = []
        metrics.benchmark(full.append)
        metrics.benchmark(rows.append, lambda pair: EvidenceStore(self.root / str(pair), reference="abc123").check)
        self.assertEqual([row["results"] for row in rows], [row["results"] for row in full])
        self.assertEqual([row["calls"] for row in rows], [2, 1, 0] * 3)
        self.assertEqual([row["reused"] for row in rows], [0, 1, 2] * 3)


if __name__ == "__main__":
    unittest.main()
