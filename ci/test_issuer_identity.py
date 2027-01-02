"""Exercise provisioning with disposable profiles and no network or operator credentials."""

import hashlib
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from ci import issuer_identity as identity


class IssuerIdentityTests(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="synthetic-marker-"))).resolve()
        self.enterContext(patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home)))
        self.assertEqual(self.home, Path.home())
        self.root = self.home / ".iacockpit-ci" / "attestation-issuer"

    def snapshot(self):
        return {p.name: (p.stat().st_ino, p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).digest())
                for p in self.root.iterdir()}

    def launch(self):
        return subprocess.Popen([sys.executable, "-B", "-m", "ci.issuer_identity", "prepare"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def check_output(self, process, expected):
        stdout, stderr = process.communicate(timeout=45)
        self.assertEqual(expected, process.returncode)
        self.assertEqual("", stderr)
        self.assertNotIn("synthetic-marker", stdout)
        self.assertNotIn("PRIVATE KEY", stdout)
        self.assertTrue(stdout.startswith("Identity BLOCKED." if expected else "Identity prepared."))

    def test_simultaneous_launch_and_restart_reuse_one_inactive_identity(self):
        with self.launch() as first, self.launch() as second:
            self.check_output(first, 0)
            original = self.snapshot()
            self.check_output(second, 0)
        self.assertEqual({"ca.pem", "server.pem", "client.pem", "server.key", "client.key"}, set(original))
        self.assertEqual([self.root], list(self.root.parent.iterdir()))
        self.assertEqual(self.root, identity.inspect_identity())
        with self.launch() as restart:
            self.check_output(restart, 0)
        self.assertEqual(original, self.snapshot())
        self.check_handshake()

    def check_handshake(self):
        client = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        for context, role in ((client, "client"), (server, "server")):
            context.verify_mode = ssl.CERT_REQUIRED
            context.load_verify_locations(cafile=self.root / "ca.pem")
            context.load_cert_chain(self.root / (role + ".pem"), self.root / (role + ".key"), password=b"")
        incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
        peer = client.wrap_bio(incoming, outgoing, server_hostname="127.0.0.1")
        service = server.wrap_bio(outgoing, incoming, server_side=True)
        for _ in range(10):
            for endpoint in (peer, service):
                try:
                    endpoint.do_handshake()
                except ssl.SSLWantReadError:
                    pass
            if peer.version() and service.version():
                break
        self.assertIn(("IP Address", "127.0.0.1"), peer.getpeercert()["subjectAltName"])
        self.assertTrue(service.getpeercert())

    def test_inspection_is_read_only_and_partial_installation_is_never_repaired(self):
        with self.assertRaises(identity.IdentityError):
            identity.inspect_identity()
        self.assertFalse(self.root.parent.exists())
        self.root.mkdir(parents=True)
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
        self.assertEqual({}, self.snapshot())
        (self.root / "client.key").write_text("synthetic-marker")
        original = self.snapshot()
        with self.launch() as attempt:
            self.check_output(attempt, 2)
        self.assertEqual(original, self.snapshot())

    def test_interrupted_generation_leaves_no_installation_and_can_retry(self):
        def interrupt(directory):
            (directory / "temporary.key").write_bytes(b"synthetic-marker")
            raise OSError("synthetic-marker")

        with patch.object(identity, "_generate", interrupt), self.assertRaises(identity.IdentityError) as error:
            identity.prepare()
        self.assertNotIn("synthetic-marker", str(error.exception))
        self.assertEqual([], list(self.root.parent.iterdir()))
        self.assertEqual(self.root, identity.prepare())

    def test_directory_created_during_generation_cannot_be_replaced(self):
        publish = identity._publish

        def race(source, target):
            target.mkdir()
            publish(source, target)

        with patch.object(identity, "_publish", race), self.assertRaises(identity.IdentityError):
            identity.prepare()
        self.assertEqual({}, self.snapshot())

    def test_aliases_and_certificate_mismatch_block_reuse(self):
        identity.prepare()
        key = self.root / "server.key"
        alias = self.home / "alias"
        alias.hardlink_to(key)
        with self.assertRaises(identity.IdentityError):
            identity.inspect_identity()
        alias.unlink()
        ca = self.root / "ca.pem"
        certificate = ca.read_bytes()
        ca.write_bytes(certificate * 2)
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
        ca.write_bytes(certificate)
        key.write_bytes((self.root / "client.key").read_bytes())
        original = self.snapshot()
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
        self.assertEqual(original, self.snapshot())

    def test_revoked_identity_is_preserved(self):
        identity.prepare()
        (self.root / "revoked.json").write_bytes(b"synthetic-marker")
        original = self.snapshot()
        for operation in (identity.inspect_identity, identity.prepare):
            with self.assertRaisesRegex(identity.IdentityError, "revoked"):
                operation()
        self.assertEqual(original, self.snapshot())

    def test_rejects_profile_in_a_checkout(self):
        (self.home / ".git").mkdir()
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
        self.assertFalse(self.root.parent.exists())

    def test_rejects_redirected_identity_parent(self):
        elsewhere = self.home / "elsewhere"
        elsewhere.mkdir()
        if os.name == "nt":
            subprocess.run([identity.SYSTEM / "WindowsPowerShell/v1.0/powershell.exe", "-NoProfile",
                            "-NonInteractive", "-Command",
                            "New-Item -ItemType Junction -Path .iacockpit-ci -Target (Resolve-Path elsewhere)"],
                           cwd=self.home, capture_output=True, check=True, timeout=10)
        else:
            self.root.parent.symlink_to(elsewhere, target_is_directory=True)
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
        self.assertEqual([], list(elsewhere.iterdir()))

    def test_rejects_permission_drift(self):
        identity.prepare()
        if os.name == "nt":
            subprocess.run([identity.SYSTEM / "icacls.exe", self.root, "/inheritance:e"],
                           capture_output=True, check=True, timeout=10)
        else:
            self.assertEqual(0o700, self.root.stat().st_mode & 0o777)
            (self.root / "client.key").chmod(0o644)
        with self.assertRaises(identity.IdentityError):
            identity.prepare()
