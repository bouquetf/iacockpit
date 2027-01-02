"""Exercise the issuer with isolated profiles, synthetic decisions and a disposable registry."""

from contextlib import closing, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from ci import issuer, issuer_identity, issuer_policy as policy, promotion
from ci.source import Config, MASTER


class IssuerTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="issuer-marker-"))).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)))
        self.assertEqual(self.home, Path.home())
        self.enterContext(patch.object(issuer, "PORT", 0))
        self.authority = self.home / "authority"
        self.authority.mkdir()
        self.enterContext(patch.object(policy, "AUTHORITY", self.authority))
        self.check_acl = policy._check_authority_acl
        self.enterContext(patch.object(policy, "_check_authority_acl"))
        self.directory = self.home / ".iacockpit-ci" / "attestation-issuer"
        self.config_path = self.home / "config.json"
        ref = "refs/heads/topic"
        self.config_path.write_text(json.dumps(dict(repository="clone", refs=[ref], target=MASTER)))
        (self.home / "clone/.git/refs").mkdir(parents=True)
        config = Config.read(self.config_path)
        (self.home / "builds").mkdir()
        (self.home / "builds/owner").write_text("1" * 32)
        self.attempt = "a" * 32
        self.installation = promotion.installation(config)
        self.context = dict(installationSha256=self.installation, attempt=self.attempt, job=config.job(ref),
                            build=5, requestedSha="1" * 40, testedSha="2" * 40, targetSha="3" * 40,
                            manifestSha256="4" * 64, packageSha256="5" * 64, ref=ref)
        self.binding = dict(pr=108, contextSha256=policy.digest(self.context), **{
            field: self.context[field] for field in policy.FIELDS})
        self.key = policy.digest(self.binding)
        self.review = json.dumps(dict(context=self.context)).encode()
        self.approved = hashlib.sha256(self.review).hexdigest()
        (self.home / "reviews").mkdir()
        self.original = self.home / "reviews" / (self.attempt + ".json")
        self.original.write_bytes(self.review)
        with closing(sqlite3.connect(config.state)) as db, db:
            db.execute("PRAGMA user_version=7")
            db.execute("CREATE TABLE control (path, alias, port)")
            db.execute("INSERT INTO control VALUES(?,?,?)", (config.key, config.alias, config.port))
            db.execute("CREATE TABLE attempts (id, ref, target_ref)")
            db.execute("INSERT INTO attempts VALUES(?,?,?)", (self.attempt, ref, MASTER))
        self.mandate_path = self.authority / "mandate.json"
        self.export_path = self.authority / (self.attempt + ".json")
        self.mandate = dict(qualified=True, purpose="strict-attestation-v1", installationSha256=self.installation,
                            repository=config.key, target=MASTER, issuedAtMs=policy.now() - 10,
                            expiresAtMs=policy.now() + 120000)

    def provision(self, *, real=False):
        if real:
            self.assertEqual(self.directory, issuer_identity.prepare())
        else:
            self.directory.mkdir(parents=True)
            for name in issuer_identity.FILES:
                (self.directory / name).write_bytes(name.encode())
        self.mandate["caSha256"] = hashlib.sha256((self.directory / "ca.pem").read_bytes()).hexdigest()
        self.mandate_path.write_text(json.dumps(self.mandate))
        return self.reopen()

    def reopen(self):
        return policy.Policy(self.config_path, self.directory)

    def export(self, state="ACTIVE", **changes):
        data = dict(mandateSha256=policy.digest(self.mandate), binding=self.binding, state=state,
                    issuedAtMs=policy.now(), expiresAtMs=self.mandate["expiresAtMs"])
        if state == "ACTIVE":
            data["reviewSha256"] = self.approved
        data.update(changes)
        self.export_path.write_text(json.dumps(data))

    def test_absence_only_prepares_the_identity(self):
        with patch.object(sys, "argv", ["issuer", "ensure", "--config", str(self.config_path)]), \
                patch.object(issuer, "launch") as launch, redirect_stdout(io.StringIO()) as output:
            self.assertEqual(2, issuer.main())
        launch.assert_not_called()
        self.assertIn("mandate missing", output.getvalue())
        self.assertNotIn("issuer-marker", output.getvalue())
        self.assertNotIn("PRIVATE KEY", output.getvalue())
        self.assertTrue(self.directory.exists())
        self.assertFalse((self.directory.parent / "attestation-service").exists())
        self.assertEqual([], list(self.authority.iterdir()))

    def test_rejects_stale_unqualified_ambiguous_or_unrelated_mandates(self):
        self.provision()
        for change in (dict(qualified=1), dict(purpose="observation"), dict(target="main"), dict(repository="other"),
                       dict(caSha256="0" * 64), dict(installationSha256="0" * 64), dict(expiresAtMs=policy.now()),
                       dict(issuedAtMs=policy.now() + 60000), dict(approved=True)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.mandate_path.write_text(json.dumps(self.mandate | change))
                self.reopen()
        self.mandate_path.write_text('{"qualified":true,' + json.dumps(self.mandate)[1:])
        with self.assertRaises(ValueError):
            self.reopen()
        self.mandate_path.write_text(json.dumps(self.mandate))
        (self.home / "alias").hardlink_to(self.mandate_path)
        with self.assertRaises(ValueError):
            self.reopen()

    def test_service_cannot_provision_its_own_authority(self):
        self.provision()
        if os.name == "nt":
            with self.assertRaises(subprocess.CalledProcessError) as error:
                self.check_acl([self.mandate_path])
            self.assertEqual(1, error.exception.returncode)
            self.assertEqual(b"", error.exception.stderr)
        else:
            with self.assertRaises(ValueError):
                self.check_acl([self.mandate_path])

    def test_renewal_retires_the_original_listener(self):
        self.provision()
        renewed = self.mandate | dict(expiresAtMs=policy.now() + 180000)
        self.check_retirement(self.mandate_path, renewed)

    def test_ref_change_retires_the_original_listener(self):
        self.provision()
        updated = json.loads(self.config_path.read_bytes())
        updated["refs"].append("refs/heads/another")
        self.check_retirement(self.config_path, updated)
        self.assertIn("refs/heads/another", self.reopen().config.refs)

    def check_retirement(self, path, updated):
        with patch.object(issuer, "server") as start:
            instance = start.return_value.__enter__.return_value
            instance.policy = self.reopen()

            def renewal():
                self.assertEqual(1, instance.handle_request.call_count)
                path.write_text(json.dumps(updated))

            instance.handle_request.side_effect = renewal
            issuer.serve(self.config_path)
            instance.handle_request.assert_called_once()
            start.return_value.__exit__.assert_called_once()

    def test_registry_is_read_only_without_migration(self):
        service = self.provision()
        with service.registry.transaction(False) as db, self.assertRaises(sqlite3.OperationalError):
            db.execute("DELETE FROM attempts")
        with closing(sqlite3.connect(service.config.state)) as db:
            db.execute("PRAGMA user_version=6")
            with self.assertRaises(ValueError):
                self.reopen()
            self.assertEqual(6, db.execute("PRAGMA user_version").fetchone()[0])

    def test_only_a_protected_export_can_trigger_promotion(self):
        service = self.provision()
        with patch.object(promotion, "decision") as decide:
            self.assertEqual("PENDING", service.resolve(self.key, self.binding)["state"])
            self.assertEqual("PENDING", self.reopen().resolve(self.key)["state"])
            for change in (dict(binding=self.binding | dict(pr=109)), dict(mandateSha256="b" * 64),
                           dict(draft=True), dict(expiresAtMs=policy.now()), dict(reviewSha256="draft")):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    self.export(**change)
                    service.resolve(self.key)
            decide.assert_not_called()
        for change in (dict(pr=109), dict(build=True), dict(attempt="../secret"), dict(job="other"), dict(extra=1)):
            modified = self.binding | change
            with self.subTest(change=change), self.assertRaises(ValueError):
                service.resolve(policy.digest(modified), modified)
        with self.assertRaises(ValueError):
            service.resolve("0" * 64, self.binding)

    def test_reverify_after_restart_and_reject_digest_and_context_substitution(self):
        service = self.provision()
        self.export()
        with patch.object(promotion, "decision", return_value=("PASS", "private")) as decide:
            self.assertEqual(self.approved, service.resolve(self.key, self.binding)["reviewSha256"])
            self.assertEqual("ACTIVE", self.reopen().resolve(self.key)["state"])
            self.assertEqual(2, decide.call_count)
            self.assertEqual(self.approved, decide.call_args.args[2])
            self.original.write_bytes(b"replaced")
            with self.assertRaises(ValueError):
                service.resolve(self.key)
            self.export(reviewSha256="e" * 64)
            with self.assertRaises(ValueError):
                self.reopen().resolve(self.key)
            self.assertEqual(3, decide.call_count)

    def test_verified_review_must_match_every_field_of_the_binding(self):
        service = self.provision()
        self.binding["packageSha256"] = "0" * 64
        self.export()
        with patch.object(promotion, "decision", return_value=("PASS", "private")) as decide, \
                self.assertRaises(ValueError):
            service.resolve(policy.digest(self.binding), self.binding)
        decide.assert_called_once()

    def test_blocked_or_failed_promotion_never_issues_a_receipt(self):
        service = self.provision()
        self.export()
        for state in ("BLOCKED", "FAIL"):
            with patch.object(promotion, "decision", return_value=(state, "private")), self.assertRaises(ValueError):
                service.resolve(self.key, self.binding)

    def test_revocation_during_verification_survives_replay_and_restart(self):
        service = self.provision()
        self.export()

        def revoke(*args):
            self.export("REVOKED")
            return "PASS", "private"

        with patch.object(promotion, "decision", side_effect=revoke) as decide:
            self.assertEqual("REVOKED", service.resolve(self.key, self.binding)["state"])
            self.export()
            self.assertEqual("REVOKED", self.reopen().resolve(self.key)["state"])
            decide.assert_called_once()

    def test_denial_is_terminal_even_after_an_earlier_active_receipt(self):
        service = self.provision()
        self.export()
        with patch.object(promotion, "decision", return_value=("PASS", "private")) as decide:
            self.assertEqual("ACTIVE", service.resolve(self.key, self.binding)["state"])
            self.export("DENIED")
            self.assertEqual("DENIED", service.resolve(self.key)["state"])
            self.export()
            self.assertEqual("DENIED", self.reopen().resolve(self.key, self.binding)["state"])
            decide.assert_called_once()

    def test_revoked_authority_blocks_issuance_during_verification(self):
        service = self.provision()
        self.export()

        def revoke(*args):
            (self.authority / "revoked.json").touch()
            return "PASS", "private"

        with patch.object(promotion, "decision", side_effect=revoke), self.assertRaises(ValueError):
            service.resolve(self.key, self.binding)
        with self.assertRaises(ValueError):
            self.reopen()

    def test_reuse_authenticated_service_without_replacing_client_files(self):
        self.provision(real=True)
        with issuer.server(self.config_path) as server, patch.object(issuer, "PORT", server.server_port), \
                patch.object(issuer, "launch") as launch:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                issuer.ensure(self.config_path)
                launch.assert_not_called()
                directory = self.directory.parent / "attestation-service"
                self.assertEqual({"ca.pem", "client.pem", "client.key", "installation.sha256"},
                                 {file.name for file in directory.iterdir()})
                (directory / "client.key").write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    issuer.client_files(server.policy)
                self.assertEqual(b"changed", (directory / "client.key").read_bytes())
            finally:
                server.shutdown()
                thread.join(5)

    def test_ensure_never_launches_after_a_tls_failure(self):
        self.provision()
        with patch.object(issuer_identity, "prepare", return_value=self.directory), patch.object(issuer, "tls"), \
                patch.object(issuer, "ready", side_effect=ssl.SSLError()), patch.object(issuer, "launch") as launch, \
                self.assertRaises(ssl.SSLError):
            issuer.ensure(self.config_path)
        launch.assert_not_called()

    def test_ensure_waits_for_status_after_launch(self):
        self.provision()
        with patch.object(issuer_identity, "prepare", return_value=self.directory), patch.object(issuer, "tls"), \
                patch.object(issuer, "ready", side_effect=[ConnectionRefusedError(), None]) as ready, \
                patch.object(issuer, "client_files"), patch.object(issuer.subprocess, "Popen") as launch:
            issuer.ensure(self.config_path)
        self.assertEqual(2, ready.call_count)
        self.assertEqual([sys.executable, "-I", "-B"], launch.call_args.args[0][:3])
        self.assertEqual(["serve", "--config", str(self.config_path)], launch.call_args.args[0][-3:])
        self.assertEqual(promotion.CONTROL_ROOT, launch.call_args.kwargs["cwd"])
