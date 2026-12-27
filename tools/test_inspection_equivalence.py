"""Exercise the review boundary with disposable Git histories and synthetic evidence."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
# Isolated discovery puts tools/ alone on the import path.
with patch.object(sys, "path", [str(ROOT), *sys.path]):
    from ci import review
    from tools import diagnostics, inspection_equivalence


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "-c", "core.autocrlf=false", *args], stderr=subprocess.PIPE, text=True
    ).strip()


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def finding(level="weak", rule="Lint", path="test.py"):
    return dict(path=path, rule=rule, symbol="private symbol", context="private context", severity=level)


class EquivalenceTest(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        repo = root / "repo"
        repo.mkdir()
        self.enterContext(contextlib.chdir(repo))
        git("init", "-q")
        profile = Path(review.PROFILE)
        profile.parent.mkdir(parents=True)
        profile.write_bytes((ROOT / profile).read_bytes())
        Path("test.py").write_bytes(b"one\n")
        git("add", "-f", ".")
        self.base = git("commit-tree", git("write-tree"), "-m", "Base")
        Path("test.py").write_bytes(b"two\n")
        git("add", ".")
        git("update-ref", "HEAD", git("commit-tree", git("write-tree"), "-m", "Candidate", "-p", self.base))
        self.directory = root / "evidence"
        self.output = root / "verified"
        self.decision = self.directory / "decision.json"
        self.args = ["--directory", str(self.directory), "--target", self.base, "--combined"]
        self.invoke(0, "prepare")
        self.empty = read(self.decision)
        self.decision.unlink()
        for side in ("reference", "candidate"):
            self.assertTrue((self.directory / side).is_dir())
            self.piece(side, "direct", "test.py", [finding()])
            self.piece(side, "extra-xml", review.PROFILE, [])

    def piece(self, side, name, path, rows, **changes):
        folder = self.directory / side
        proof = folder / (name + ".raw")
        proof.write_bytes(b"private synthetic evidence")
        piece = dict(self.empty["sides"][side]["template"], version="IDE-1", covered=[path],
                     command="private command", durationMs=30, complete=True, findings=rows,
                     proof=proof.name, proofSha256=sha(proof))
        piece.update(changes)
        write(folder / (name + ".json"), piece)

    def invoke(self, expected, action, *options):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            code = inspection_equivalence.main([action, *self.args, *options])
        self.assertEqual(expected, code, stdout.getvalue())
        self.assertNotIn("private", stdout.getvalue())
        if expected == 2:
            self.assertFalse(self.output.exists())
        return json.loads(stdout.getvalue())

    def prepare(self):
        self.invoke(0, "prepare")
        decision = read(self.decision)
        for reasons in decision["reasons"].values():
            for name in reasons:
                reasons[name] = "Synthetic coverage and multiplicities reviewed"
        write(self.decision, decision)
        return decision

    def verify(self, expected, approved=None):
        return self.invoke(expected, "verify", "--output", str(self.output),
                           "--approved", approved or sha(self.decision))

    def test_templates_and_missing_both_sides(self):
        for side, data in self.empty["sides"].items():
            self.assertEqual(data["missing"], [review.PROFILE, "test.py"])
            self.assertIsNone(data["template"]["complete"])
            (self.directory / side / "extra-xml.json").unlink()
            (self.directory / side / "extra-xml.raw").unlink()
        decision = self.prepare()
        for data in decision["sides"].values():
            self.assertEqual(data["missing"], [review.PROFILE])
            data["expected"].remove(review.PROFILE)
            data["missing"] = []
        self.verify(2)
        write(self.decision, decision)
        self.verify(2)

    def test_pair_consumable_by_both_readers(self):
        decision = self.prepare()
        self.assertEqual(decision["sides"]["candidate"]["missingDirect"], [review.PROFILE])
        result = self.verify(0)
        self.assertEqual(result["counts"]["unchanged"], 1)
        self.assertEqual(result, read(self.output / "receipt.json"))
        self.assertEqual(result["decisionSha256"], sha(self.decision))
        snapshot, old, new = diagnostics.snapshot(self.base, True)
        snapshots = dict(reference=(self.base, old), candidate=(snapshot["candidate"]["revision"], new))
        expected = review.requirements(dict(incompleteAxe=0), snapshots)["reports"]
        for side, (_, files) in snapshots.items():
            path = self.output / (side + ".json")
            self.assertEqual(result["reports"][side], sha(path))
            ci_metadata, ci_groups = review.normalized(read(path), expected[side]["jetbrains"], {})
            metadata, groups = diagnostics.report(path, snapshot[side], files, {})
            self.assertEqual(ci_metadata[:-1], metadata)
            self.assertEqual(json.loads(ci_metadata[-1]),
                             {"direct.json": "private command", "extra-xml.json": "private command"})
            self.assertEqual(ci_groups, groups)
            self.assertEqual(groups, {("test.py", "Lint", "private symbol", "private context"): {"weak": 1}})

    def moved_pair(self, edited, retained=True):
        source = b"one = 1\ntwo = 2\nthree = 3\nfour = 4\n"
        Path("test.py").write_bytes(source)
        # Give every tool in the full CI review a nonempty scope.
        others = ["src/java/Example.java", "web/src/example.ts"]
        for name in others:
            path = Path(name)
            path.parent.mkdir(parents=True)
            path.write_bytes(b"\n")
        git("add", ".")
        base = git("commit-tree", git("write-tree"), "-m", "Before move", "-p", "HEAD")
        self.args[self.args.index(self.base)] = base
        git("mv", "test.py", "new.py")
        if edited:
            Path("new.py").write_bytes(source + b"five = 5\n")
            git("add", ".")
        git("update-ref", "HEAD", git("commit-tree", git("write-tree"), "-m", "After move", "-p", base))
        snapshot, old, new = diagnostics.snapshot(base, True)
        self.assertEqual(diagnostics.renames(base, old, new), {"test.py": "new.py"})
        self.assertEqual(review.moves(old, new), {} if edited else {"test.py": "new.py"})
        snapshots = dict(reference=(base, old), candidate=(snapshot["candidate"]["revision"], new))
        context = dict(incompleteAxe=0)
        document = review.requirements(context, snapshots)
        document["manual"] = {key: value or "PASS" for key, value in document["manual"].items()}
        document["measurements"] = dict.fromkeys(document["measurements"], 0)
        document["measurements"].update(maxPerBranch=1, maxTotal=1)
        for side, reports in document["reports"].items():
            path = "test.py" if side == "reference" else "new.py"
            rows = [finding(path=path)] if side == "reference" or retained else []
            template = self.empty["sides"][side]["template"]
            template.update(snapshot[side])
            for report in reports.values():
                report.update(version=report["version"] or "IDE-1", profile=template["profile"],
                              command="synthetic", durationMs=1, complete=True, findings=[])
            reports["jetbrains"]["findings"] = rows
            self.piece(side, "direct", path, rows, covered=[path, *others])
            self.piece(side, "extra-xml", review.PROFILE, [])
        self.prepare()
        return document, context, snapshots

    def test_exact_move_matches_full_ci_review(self):
        document, context, snapshots = self.moved_pair(edited=False)
        result = self.verify(0)
        for side, reports in document["reports"].items():
            reports["jetbrains"] = read(self.output / (side + ".json"))
        status, outcomes = review.compare(document, context, snapshots)
        self.assertEqual(status, "PASS")
        self.assertEqual(outcomes["jetbrains"], result["counts"])
        self.assertEqual(result["counts"]["unchanged"], 1)

    def test_edited_move_rejected_by_ci_stays_pending(self):
        document, context, snapshots = self.moved_pair(edited=True)
        with self.assertRaises(ValueError):
            review.compare(document, context, snapshots)
        self.verify(2)

    def test_edited_move_with_different_resolved_ids_stays_pending(self):
        document, context, snapshots = self.moved_pair(edited=True, retained=False)
        status, outcomes = review.compare(document, context, snapshots)
        self.assertEqual(status, "PASS")
        self.assertEqual(outcomes["jetbrains"]["resolved"], 1)
        self.verify(2)

    def test_new_weak_from_supplement(self):
        self.piece("candidate", "extra-xml", review.PROFILE, [finding(path=review.PROFILE)])
        self.prepare()
        self.assertEqual(self.verify(1)["counts"]["new"], 1)

    def test_worsened(self):
        self.piece("candidate", "direct", "test.py", [finding("warning")])
        self.prepare()
        self.assertEqual(self.verify(1)["counts"]["worsened"], 1)

    def test_occurrences_preserved_and_mapping_reviewed(self):
        row = finding("GRAMMAR_ERROR", "GrazieInspection")
        self.piece("reference", "direct", "test.py", [row])
        self.piece("candidate", "direct", "test.py", [row, row])
        decision = self.prepare()
        self.verify(2)
        mapping = decision["levels"]["GRAMMAR_ERROR"]
        mapping.update(severity="weak", reason=" ")
        write(self.decision, decision)
        self.verify(2)
        mapping["reason"] = "Synthetic correspondence checked for both versions"
        write(self.decision, decision)
        result = self.verify(1)
        self.assertEqual(result["duplicates"]["candidate"], 1)
        self.assertEqual(result["counts"]["new"], 1)
        self.assertEqual(len(read(self.output / "candidate.json")["findings"]), 2)

    def test_invalid_export_rejected(self):
        for changes in (dict(covered=["foreign.py"]), dict(covered=[review.PROFILE]),
                        dict(covered=["test.py"] * 2), dict(findings=[finding("unknown")]),
                        dict(findings=[finding("weak", "GrazieStyle")]), dict(profile="0" * 64),
                        dict(fingerprint="0" * 64), dict(revision=self.base), dict(command=" "),
                        dict(durationMs=True), dict(proof="../other.raw")):
            with self.subTest(changes=changes):
                self.piece("candidate", "direct", "test.py", [], **changes)
                self.invoke(2, "prepare")

    def test_invalid_review_rejected(self):
        decision = self.prepare()
        self.invoke(2, "verify", "--output", str(self.output))
        self.verify(2, "0" * 64)
        decision["reasons"]["candidate"]["extra-xml.json"] = " "
        write(self.decision, decision)
        self.verify(2)

    def test_report_and_raw_evidence_bound_to_review(self):
        self.prepare()
        self.piece("candidate", "direct", "test.py", [finding("error")])
        self.verify(2)
        self.piece("candidate", "direct", "test.py", [finding()])
        (self.directory / "candidate" / "direct.raw").write_bytes(b"substituted")
        self.verify(2)

    def test_draft_distinguishes_incomplete_from_missing(self):
        self.piece("candidate", "direct", "test.py", [finding()], complete=False)
        summary = self.invoke(0, "prepare")
        self.assertEqual(summary["missing"], dict(reference=0, candidate=0))
        self.assertEqual(summary["incomplete"], dict(reference=0, candidate=1))
        self.decision.unlink()
        self.prepare()
        self.verify(2)

    def test_incomparable(self):
        for changes in (dict(version="IDE-2"), dict(command="different")):
            self.piece("candidate", "direct", "test.py", [finding()], **changes)
            self.prepare()
            self.verify(2)
            self.decision.unlink()

    def test_local_changes_invalidate_review(self):
        self.args.remove("--combined")
        self.prepare()
        Path("test.py").write_bytes(b"three\n")
        self.verify(2)

    def test_reject_worktree_destination_and_existing_decision(self):
        self.prepare()
        original = sha(self.decision)
        self.invoke(2, "prepare")
        self.assertEqual(original, sha(self.decision))
        self.output = Path("reports")
        self.verify(2)

    def test_stray_files_and_ambiguous_names_rejected(self):
        for name in ("extra.json", "reference/extras.json", "candidate/unused.raw"):
            stray = self.directory / name
            write(stray, {})
            self.invoke(2, "prepare")
            stray.unlink()
        (self.directory / "candidate" / "unknown").mkdir()
        self.invoke(2, "prepare")

    def test_reference_profile_must_match(self):
        profile = Path(review.PROFILE)
        profile.write_bytes(b"<profile/>")
        git("add", ".")
        other = git("commit-tree", git("write-tree"), "-m", "Other profile")
        git("read-tree", "--reset", "-u", "HEAD")
        git("update-ref", "HEAD", git("commit-tree", git("write-tree"), "-m", "Head", "-p", other))
        self.args[self.args.index(self.base)] = other
        fresh = self.directory.parent / "fresh"
        self.args[self.args.index(str(self.directory))] = str(fresh)
        self.invoke(2, "prepare")
        self.assertFalse(fresh.exists())
