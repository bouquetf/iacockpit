"""Synthetic service exchanges and promotion-only CLI checks. No external connection."""

from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
import io
import json
from pathlib import Path
import shutil
import sqlite3
import ssl
import tempfile
import unittest
from unittest.mock import Mock, patch

from . import attestation_client as client, evidence, observations, promotion
from .measure import git
from .registry import Registry
from .test_broker import PromotionFixture, check_disclosure
from .test_observations import simulate_observations

PRIVATE = "synthetic-private-marker"
NOW = 1_800_000_000_000


class ServiceFixture(unittest.TestCase):
    def setUp(self):
        profile = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(Path, "home", return_value=profile))
        self.tls = self.enterContext(patch("ssl.SSLContext"))
        self.connect = self.enterContext(patch("http.client.HTTPSConnection"))
        self.enterContext(patch("time.time_ns", return_value=NOW * 1_000_000))
        self.connection = self.connect.return_value
        self.connection.getresponse.side_effect = self.respond
        self.settings = profile / ".iacockpit-ci" / "attestation-service"
        self.settings.mkdir(parents=True)
        for name in ("ca.pem", "client.pem", "client.key"):
            (self.settings / name).write_text(PRIVATE)
        self.installation = "a" * 64
        self.pin = self.settings / "installation.sha256"
        self.pin.write_text(self.installation)
        self.approved = "b" * 64
        self.requests = {}
        self.calls = []
        self.modify = lambda method, path, reply: reply

    def respond(self):
        args, kwargs = self.connection.request.call_args
        method, path = args
        nonce = kwargs["headers"]["X-Attestation-Nonce"]
        self.assertNotIn(nonce, [call[2] for call in self.calls])
        self.calls.append((method, path, nonce))
        reply = dict(protocol="iacockpit-attestation-v1", installationSha256=self.installation, nonce=nonce,
                     qualified=True, state="READY", issuedAtMs=NOW, expiresAtMs=NOW + 60000)
        if method == "PUT":
            binding = json.loads(kwargs["body"])
            self.assertEqual(path, "/v1/attestations/" + observations.digest(binding))
            self.assertEqual(self.requests.setdefault(path, binding), binding)
        else:
            self.assertEqual(method, "GET")
            self.assertIsNone(kwargs["body"])
        if path != "/v1/status":
            reply.update(state="ACTIVE", binding=self.requests[path], reviewSha256=self.approved)
        reply = self.modify(method, path, reply)
        response = Mock(status=200, headers=Message())
        response.headers["Content-Type"] = "application/json"
        response.read.return_value = reply if isinstance(reply, bytes) else json.dumps(reply).encode()
        response.headers["Content-Length"] = str(len(response.read.return_value))
        return response

    def run_cli(self, command, *args):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output), patch("sys.argv", ["ci", *args]):
            try:
                status = command()
            except SystemExit as error:
                status = error.code
        text = output.getvalue()
        check_disclosure(text, [PRIVATE, self.approved, self.installation, "reviewSha256"])
        return status, text


class PreflightTests(ServiceFixture):
    def test_preflight_sends_no_candidate_or_receipt(self):
        self.assertEqual(self.run_cli(client.main), (0, "Attestation READY\n"))
        self.tls.assert_called_once_with(ssl.PROTOCOL_TLS_CLIENT)
        self.tls.return_value.load_verify_locations.assert_called_once_with(cafile=self.settings / "ca.pem")
        self.tls.return_value.load_cert_chain.assert_called_once_with(
            self.settings / "client.pem", self.settings / "client.key", password=b"")
        self.connect.assert_called_once_with("127.0.0.1", 9443, timeout=5, context=self.tls.return_value)
        self.assertEqual([call[:2] for call in self.calls], [("GET", "/v1/status")])
        self.connection.close.assert_called_once()

    def test_only_attestation_requests_allow_time_for_synchronous_promotion(self):
        service = client.Service()
        binding = {"pr": 1}
        path = "/v1/attestations/" + observations.digest(binding)
        for method in ("PUT", "GET"):
            self.assertEqual(service.exchange(method, path, binding), self.approved)
        self.assertEqual([call.kwargs["timeout"] for call in self.connect.call_args_list], [5, 120, 120])

    def test_missing_installation_and_transport_errors_are_sanitized(self):
        self.pin.unlink()
        self.assertEqual(self.run_cli(client.main)[0], 2)
        self.connect.assert_not_called()
        self.pin.write_text(self.installation)
        self.connection.getresponse.side_effect = ssl.SSLError(PRIVATE)
        code, message = self.run_cli(client.main)
        self.assertEqual(code, 2)
        self.assertIn("operator", message)
        self.connection.close.assert_called_once()

    def test_preflight_rejects_observation_replay_expiry_and_ambiguous_responses(self):
        for change in (dict(protocol="observation"), dict(qualified=1), dict(qualified=False), dict(nonce=PRIVATE),
                       dict(state="ACTIVE"), dict(installationSha256="f" * 64), dict(extra=PRIVATE),
                       dict(issuedAtMs=NOW + 1), dict(expiresAtMs=NOW), dict(expiresAtMs=NOW + 300001),
                       dict(issuedAtMs=float(NOW)), dict(expiresAtMs=True)):
            with self.subTest(change=change):
                self.modify = lambda method, path, reply: dict(reply, **change)
                self.assertEqual(self.run_cli(client.main)[0], 2)
        for data in (b"{}", b"x" * 8193, b"\xff"):
            self.modify = lambda method, path, reply: data
            self.assertEqual(self.run_cli(client.main)[0], 2)

    def test_rejects_duplicate_fields_and_ambiguous_http_framing(self):
        self.modify = lambda method, path, reply: b'{"qualified":false,' + json.dumps(reply).encode()[1:]
        self.assertEqual(self.run_cli(client.main)[0], 2)
        self.modify = lambda method, path, reply: reply
        for header, value in (("Content-Length", "0"), ("Transfer-Encoding", "chunked"),
                              ("Content-Type", "text/plain")):
            def ambiguous():
                response = self.respond()
                response.headers[header] = value
                return response

            self.connection.getresponse.side_effect = ambiguous
            self.assertEqual(self.run_cli(client.main)[0], 2)


