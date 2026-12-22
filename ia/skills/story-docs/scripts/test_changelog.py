import subprocess
import sys
import tempfile
import unittest
from functools import cached_property
from pathlib import Path


class ChangelogTests(unittest.TestCase):
    @cached_property
    def root(self) -> Path:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        guides = root / "docs/functional"
        guides.mkdir(parents=True)
        for story in ("001", "002"):
            (guides / f"{story}.md").write_text("[Changelog](../../CHANGELOG.md)", encoding="utf-8")
        return root

    @property
    def log(self) -> Path:
        return self.root / "CHANGELOG.md"

    def invoke(self, *args, success=True):
        script = Path(__file__).resolve().with_name("changelog.py")
        result = subprocess.run([sys.executable, script, *args], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_check_is_read_only_and_generation_is_idempotent(self):
        self.invoke("001", "One", "--check", success=False)
        self.assertFalse(self.log.exists())
        self.invoke("001", "One")
        saved = self.log.read_bytes()
        self.invoke("001", "One")
        self.invoke("001", "One", "--check")
        self.invoke("001", "Stale", "--check", success=False)
        self.assertEqual(saved, self.log.read_bytes())

    def test_update_preserves_other_stories_and_released_content(self):
        history = b"\r\n## 1.0\r\n\r\n- Released\r\n"
        self.invoke("001", "One")
        self.log.write_bytes(self.log.read_bytes().replace(b"\n", b"\r\n") + history)
        self.invoke("002", "Two")
        self.invoke("001", "Updated")
        result = self.log.read_bytes()
        self.assertTrue(result.endswith(history))
        self.assertEqual(result.count(b"Story 001"), 1)
        self.assertIn(b"Two", result)
        self.assertIn(b"Updated", result)
        self.assertNotIn(b"One", result)

    def test_refuse_duplicate_or_released_entries(self):
        self.invoke("001", "One")
        header, entry = self.log.read_bytes().split(b"- [", 1)
        for separator in (b"- [" + entry, b"## 1.0\n"):
            original = header + separator + b"- [" + entry
            self.log.write_bytes(original)
            self.invoke("001", "Rewrite", success=False)
            self.assertEqual(original, self.log.read_bytes())

    def test_reject_invalid_entries_and_missing_guides(self):
        for args in (("bad", "Summary"), ("001", "One\nTwo"), ("003", "Missing guide")):
            self.invoke(*args, success=False)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
