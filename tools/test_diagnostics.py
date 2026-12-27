"""Exercise comparison with disposable local Git histories and reports."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import diagnostics


class DiagnosticTest(unittest.TestCase):
    @staticmethod
    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "core.autocrlf=false", *args], stderr=subprocess.PIPE, text=True
        ).strip()

    def revision(self, *parents):
        self.git("add", ".")
        return self.git("commit-tree", self.git("write-tree"), "-m", "Fixture",
                        *(arg for parent in parents for arg in ("-p", parent)))

    def prepare_repository(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        repo = folder / "repo"
        repo.mkdir()
        self.enterContext(contextlib.chdir(repo))
        self.git("init", "-q")
        self.source = Path("original.py")
        self.source.write_bytes(b"first\nsecond\nthird\nfourth\n")
        self.base = self.revision()
        self.target = self.revision(self.base)
        self.destination = Path("moved file.py")
        self.source.rename(self.destination)
        self.destination.write_bytes(b"\n" + self.destination.read_bytes())
        self.head = self.revision(self.base)
        self.git("update-ref", "HEAD", self.head)
        self.paths = [str(folder / name) for name in ("before.json", "after.json")]

    setUp = prepare_repository

    def invoke(self, expected, *args):
        output = io.StringIO()
        with patch("sys.argv", ["diagnostics", "--target", self.target, *args]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(diagnostics.main(), expected)
        self.assertNotIn("private", output.getvalue())
        return json.loads(output.getvalue())

    @staticmethod
    def finding(path, severity, context="private"):
        return dict(path=path.name, severity=severity, rule="lint", symbol="function",
                    context=context, message="private details", line=3 if path.name == "original.py" else 4)

    def reports(self, *flags):
        snapshot = self.invoke(0, "--snapshot", *flags)
        return [dict(snapshot[side], tool="private", version="1", scope="all", profile="standard",
                     complete=True, findings=[]) for side in ("reference", "candidate")]

    def compare(self, reports, expected, *flags):
        for path, data in zip(self.paths, reports, strict=True):
            Path(path).write_text(json.dumps(data), encoding="utf8")
        return self.invoke(expected, *flags, *self.paths)

    def test_verified_scope_excludes_only_unrelated_duplicates(self):
        for name in ("one", "two"):
            Path(name + ".md").write_text("same")
        self.base = self.revision(self.head)
        self.target = self.base
        for name in ("one", "two"):
            Path(name + ".md").rename("archive-" + name + ".md")
        self.git("update-ref", "HEAD", self.revision(self.base))
        reports = self.reports("--combined")
        self.compare(reports, 2, "--combined")
        for data in reports:
            data.update(tool="jetbrains", covered=[self.destination.name])
        self.compare(reports, 0, "--combined")
        reports[1]["findings"] = [self.finding(self.destination, "error")]
        self.compare(reports, 1, "--combined")
        reports[1]["findings"] = [self.finding(Path("archive-one.md"), "error")]
        self.compare(reports, 2, "--combined")
        reports[1].update(findings=[], covered=[])
        self.compare(reports, 2, "--combined")
        for data in reports:
            data["fingerprint"] = reports[0]["fingerprint"]
            data["covered"] = [self.destination.name]
        self.compare(reports, 2, "--combined")

    def test_local_rename_duplicates_and_severity(self):
        old, new = self.reports()
        self.assertEqual(old["revision"], self.base)
        self.assertEqual(new["revision"], self.head)
        self.assertNotEqual(old["fingerprint"], new["fingerprint"])
        old["findings"] = [self.finding(self.source, s) for s in ("weak", "warning")]
        new["findings"] = [self.finding(self.destination, s) for s in ("weak", "error", "weak")]
        result = self.compare([old, new], 1)
        self.assertEqual(result["status"], "regression")
        self.assertEqual(set(result["metadata"]), {"tool", "profile", "scope", "version"})
        self.assertEqual([len(result[k]) for k in ("unchanged", "new", "worsened")], [1, 1, 1])
        self.assertEqual(result["new"][0]["severity"], "weak")
        self.assertEqual(result["worsened"][0]["previous"], "warning")
        new["findings"].reverse()
        self.assertEqual(self.compare([old, new], 1), result)

    def test_edited_guide_requires_a_unique_deleted_origin(self):
        alpha, beta, gamma = (Path(folder, "guide.md") for folder in ("alpha", "beta", "gamma"))
        for guide_path in (alpha, beta, gamma):
            guide_path.parent.mkdir()
        content = b"# Module\n" + b"Shared spelling issue.\n" * 20
        alpha.write_bytes(content)
        beta.write_bytes(content)
        self.target = self.revision(self.head)
        alpha.unlink()
        beta.unlink()
        gamma.write_bytes(content + b"Additional note.\n")
        self.git("update-ref", "HEAD", self.revision(self.target))

        def finding(guide, level):
            return dict(self.finding(guide, level), path=guide.as_posix(), symbol="Module")

        old, new = self.reports()
        old["findings"] = [finding(alpha, "warning"), finding(beta, "weak")]
        new["findings"] = [finding(gamma, "warning")]
        self.assertIn("R", self.git("diff", "-M", "--name-status", self.target))
        git = diagnostics.git
        for source in (alpha, beta):
            def choose_origin(*args):
                if args[0] == "diff":
                    return f"R096\0{source.as_posix()}\0{gamma.as_posix()}\0"
                return git(*args)

            for order in range(2):
                old["findings"].reverse()
                with self.subTest(source=source, order=order), patch.object(diagnostics, "git", choose_origin):
                    result = self.compare([old, new], 2)
                    self.assertEqual(result["status"], "pending")
                    self.assertEqual(result["action"], "recollect-or-review")
                    self.assertEqual(set(result), {"target", "mode", "reference", "candidate", "status", "action"})
                    self.assertNotIn("guide.md", json.dumps(result))

        # Restoring one guide leaves a single deleted origin for Git to match.
        beta.write_bytes(content)
        self.git("add", "-A")
        old, new = self.reports()
        old["findings"] = [finding(alpha, "warning"), finding(beta, "weak")]
        new["findings"] = [finding(gamma, "warning"), finding(beta, "weak")]
        self.assertEqual(len(self.compare([old, new], 0)["unchanged"]), 2)
        gamma.write_bytes(content)
        old, new = self.reports()
        old["findings"] = [finding(alpha, "warning"), finding(beta, "weak")]
        new["findings"] = [finding(gamma, "warning"), finding(beta, "weak")]
        self.assertEqual(len(self.compare([old, new], 0)["unchanged"]), 2)
        new["findings"].append(finding(gamma, "weak"))
        self.assertEqual(self.compare([old, new], 1)["new"][0]["severity"], "weak")

        beta.unlink()
        alpha.write_bytes(content)
        gamma.write_bytes(content + b"Additional note.\n")
        self.git("add", "-A")
        old, new = self.reports()
        old["findings"] = [finding(alpha, "warning"), finding(beta, "weak")]
        new["findings"] = [finding(gamma, "warning"), finding(alpha, "warning")]
        self.assertEqual(self.compare([old, new], 1)["worsened"][0]["previous"], "weak")

    def test_changed_context_never_offsets_new_warning(self):
        old, new = self.reports()
        old["findings"] = [self.finding(self.source, "error")]
        new["findings"] = [self.finding(self.destination, "weak", "different")]
        result = self.compare([old, new], 1)
        self.assertEqual(len(result["resolved"]), 1)
        self.assertEqual(len(result["new"]), 1)
        new["findings"][0]["context"] = "private"
        self.assertEqual(len(self.compare([old, new], 0)["improved"]), 1)

    def test_combined_requires_clean_linear_descendant(self):
        self.invoke(2, "--snapshot", "--combined")
        merge = self.revision(self.target, self.head)
        self.git("update-ref", "HEAD", merge)
        self.invoke(2, "--snapshot", "--combined")
        self.git("update-ref", "HEAD", self.revision(merge))
        self.invoke(2, "--snapshot", "--combined")
        linear = self.revision(self.target)
        self.git("update-ref", "HEAD", linear)
        self.invoke(0, "--snapshot", "--combined")
        self.git("update-ref", "HEAD", self.revision(linear))
        reports = self.reports("--combined")
        self.assertEqual(reports[0]["revision"], self.target)
        self.assertEqual(self.compare(reports, 0, "--combined")["status"], "pass")
        target = self.target
        self.target = self.head
        self.invoke(2, "--snapshot", "--combined")
        self.target = target
        self.destination.write_bytes(b"dirty")
        self.invoke(2, "--snapshot", "--combined")

    def test_recollect_after_incompatible_missing_or_stale_evidence(self):
        old, new = self.reports()
        for key in ("profile", "scope", "version", "tool", "revision", "fingerprint", "complete"):
            with self.subTest(key=key):
                self.compare([old, dict(new, **{key: "different"})], 2)
        Path(self.paths[0]).unlink()
        self.assertEqual(self.invoke(2, *self.paths)["status"], "pending")
        self.compare([old, dict(new, findings=[self.finding(self.destination, "unknown")])], 2)
        self.destination.write_bytes(b"changed")
        self.compare([old, new], 2)
        self.assertEqual(self.compare(self.reports(), 0)["status"], "pass")

    def test_rejects_duplicate_fields_invalid_paths_and_unavailable_target(self):
        old, new = self.reports()
        self.compare([old, dict(new, findings=[self.finding(Path("missing"), "weak")])], 2)
        duplicate = '{"complete": true, ' + json.dumps(new)[1:]
        Path(self.paths[1]).write_text(duplicate, encoding="utf8")
        self.invoke(2, *self.paths)
        self.target = "missing-target"
        self.assertEqual(self.invoke(2, "--snapshot")["status"], "pending")

    def test_modified_untracked_move_waits_for_git_confirmation(self):
        moved = self.destination.rename("untracked.py")
        old, new = self.reports()
        old["findings"] = [self.finding(self.source, "weak")]
        new["findings"] = [self.finding(moved, "warning", "unrelated")]
        result = self.compare([old, new], 1)
        self.assertEqual([len(result[k]) for k in ("resolved", "new")], [1, 1])
        for level in ("weak", "warning"):
            new["findings"] = [self.finding(moved, level)]
            result = self.compare([old, new], 2)
            self.assertEqual(result["status"], "pending")
            self.assertNotIn("new", result)
        self.git("add", "-A")
        result = self.compare([old, new], 1)
        self.assertEqual([len(result[k]) for k in ("resolved", "new", "worsened")], [0, 0, 1])
        new["findings"] = [self.finding(moved, "weak")]
        self.assertEqual(len(self.compare([old, new], 0)["unchanged"]), 1)

    def test_untracked_unique_exact_move_and_ambiguous_copy(self):
        self.destination.write_bytes(b"first\r\nsecond\r\nthird\r\nfourth\r\n")
        self.destination.rename(Path("untracked.py"))
        old, new = self.reports()
        old["findings"] = [self.finding(self.source, "weak")]
        new["findings"] = [self.finding(Path("untracked.py"), "weak")]
        self.assertEqual(len(self.compare([old, new], 0)["unchanged"]), 1)
        self.destination.write_bytes(Path("untracked.py").read_bytes())
        self.compare(self.reports(), 2)