class PromotionTests(PromotionFixture, ServiceFixture):
    def setUp(self):
        super().setUp()
        self.create()
        self.installation = self.context["installationSha256"]
        self.pin.write_text(self.installation)
        self.enterContext(patch("ci.client.Jenkins.query", return_value=self.build))
        self.configured = self.enterContext(patch("ci.deployment.configured", return_value=True))
        self.enqueue = self.enterContext(patch("ci.deployment.enqueue_pass"))
        self.approve = self.enterContext(patch("ci.deployment.approve_test"))
        self.decision = self.enterContext(patch.object(promotion, "decision", wraps=promotion.decision))
        self.report = self.file.with_suffix(".promotion.txt")

    def invoke(self, *args):
        options = args or ("--promotion-only", "--pr", "1")
        result = self.run_cli(evidence.main, "--config", str(self.home / "monitor.json"), *options, self.row["id"])
        self.configured.assert_not_called()
        self.enqueue.assert_not_called()
        self.approve.assert_not_called()
        return result

    def test_lost_reply_and_repeated_cli_reconcile_one_request_with_fresh_confirmation(self):
        def interrupt(method, path, reply):
            if method == "PUT":
                raise TimeoutError(PRIVATE)
            return reply

        with patch.object(self, "modify", interrupt):
            self.assertEqual(self.invoke()[0], 2)
        self.assertFalse(self.report.exists())
        self.decision.assert_not_called()
        stored = None
        for _ in range(2):
            status, diagnostic = self.invoke()
            self.assertEqual(status, 0, diagnostic)
            self.assertIn("Promotion PASS", diagnostic)
            lines = self.report.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[-1], "Promotion PASS")
            proof = json.loads(" ".join(lines[:-1]))
            self.assertEqual(proof["review"], self.approved)
            self.assertEqual(proof["attempt"], self.row["id"])
            self.assertEqual(proof["manifest"], self.context["manifestSha256"])
            current = (self.report.read_bytes(), self.report.stat().st_mtime_ns)
            if stored is not None:
                self.assertEqual(current, stored)
            stored = current
        self.assertEqual(self.decision.call_count, 4)
        self.assertEqual(self.decision.call_args.args[-1], self.approved)
        self.assertEqual([call[0] for call in self.calls], ["GET", "PUT"] + ["GET", "PUT", "GET"] * 2)
        binding, = self.requests.values()
        self.assertEqual(binding, dict(pr=1, contextSha256=observations.digest(self.context),
                                       installationSha256=self.installation, attempt=self.row["id"],
                                       job=self.row["job"],
                                       build=self.build["number"], requestedSha=self.row["sha"],
                                       targetSha=self.row["target_sha"], testedSha=self.context["testedSha"],
                                       manifestSha256=self.context["manifestSha256"],
                                       packageSha256=self.context["packageSha256"]))

    def test_read_only_cli_does_not_create_migrate_or_rebind_registry(self):
        state = self.registry.config.state
        with self.registry.transaction() as db:
            db.execute("PRAGMA user_version=6")
        previous = state.read_bytes()
        self.assertEqual(self.invoke()[0], 2)
        self.assertTrue(state.read_bytes() == previous)
        with self.registry.transaction() as db:
            db.execute("PRAGMA user_version=7")
            db.execute("UPDATE control SET alias='unknown'")
        self.assertEqual(self.invoke()[0], 2)
        state.unlink()
        self.assertEqual(self.invoke()[0], 2)
        self.assertFalse(state.exists())
        self.connect.assert_not_called()

    def test_read_only_registry_enforces_sqlite_read_only_access(self):
        registry = Registry(self.registry.config, read_only=True)
        with registry.transaction(False) as db, self.assertRaises(sqlite3.OperationalError):
            db.execute("UPDATE control SET stops=1")

    def test_final_confirmation_cannot_hide_new_target(self):
        def move_target(method, path, reply):
            if method == "GET" and path != "/v1/status":
                git(self.repo, "update-ref", self.row["target_ref"], self.row["sha"])
            return reply

        self.modify = move_target
        self.assertEqual(self.invoke()[0], 2)
        self.assertFalse(self.report.exists())
        self.assertEqual(self.decision.call_count, 2)

    def test_private_export_refuses_changed_and_linked_proofs(self):
        self.report.write_text(PRIVATE)
        self.assertEqual(self.invoke()[0], 2)
        self.assertEqual(self.report.read_text(), PRIVATE)
        self.report.unlink()
        self.assertEqual(self.invoke()[0], 0)
        linked = self.home / "linked"
        linked.hardlink_to(self.report)
        self.assertEqual(self.invoke()[0], 2)
        self.assertTrue(self.report.samefile(linked))

    def test_cli_rejects_other_modes_and_explicit_or_ambiguous_inputs(self):
        for options in (("--promotion",), ("--approve-test",), ("--requirements",), (),
                        ("--promotion-only", "--review-sha256", self.approved), ("--promotion-only", "--pr", "2")):
            self.assertEqual(self.invoke(*options, "--pr", "1")[0], 2)
        for pr in ("0", "-1", "1.0", "01"):
            self.assertEqual(self.invoke("--promotion-only", "--pr", pr)[0], 2)
        self.connect.assert_not_called()

    def test_unverified_inputs_do_not_reach_service(self):
        shutil.copytree(self.settings, self.repo / ".iacockpit-ci" / "attestation-service")
        with patch.object(Path, "home", return_value=self.repo):
            self.assertEqual(self.invoke()[0], 2)
        self.connect.assert_not_called()
        with patch.dict(self.build, result="FAILURE"):
            self.assertEqual(self.invoke()[0], 2)
        self.pin.write_text("f" * 64)
        with patch.object(self, "installation", "f" * 64):
            self.assertEqual(self.invoke()[0], 2)
        self.pin.write_text(self.installation)
        git(self.repo, "update-ref", self.row["target_ref"], self.row["sha"])
        self.assertEqual(self.invoke()[0], 2)
        self.assertFalse(self.requests)
        self.decision.assert_not_called()

    def test_changed_binding_or_non_active_receipt_never_reaches_promotion(self):
        with patch.object(promotion, "inputs", return_value=(self.context, self.snapshots)):
            for key in ("pr", "contextSha256", *client.FIELDS):
                with self.subTest(field=key):
                    self.modify = lambda method, path, reply: (dict(
                        reply, binding=dict(reply["binding"], **{key: True if key == "pr" else PRIVATE})
                    ) if method == "PUT" else reply)
                    self.assertEqual(self.invoke()[0], 2)
            for state in ("DENIED", "PENDING", "REVOKED"):
                def refuse(method, path, reply):
                    if method == "PUT":
                        reply.pop("reviewSha256")
                        reply["state"] = state
                    return reply

                self.modify = refuse
                code, diagnostic = self.invoke()
                self.assertEqual(code, 2)
                self.assertIn(state, diagnostic)
        self.decision.assert_not_called()

    def test_revocation_and_substitution_after_promotion_block_pass(self):
        for state in ("REVOKED", "ACTIVE"):
            def change(method, path, reply):
                if method == "GET" and path != "/v1/status":
                    reply["state"] = state
                    if state == "REVOKED":
                        reply.pop("reviewSha256")
                    else:
                        reply["reviewSha256"] = "d" * 64
                return reply

            self.modify = change
            code, diagnostic = self.invoke()
            self.assertEqual(code, 2)
            self.assertNotIn("d" * 64, diagnostic)
            self.assertIn("Promotion BLOCKED", diagnostic)
        self.assertEqual(self.decision.call_count, 2)

    def test_changed_evidence_during_issuance_blocks_even_an_otherwise_valid_decision(self):
        def change(method, path, reply):
            if method == "PUT":
                self.build["timestamp"] += 1
                self.document["context"]["timestampMs"] = self.build["timestamp"]
                simulate_observations(self.document, self.home)
                self.approved = self.save()
                reply["reviewSha256"] = self.approved
            return reply

        self.modify = change
        self.assertEqual(self.invoke()[0], 2)
        self.decision.assert_called_once()
        self.assertEqual(promotion.decision(self.registry, self.row, self.approved)[0], "PASS")

    def test_service_cannot_replace_the_actual_promotion_check(self):
        self.document["manual"]["focusAndContrast"] = "FAIL"
        self.approved = self.save()
        code, diagnostic = self.invoke()
        self.assertEqual(code, 1, diagnostic)
        self.assertIn("Promotion FAIL", diagnostic)
        self.file.write_text(PRIVATE)
        self.assertEqual(self.invoke()[0], 2)
        self.assertEqual(self.decision.call_count, 2)
