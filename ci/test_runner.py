"""Regression checks for the trusted, offline runner."""

import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

from ci.runner.prepare import ROOT, source
from ci.runner.probe import NETWORK, RUNNER, STAGES, command


class RunnerTest(unittest.TestCase):
    def test_bootstrap_chain_without_checkout(self):
        with tarfile.open(fileobj=io.BytesIO(source())) as archive:
            self.assertNotIn(".git", archive.getnames())
            for line in (ROOT / "wrapper.sha256").read_text().splitlines():
                expected, path = line.split()
                member = archive.extractfile(path)
                if member is None:
                    self.fail(f"Unreadable wrapper entry: {path}")
                with member:
                    self.assertEqual(expected, hashlib.sha256(member.read()).hexdigest())

    def test_fixed_commands(self):
        snapshot = "b" * 64
        self.assertEqual(("quick", "java", "web", "contract", "build", "package"), STAGES)
        for stage in STAGES:
            self.assertEqual(["sh", "/opt/step.sh", stage] + ([snapshot] if stage == "contract" else []),
                             command(stage, snapshot))
        for stage, digest in [("shell", snapshot), ("contract", "bad"), ("", snapshot)]:
            with self.assertRaises(ValueError):
                command(stage, digest)
        self.assertIn("--internal", NETWORK)
        self.assertIn("--read-only", RUNNER)
        self.assertIn("--cap-drop=ALL", RUNNER)
        self.assertIn("--user=1000:1000", RUNNER)

    def test_served_web_bundle(self):
        page = ('<div id="root"></div><script type="module" src="/assets/app.js"></script>'
                '<link rel="stylesheet" href="/assets/app.css">')
        files = {"/": [page, "text/html"], "/assets/app.js": ["start()", "text/javascript"],
                 "/assets/app.css": ["body {}", "text/css"]}
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "web/dist"
            (bundle / "assets").mkdir(parents=True)
            for path, (content, _) in files.items():
                (bundle / (path[1:] or "index.html")).write_text(content, encoding="utf-8")

            def verify(responses, error=None):
                mock = """
                    const files = JSON.parse(process.argv[3])
                    globalThis.fetch = async url => {
                      const file = files[new URL(url).pathname]
                      return file ? new Response(file[0], { headers: { 'Content-Type': file[1] } })
                                  : new Response(null, { status: 404 })
                    }
                    await import(process.argv[1])
                """
                result = subprocess.run(["node", "--input-type=module", "-e", mock,
                                         (ROOT / "contract.mjs").as_uri(), "ui", json.dumps(responses)],
                                        cwd=temporary, capture_output=True, timeout=10)
                if error:
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(0, result.returncode, result.stderr)

            verify(files)
            verify({}, b"HTTP 404")
            verify({**files, "/assets/app.js": ["old()", "text/javascript"]}, b"Web content mismatch")
            verify({**files, "/assets/app.css": files["/"]}, b"Web content type")
            del files["/assets/app.css"]
            verify(files, b"HTTP 404")

    def test_complete_comparison_without_git(self):
        with tempfile.TemporaryDirectory() as temporary:
            left, right = (Path(temporary) / side for side in ["expected", "actual"])

            def compare(message=None):
                result = subprocess.run(["node", ROOT / "contract.mjs", "compare", left, right],
                                        capture_output=True, timeout=10)
                if message:
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(message, result.stderr)
                else:
                    self.assertEqual(0, result.returncode, result.stderr)

            compare(b"ENOENT")
            for path in (left, right):
                path.mkdir()
            compare(b"Empty client")
            for path in (left, right):
                (path / ".metadata").mkdir()
                (path / ".metadata" / "version").write_bytes(b"v1")
            compare()
            extra = right / "extra.ts"
            extra.write_bytes(b"")
            compare(b"added")
            extra.unlink()
            same_size = right / ".metadata" / "version"
            same_size.write_bytes(b"v2")
            compare(b"modified")
            same_size.unlink()
            compare(b"removed")
            same_size.hardlink_to(left / ".metadata" / "version")
            compare(b"Unsupported client entry")
