"""Offline checks with synthetic identities, archive bytes and a read-only registry."""

from contextlib import nullcontext
from dataclasses import asdict, replace
from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from . import attestation, promotion, review
from .source import Config
from .test_observations import simulate_observations, synthetic_context


class AttestationTests(unittest.TestCase):
    def setUp(self):
        home = Path.cwd() / "synthetic"
        self.config = Config(home / "clone", ("refs/heads/main",), home / "ci" / "admissions.sqlite3")
        self.enterContext(patch.object(Path, "is_symlink", return_value=False))
        self.enterContext(patch.object(Path, "is_junction", return_value=False))
        self.enterContext(patch.object(promotion, "archive_file", side_effect=lambda *_: BytesIO(b"a" * 32)))
        self.scope = attestation.Request("iacockpit", 17, "1" * 32, "iacockpit-branches", 7,
                                         "b" * 40, "c" * 40, promotion.installation(self.config))
        self.request = asdict(self.scope)
        self.mandate = attestation.Mandate(self.scope, "case-17", "operator", "producer", "reader",
                                           "consumer", "private", 100, 120, True)
        self.authority = Mock(spec=attestation.Authority)
        self.authority.current.return_value = self.mandate
        self.enterContext(patch.object(attestation.time, "time", return_value=100))
        self.registry = Mock(config=self.config)
        self.registry.client.url = "synthetic"
        self.row = dict(id=self.scope.attempt, repo="iacockpit", job=self.scope.job, sha=self.scope.source,
                        target_sha=self.scope.target, target_ref="refs/heads/master", status="finished",
                        result="SUCCESS", url="synthetic/job/iacockpit-branches/7/")
        self.db = Mock()
        self.db.execute.return_value = [self.row]
        self.registry.transaction.return_value = nullcontext(self.db)
        self.enterContext(patch.object(promotion, "check_observation"))
        self.enterContext(patch.object(promotion, "local_tips"))
        context = dict(synthetic_context(), job=self.scope.job, targetSha=self.scope.target,
                       installationSha256=self.scope.installationSha256, policy="errors-v1")
        files = {"src/java/Test.java": "a" * 40, "web/src/a.ts": "b" * 40}
        snapshots = {"candidate": (self.scope.source, files), "reference": (self.scope.target, files)}
        self.enterContext(patch.object(promotion, "_verified_inputs", return_value=(context, snapshots)))
        self.document = review.requirements(context, snapshots)
        for reports in self.document["reports"].values():
            del reports["jetbrains"]
            for report in reports.values():
                report.update(command="synthetic", durationMs=8, complete=True, findings=[], profile="a" * 64)
        self.document["manual"].update(dict.fromkeys(review.OPTIONAL_CHECKS, "PASS"))
        simulate_observations(self.document)

    def test_isolated_view_must_preserve_both_absolute_paths(self):
        self.registry.config = replace(self.config)
        self.assertEqual(self.verify()["status"], "MATCH")
        for field in ("repository", "state"):
            path = getattr(self.config, field)
            with self.subTest(field=field):
                self.registry.config = replace(self.config, **{field: path.parent / "moved" / path.name})
                self.assertNotEqual(promotion.installation(self.registry.config), self.scope.installationSha256)
                self.assertEqual(self.verify(), {"status": "BLOCKED", "reason": "attempt-mismatch"})

    def verify(self, original=None, observations=None):
        raw = json.dumps(self.document).encode()
        self.authority.original.return_value = raw if original is None else original
        if observations is None:
            observations = json.dumps(self.document.get("observations")).encode()
        with (patch.object(attestation, "archive_file", return_value=BytesIO(raw)),
              patch.object(review, "archive_file", return_value=BytesIO(observations))):
            return attestation.verify(self.request, self.authority, self.registry)

    def test_operator_and_service_can_only_observe(self):
        for kind in ("operator", "service"):
            self.authority.current.return_value = replace(self.mandate, kind=kind)
            self.assertEqual(attestation.preflight(self.request, self.authority),
                             {"status": "READY", "reason": "reader-available"})
            self.assertEqual(self.verify(), {"status": "MATCH", "reason": "evidence-consistent"})
        self.assertTrue(all(call.args == (False,) for call in self.registry.transaction.call_args_list))
        self.registry.client.submit.assert_not_called()

    def test_missing_or_invalid_authority_has_no_access(self):
        for changes in (dict(starts=101), dict(expires=100), dict(producer="reader"), dict(consumer="reader"),
                        dict(consumer="producer"), dict(kind="candidate"), dict(channel=""), dict(read_only=1),
                        dict(scope=replace(self.scope, pr=18)), dict(reference="")):
            with self.subTest(changes=changes):
                self.authority.current.return_value = replace(self.mandate, **changes)
                self.assertEqual(attestation.preflight(self.request, self.authority)["status"], "BLOCKED")
                self.assertEqual(self.verify()["status"], "BLOCKED")
        self.authority.current.return_value = None
        self.assertEqual(self.verify()["status"], "BLOCKED")
        self.registry.transaction.assert_not_called()
        self.authority.original.assert_not_called()

    def test_request_cannot_supply_permissions_or_change_binding(self):
        for key, value in dict(repository="elsewhere", pr=True, attempt="2" * 32, job="iacockpit-master",
                               build=7.0, source="e" * 40, target="a" * 40, installationSha256="b" * 64,
                               read_only=True, approved=True).items():
            with self.subTest(key=key), patch.dict(self.request, {key: value}):
                self.assertEqual(self.verify()["status"], "BLOCKED")
        self.registry.transaction.assert_not_called()

    def test_originals_required_even_with_a_passing_export(self):
        for raw in (b"", b"{}", json.dumps(self.document).encode() + b" "):
            self.assertEqual(self.verify(original=raw)["status"], "BLOCKED")
            self.assertEqual(self.verify(observations=raw)["status"], "BLOCKED")
        self.authority.original.side_effect = OSError("PRIVATE")
        self.assertEqual(self.verify(), {"status": "BLOCKED", "reason": "evidence-unavailable"})

    def test_measured_failure_is_distinct_from_missing_evidence(self):
        self.document["manual"]["focusAndContrast"] = "FAIL"
        self.assertEqual(self.verify()["status"], "FAIL")
        del self.document["reports"]["candidate"]["typescript"]
        self.assertEqual(self.verify()["status"], "BLOCKED")

    def test_changed_installation_target_build_or_stale_attempt_blocks(self):
        for change in (dict(target_sha="f" * 40), dict(url="synthetic/job/iacockpit-branches/8/"),
                       dict(result="FAILURE")):
            with patch.dict(self.row, change):
                self.assertEqual(self.verify()["status"], "BLOCKED")
        with patch.object(promotion, "archive_file", side_effect=[BytesIO(b"a" * 32), BytesIO(b"d" * 32)]):
            self.assertEqual(self.verify(), {"status": "BLOCKED", "reason": "scope-changed"})
        promotion.check_observation.side_effect = [None, ValueError("PRIVATE")]
        self.assertEqual(self.verify(), {"status": "BLOCKED", "reason": "scope-changed"})

    def test_revocation_or_renewal_during_check_blocks(self):
        for active in (None, replace(self.mandate, reference="case-18")):
            self.authority.current.side_effect = [self.mandate, active]
            self.assertEqual(self.verify()["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
