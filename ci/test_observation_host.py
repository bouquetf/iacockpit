"""Synthetic, offline checks of the read-only review boundary."""

from dataclasses import asdict, replace
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch

from . import attestation, observation_host as host, observations
from .registry import Registry
from .source import Config, MASTER


class ObservationHostTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.exports = root / "independent"
        self.exports.mkdir()
        base = root / "private"
        base.mkdir()
        self.left = ("refs/heads/story/a", "a" * 40)
        self.right = ("refs/heads/story/b", "b" * 40)
        self.target = "c" * 40
        self.config = Config(root / "repo", (self.left[0], self.right[0], MASTER),
                             base / "admissions.sqlite3", target=MASTER,
                             origin="https://github.com/example/iacockpit.git")
        self.client = Mock(url="http://127.0.0.1:18080")
        self.reader = host.ReadRegistry(self.config, self.client)
        self.scope = attestation.Request("iacockpit", 85, "e" * 32, self.config.job(self.left[0]),
                                         1, self.left[1], self.target, "d" * 64)

    def test_no_creation_migration_or_writes(self):
        with self.assertRaises(ValueError):
            self.reader.history()
        self.assertFalse(self.config.state.exists())
        Registry(self.config)
        self.assertEqual(self.reader.history(), [])
        with self.reader.transaction() as db, self.assertRaises(sqlite3.OperationalError):
            db.execute("DELETE FROM control")
        with self.assertRaises(ValueError):
            host.ReadRegistry(replace(self.config, alias="other"), self.client).history()

    def test_scoped_samples_reject_foreign_attempt_and_saturation(self):
        pair = ["a" * 32, "b" * 32]
        identifier = "c" * 64
        with (patch.object(host, "docker") as listing,
              patch.object(host, "sample_runner") as reading):
            listing.return_value = identifier + " build-runner " + "d" * 32
            with self.assertRaises(ValueError):
                list(host.sample_events("e" * 32, pair))
            reading.assert_not_called()
            listing.return_value = identifier + " build-runner " + pair[0]
            reading.side_effect = [(1, 2, 3, 4), None, (1, 2, 8 * 2 ** 30, 0)]
            event, = host.sample_events("e" * 32, pair)
            self.assertEqual((event["memoryBytes"], event["tmpKiB"]), (3, 4))
            self.assertEqual(list(host.sample_events("e" * 32, pair)), [])
            with self.assertRaises(ValueError):
                list(host.sample_events("e" * 32, pair))

    def test_request_cannot_supply_a_mandate_or_the_export(self):
        authority = host.HostAuthority(lambda: None, self.exports, self.config)
        self.assertEqual(host.observe(asdict(self.scope), self.reader, authority)["status"], "BLOCKED")
        self.client.query.assert_not_called()
        with self.assertRaises(ValueError):
            host.HostAuthority(lambda: None, self.config.state.parent, self.config)

    def test_original_is_scoped_and_rechecked(self):
        mandate = attestation.Mandate(self.scope, "case", "service", "producer", "reader",
                                      "consumer", "private", 1, 200, True)
        authority = host.HostAuthority(Mock(side_effect=[mandate, None]), self.exports, self.config)
        (self.exports / (self.scope.attempt + ".json")).write_bytes(b"fixture")
        self.assertEqual(authority.original(mandate), b"fixture")
        with self.assertRaises(ValueError):
            authority.original(mandate)

    def test_preflight_rejects_old_readers_wrong_witness_stale_tips_and_reused_registry(self):
        Registry(self.config)
        context = dict(timestampMs=1, installationSha256="1" * 64)
        baseline = dict(context=context, observations=observations.template(context))
        check = host.check_batch
        with self.assertRaises(ValueError):
            check(self.reader, self.target, self.left, self.right, {"context": {}})
        stream = Mock()
        with self.assertRaises(ValueError):
            host.observe_batch(self.reader, self.target, self.left, self.right, {"context": {}}, stream)
        stream.assert_not_called()
        with self.assertRaises(ValueError):
            check(self.reader, self.target, self.left, self.left, baseline)
        with (patch.object(Config, "target_tip", return_value=(MASTER, self.target)),
              patch.object(host.promotion, "revisions", return_value=[self.left, self.right]),
              patch.object(host.promotion, "installation", return_value="verified")):
            self.assertEqual(check(self.reader, self.target, self.left, self.right, baseline), "verified")
            with (patch.object(host.host_collection, "collect", return_value={}),
                  patch.object(host.promotion, "installation", side_effect=["verified", "changed"]),
                  self.assertRaises(ValueError)):
                host.observe_batch(self.reader, self.target, self.left, self.right, baseline, stream)
            with self.assertRaises(ValueError):
                check(self.reader, self.target, self.left, (self.right[0], "f" * 40), baseline)
            with patch.object(self.reader, "history", return_value=[{}]), self.assertRaises(ValueError):
                check(self.reader, self.target, self.left, self.right, baseline)
