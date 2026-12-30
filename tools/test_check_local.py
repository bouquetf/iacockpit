"""Post-build local release checks."""
import json
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import check_local


class LocalCheckTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.output = stack.enter_context(redirect_stdout(StringIO()))
        state = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.receipt = state / "20261229" / "receipt.json"
        self.receipt.parent.mkdir()
        self.revision = "a" * 40
        self.receipt.write_text(json.dumps(dict(status="healthy", environment="local",
                                                image="image", revision=self.revision, package="b" * 64)))
        self.app = {"Id": "app", "Image": "image", "State": {"Running": True, "StartedAt": "start"},
                    "NetworkSettings": {"Ports": {"8080/tcp": [
                        {"HostIp": "127.0.0.1", "HostPort": "8080"}]}},
                    "Config": {"Labels": {
            "org.opencontainers.image.revision": self.revision, "io.iacockpit.package": "b" * 64}}}
        deploy = check_local.deploy
        stack.enter_context(patch.object(deploy, "STATE", state))
        stack.enter_context(patch.object(deploy, "deployment_plan"))
        self.local = stack.enter_context(patch.object(deploy, "local_state", return_value=("db", self.app)))
        self.tip = stack.enter_context(patch.object(deploy, "tip", return_value=self.revision))
        self.probe = stack.enter_context(patch.object(deploy, "check_app"))

    def test_current_release_requires_live_probes(self):
        check_local.check()
        self.probe.assert_called_once_with(self.app, "image", check_local.deploy.URL)

    def test_stopped_app(self):
        self.app["State"]["Running"] = False
        with self.assertRaisesRegex(ValueError, "stopped"):
            check_local.check()

    def test_healthy_previous_release(self):
        self.tip.return_value = "c" * 40
        with self.assertRaisesRegex(ValueError, "differs"):
            check_local.check()

    def test_master_changed_during_probe(self):
        self.tip.side_effect = [self.revision, "d" * 40]
        with self.assertRaisesRegex(ValueError, "changed"):
            check_local.check()

    def test_package_mismatch(self):
        self.app["Config"]["Labels"]["io.iacockpit.package"] = "e" * 64
        with self.assertRaisesRegex(ValueError, "receipt mismatch"):
            check_local.check()

    def test_missing_receipt(self):
        self.receipt.unlink()
        with self.assertRaisesRegex(ValueError, "Missing deployment receipt"):
            check_local.check()
        self.assertIn("homepage checks passed", self.output.getvalue())

    def test_unreachable_remote_preserves_availability(self):
        self.tip.side_effect = OSError()
        with self.assertRaises(OSError):
            check_local.check()
        self.assertIn("homepage checks passed", self.output.getvalue())

    def test_wrong_port_rejected_before_probe(self):
        self.app["NetworkSettings"]["Ports"]["8080/tcp"][0]["HostPort"] = "9000"
        with self.assertRaisesRegex(ValueError, "port binding"):
            check_local.check()
        self.probe.assert_not_called()

    def test_replacement_during_probe(self):
        for db, app in [("other", self.app), ("db", dict(self.app, Id="other")),
                        ("db", dict(self.app, State={"Running": True, "StartedAt": "later"}))]:
            self.local.side_effect = [("db", self.app), (db, app)]
            with self.assertRaisesRegex(ValueError, "instance changed"):
                check_local.check()

    def test_image_mismatch(self):
        self.app["Image"] = "other"
        with self.assertRaisesRegex(ValueError, "image mismatch"):
            check_local.check()
