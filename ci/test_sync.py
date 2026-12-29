"""Exercise host polling with local Git repositories and no Jenkins access."""

from dataclasses import replace
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ci import promotion
from ci.measure import git
from ci.registry import Registry
from ci.service import scan
from ci.source import Config, revisions
from ci.sync import announced, synchronize


MASTER = "refs/heads/master"
A = "refs/heads/story/070"
B = "refs/heads/fix/b"


class SyncTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name).resolve()
        self.repo = root / "candidate"
        self.origin = root / "published"
        self.path = root / "monitor.json"
        for repo in (self.repo, self.origin):
            repo.mkdir()
            git(repo, "init", "--template=", "-b", "master")
        self.settings = dict(repository="candidate", refs=[A, B], origin=str(self.origin))
        self.path.write_text(json.dumps(self.settings))
        self.first = self.advance()
        git(self.origin, "update-ref", A, self.first)
        self.second = self.advance()
        git(self.origin, "update-ref", B, self.second)
        git(self.origin, "tag", "ignored")
        git(self.origin, "branch", "ignored")

    def advance(self):
        git(self.origin, "commit", "--allow-empty", "-m", "Published revision")
        return git(self.origin, "rev-parse", MASTER)

    @patch("ci.registry.Registry.reconcile")
    @patch("ci.client.Jenkins.submit", return_value=("queued", None))
    def test_promotion_observes_published_tips_without_submitting_builds(self, submit, _reconcile):
        config = Config.read(self.path)
        registry = Registry(config)

        def accepted():
            checks = []
            for row in registry.history():
                try:
                    promotion.tips(config, row)
                except ValueError:
                    checks.append(False)
                else:
                    checks.append(True)
            return checks

        self.assertEqual(scan(registry), 0)
        before = accepted()
        self.advance()
        stale = accepted()
        self.assertEqual(submit.call_count, 3)
        self.assertEqual(scan(registry), 0)
        after = accepted()
        self.assertEqual(submit.call_count, 6)
        self.assertEqual((before, stale, after), ([True] * 3, [False] * 3, [False] * 3 + [True] * 3))

    @patch("ci.registry.Registry.reconcile")
    @patch("ci.client.Jenkins.submit", return_value=("queued", None))
    def test_scan_revalidates_both_sources_and_master_when_only_master_changes(self, submit, _reconcile):
        config = Config.read(self.path)
        registry = Registry(config)
        self.assertEqual(scan(registry), 0)
        self.assertEqual(scan(Registry(config)), 0)
        self.assertEqual(submit.call_count, 3)
        parent = registry.history()[0]
        latest = self.advance()
        with self.assertRaisesRegex(ValueError, "target"):
            registry.retry(parent["id"])
        self.assertEqual(scan(Registry(config)), 0)
        self.assertEqual(submit.call_count, 6)
        self.assertEqual([(row["ref"], row["sha"], row["target_sha"]) for row in registry.history()],
                         [(A, self.first, self.second), (B, self.second, self.second), (MASTER, self.second, ""),
                          (A, self.first, latest), (B, self.second, latest), (MASTER, latest, "")])
        git(self.origin, "update-ref", "-d", B)
        self.advance()
        self.assertEqual(scan(Registry(config)), 1)
        self.assertEqual(submit.call_count, 6)
        self.assertEqual(len(registry.history()), 6)

    @patch("ci.client.Jenkins.submit", side_effect=TimeoutError)
    def test_returning_source_is_observed_once_across_restarts(self, submit):
        config = Config.read(self.path)
        counts = []
        for revision in (self.first, self.second, self.second, self.first, self.first):
            git(self.origin, "update-ref", A, revision)
            list(Registry(config).observe(self.fail))
            counts.append(sum(call.args[0]["ref"] == A for call in submit.call_args_list))
        self.assertEqual(counts, [1, 2, 2, 3, 3])
        rows = Registry(config).history()
        branch = [row for row in rows if row["ref"] == A]
        self.assertEqual([row["sha"] for row in branch], [self.first, self.second, self.first])
        self.assertTrue(all(row["status"] == "unknown" and row["parent"] is None
                            and row["target_sha"] == self.second for row in branch))
        self.assertEqual([row["target_sha"] for row in rows if row["ref"] == MASTER], [""])
        self.assertEqual(submit.call_count, 5)

    @patch("ci.client.Jenkins.submit", side_effect=TimeoutError)
    def test_published_retry_between_scans_updates_the_observed_pair(self, submit):
        config = Config.read(self.path)
        registry = Registry(config)
        parent, _ = registry.admit(A, self.first)
        changed = self.advance()
        previous, _ = registry.admit(A, self.first)
        git(self.origin, "update-ref", MASTER, self.second)
        child, status = registry.retry(parent)
        self.assertEqual(status, "unknown")
        git(self.origin, "update-ref", MASTER, changed)
        returned = Registry(config).admit(A, self.first)
        self.assertIsNotNone(returned)
        self.assertNotEqual(returned[0], previous)
        self.assertIsNone(Registry(config).admit(A, self.first))
        self.assertEqual(submit.call_count, 4)
        self.assertEqual([(row["id"], row["parent"], row["target_sha"]) for row in registry.history()],
                         [(parent, None, self.second), (previous, None, changed),
                          (child, parent, self.second), (returned[0], None, changed)])

    @patch("ci.client.Jenkins.submit", side_effect=TimeoutError)
    def test_scan_does_not_repeat_a_published_retry_with_a_lost_response(self, submit):
        config = Config.read(self.path)
        registry = Registry(config)
        parent, _ = registry.admit(A, self.first)
        self.advance()
        registry.admit(A, self.first)
        git(self.origin, "update-ref", MASTER, self.second)
        registry.retry(parent)
        self.assertIsNone(Registry(config).admit(A, self.first))
        self.assertEqual(submit.call_count, 3)

    def test_allowed_heads_and_target_only_change(self):
        config = Config.read(self.path)
        git(self.repo, "config", "remote.origin.url", "invalid")
        git(self.repo, "config", "url.invalid.insteadOf", self.origin.as_uri())
        expected = {A: self.first, B: self.second, MASTER: self.second}
        with patch.dict(os.environ, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="url.invalid.insteadOf",
                        GIT_CONFIG_VALUE_0=self.origin.as_uri()):
            self.assertEqual(synchronize(config), expected)
            self.assertEqual(dict(revisions(config)), expected)
        self.assertEqual(synchronize(config), expected)
        self.assertEqual(set(git(self.repo, "for-each-ref", "--format=%(refname)").splitlines()), set(expected))
        expected[MASTER] = self.advance()
        self.assertEqual(synchronize(config), expected)
        self.assertEqual(config.target_tip(), (MASTER, expected[MASTER]))
        self.assertEqual(git(self.repo, "cat-file", "-t", expected[MASTER]), "commit")

    def test_suffix_matches_cannot_block_or_replace_master(self):
        config = Config.read(self.path)
        git(self.origin, "update-ref", "refs/heads/team/" + MASTER, self.first)
        git(self.origin, "update-ref", "refs/heads/\u00e9quipe/" + MASTER, self.first)
        expected = {A: self.first, B: self.second, MASTER: self.second}
        self.assertEqual(synchronize(config), expected)
        self.assertEqual(set(git(self.repo, "for-each-ref", "--format=%(refname)").splitlines()), set(expected))

        git(self.origin, "update-ref", A, self.second)
        git(self.origin, "update-ref", "-d", MASTER)
        with self.assertRaisesRegex(ValueError, "Cannot synchronize"):
            synchronize(config)
        self.assertEqual(dict(revisions(config)), expected)

    def test_local_mode_never_launches_git(self):
        self.path.write_text(json.dumps(dict(repository="candidate", refs=[MASTER])))
        with patch("ci.sync.subprocess.run") as run:
            self.assertIsNone(synchronize(Config.read(self.path)))
            run.assert_not_called()

    def test_origin_and_ref_boundaries(self):
        config = Config.read(self.path)
        self.assertNotEqual(config.key, replace(config, origin=None).key)
        self.assertNotIn(str(self.origin), config.key)
        for origin in ("origin", str(self.repo), str(self.repo / "other"), None,
                       "https://marker@github.com/org/iacockpit", "https://github.com.evil/org/iacockpit",
                       "https://github.com/org/other", "--upload-pack=marker"):
            with self.subTest(origin=origin):
                self.path.write_text(json.dumps(dict(self.settings, origin=origin)))
                with self.assertRaises(ValueError) as error:
                    Config.read(self.path)
                self.assertNotIn("marker", str(error.exception))
        for refs in ([A, A.upper()], [A, A + "/child"], ["refs/tags/a"], ["refs/heads/*"],
                     [A, "refs/heads/../marker"], [f"refs/heads/{i}" for i in range(64)]):
            self.path.write_text(json.dumps(dict(self.settings, refs=refs)))
            with self.assertRaises(ValueError):
                Config.read(self.path)

    def test_deleted_or_unavailable_origin_never_publishes_partial_update(self):
        config = Config.read(self.path)
        previous = synchronize(config)
        git(self.origin, "update-ref", A, self.advance())
        git(self.origin, "update-ref", "-d", B)
        for missing in (False, True):
            if missing:
                self.origin.rename(self.origin.with_name("unavailable"))
            with self.assertRaisesRegex(ValueError, "Cannot synchronize") as error:
                synchronize(config)
            self.assertNotIn(str(self.origin), str(error.exception))
            self.assertEqual(dict(revisions(config)), previous)
            self.assertFalse((self.repo / ".git/packed-refs.lock").exists())

    def test_false_advertisement_or_changed_tip_fails_closed(self):
        config = Config.read(self.path)
        previous = synchronize(config)
        self.advance()
        with patch("ci.sync.announced", return_value=previous):
            with self.assertRaises(ValueError):
                synchronize(config)
        self.assertEqual(dict(revisions(config)), previous)
        current = {**previous, MASTER: git(self.origin, "rev-parse", MASTER)}
        with patch("ci.sync.announced", side_effect=[current, previous]):
            with self.assertRaises(ValueError):
                synchronize(config)
        self.assertEqual(dict(revisions(config)), previous)

    def test_lock_loose_override_and_unmanaged_refs(self):
        config = Config.read(self.path)
        previous = synchronize(config)
        git(self.repo, "branch", "keep", self.first)
        git(self.repo, "pack-refs", "--all")
        self.advance()
        lock = self.repo / ".git/packed-refs.lock"
        lock.write_bytes(b"busy")
        with self.assertRaises(ValueError):
            synchronize(config)
        self.assertEqual(lock.read_bytes(), b"busy")
        lock.unlink()
        self.assertEqual(dict(revisions(config)), previous)
        git(self.repo, "update-ref", A, self.second)
        with self.assertRaises(ValueError):
            synchronize(config)
        self.assertEqual(dict(revisions(config)), {**previous, A: self.second})
        git(self.repo, "pack-refs", "--all")
        self.assertEqual(synchronize(config)[A], self.first)
        self.assertEqual(git(self.repo, "rev-parse", "keep"), self.first)

    def test_selected_commit_integrity_is_checked_before_publication(self):
        config = Config.read(self.path)
        previous = synchronize(config)
        new = self.advance()
        objects = self.origin / ".git/objects"
        commit = objects / new[:2] / new[2:]
        commit.chmod(0o600)
        commit.write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            synchronize(config)
        self.assertEqual(dict(revisions(config)), previous)


class AdvertisementTest(unittest.TestCase):
    def test_suffix_matches_are_ignored_only_when_not_requested(self):
        nested = "refs/heads/team/" + MASTER
        sha, other = "a" * 40, "b" * 40
        extra = f"{other}\t{nested}\n".encode()
        output = extra + f"{sha}\t{MASTER}\n".encode()
        self.assertEqual(announced(output, (MASTER,)), {MASTER: sha})
        self.assertEqual(announced(output, (MASTER, nested)), {MASTER: sha, nested: other})
        with self.assertRaisesRegex(ValueError, "Missing origin ref"):
            announced(extra, (MASTER,))

    def test_missing_duplicate_unexpected_and_invalid_heads(self):
        good = f"{'a' * 40}\t{MASTER}\n"
        for value in ("", good * 2, good + good.replace(MASTER, A), good.replace("a" * 40, "0" * 40),
                      good.replace("a" * 40, "HEAD")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                announced(value.encode(), (MASTER,))
