"""Regression checks for the local post-integration deployment boundary."""
import json
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import deploy_local as deploy
from ci.test_observations import simulate_observations, synthetic_context


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.revision = "a" * 40
        self.source = "b" * 40
        self.base = "c" * 40
        attempt = "1" * 32
        self.directory = self.root / attempt
        self.directory.mkdir()
        self.digest = deploy.sha256(b"package")
        (self.directory / "package.tar").write_bytes(b"package")
        result = dict(id=attempt, sha=self.source, testedSha=self.source, target=self.base,
                      result="SUCCESS", manifest="PASS", status="finished", job="review")
        (self.root / "result.json").write_text(json.dumps(result))
        manifest = dict(attempt=attempt, job="review", build=1, testedSha=self.source, targetSha=self.base,
                        pipeline="027", version=3, requestedSha=self.source, ref="refs/heads/main", phase="source",
                        tools={}, agent="agent1", parent=None, mode="fast-forward", parents=[self.base],
                        tree="c" * 40, sourceSha256="a" * 64, previousSha256=None,
                        targetRef="refs/heads/master", components=[
                            dict(name="quarkus-app", path="package.tar", sha256=self.digest)])
        raw = json.dumps(manifest).encode()
        (self.directory / "manifest.json").write_bytes(raw)
        context = dict(synthetic_context(), **deploy.report_context(manifest), policy="errors-v1",
                       packageSha256=self.digest, manifestSha256=deploy.sha256(raw), referenceExemption=None)
        document = dict(context=context)
        simulate_observations(document, self.root)
        draft = json.dumps(document).encode()
        (self.root / "draft.json").write_bytes(draft)
        proof = dict(attempt=attempt, pipeline="027", job="review", build=1, tested=self.source,
                     requestedSha=self.source, reference=self.base, review=deploy.sha256(draft),
                     phase="source", policy="errors-v1", exemption=None, parents=[self.base],
                     durationMs=context["durationMs"], timestampMs=context["timestampMs"],
                     observationsSha256=deploy.observations.digest(document["observations"]),
                     measurements=document["measurements"], manifest=deploy.sha256(raw), package=self.digest)
        (self.root / "promotion.txt").write_text(json.dumps(proof) + "\nPromotion PASS\n")
        stack.enter_context(redirect_stdout(StringIO()))
        stack.enter_context(patch.object(deploy, "STATE", self.root))
        self.tip = stack.enter_context(patch.object(deploy, "tip", return_value=self.revision))
        self.plan = stack.enter_context(patch.object(deploy, "deployment_plan",
                                                    return_value=dict(environment="local", trigger="after-merge")))
        self.run = stack.enter_context(patch.object(deploy, "run", side_effect=self.command))
        self.prepare = stack.enter_context(patch.object(deploy, "prepare", return_value="image"))
        self.original_backup = deploy.backup
        self.backup = stack.enter_context(patch.object(deploy, "backup", return_value="verified-generation"))
        self.health = stack.enter_context(patch.object(deploy, "check_app"))
        stack.enter_context(patch.object(deploy, "inspect", return_value={}))
        stack.enter_context(patch.object(deploy, "local_state", return_value=("db", None)))

    def command(self, *args, **kwargs):
        if args[0] == "git":
            return self.base if "show" in args else "tree"
        self.assertEqual(args[-len(deploy.ROLLOUT):], deploy.ROLLOUT)
        self.assertTrue(self.backup.called)

    def apply(self):
        deploy.deploy(self.root, self.revision, self.digest)

    def receipt(self):
        return json.loads(next(self.root.glob("*/receipt.json")).read_bytes())

    def test_explicit_approval_only(self):
        deploy.deploy(self.root, self.revision, None)
        with self.assertRaisesRegex(ValueError, "approved"):
            deploy.deploy(self.root, self.revision, "wrong")
        self.prepare.assert_not_called()
        self.backup.assert_not_called()

    def test_inconsistent_tree(self):
        self.run.side_effect = [self.base, "master", "candidate"]
        with self.assertRaisesRegex(ValueError, "tree"):
            self.apply()
        self.prepare.assert_not_called()

    def test_changed_evidence(self):
        for path in [self.root / "draft.json", self.root / "promotion.txt",
                     next((self.root / "observations").glob("*.json")),
                     self.directory / "package.tar", self.directory / "manifest.json"]:
            with self.subTest(path=path):
                data = path.read_bytes()
                path.write_bytes(data + b"x")
                with self.assertRaises(ValueError):
                    self.apply()
                path.write_bytes(data)
        self.prepare.assert_not_called()

    def test_export_rejects_different_requested_sha_with_matching_digests(self):
        manifest = self.directory / "manifest.json"
        draft = self.root / "draft.json"
        report = self.root / "promotion.txt"
        metadata = json.loads(manifest.read_bytes())
        document = json.loads(draft.read_bytes())
        proof = json.loads(report.read_text().splitlines()[0])
        metadata["requestedSha"] = "d" * 40
        manifest.write_bytes(json.dumps(metadata).encode())
        proof["manifest"] = deploy.sha256(manifest.read_bytes())
        document["context"].update(requestedSha=metadata["requestedSha"], manifestSha256=proof["manifest"])
        simulate_observations(document, self.root)
        draft.write_bytes(json.dumps(document).encode())
        proof["review"] = deploy.sha256(draft.read_bytes())
        proof["observationsSha256"] = deploy.observations.digest(document["observations"])
        report.write_text(json.dumps(proof) + "\nPromotion PASS\n")
        with self.assertRaisesRegex(ValueError, "observations"):
            self.apply()
        self.prepare.assert_not_called()

    def test_export_requires_replay_even_with_matching_digests(self):
        draft = self.root / "draft.json"
        report = self.root / "promotion.txt"
        document = json.loads(draft.read_bytes())
        proof = json.loads(report.read_text().splitlines()[0])
        block = document["observations"]
        block["isolation"].pop()
        next((self.root / "observations").glob("*.json")).write_text(json.dumps(block))
        proof["observationsSha256"] = deploy.observations.digest(block)
        for case in ("partial", "legacy"):
            if case == "legacy":
                del document["observations"]
                del proof["observationsSha256"]
            draft.write_bytes(json.dumps(document).encode())
            proof["review"] = deploy.sha256(draft.read_bytes())
            report.write_text(json.dumps(proof) + "\nPromotion PASS\n")
            with self.subTest(case=case), self.assertRaisesRegex(ValueError, "observations"):
                self.apply()
        self.prepare.assert_not_called()

    def test_concurrent_operator(self):
        (self.root / "deploy.lock").mkdir()
        with self.assertRaises(FileExistsError):
            self.apply()
        self.prepare.assert_not_called()

    def test_disabled_or_unavailable_capability(self):
        self.plan.side_effect = ValueError("disabled")
        with self.assertRaisesRegex(ValueError, "disabled"):
            self.apply()
        self.run.assert_not_called()
        self.prepare.assert_not_called()

    def test_binding_changed_during_backup(self):
        plan = self.plan.return_value
        self.plan.side_effect = [plan, plan, dict(plan, trigger="manual")]
        with self.assertRaisesRegex(ValueError, "Stale approval"):
            self.apply()
        self.backup.assert_called_once()
        self.health.assert_not_called()
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_master_changed_before_rollout(self):
        self.tip.side_effect = [self.revision, "new"]
        with self.assertRaisesRegex(ValueError, "Stale"):
            self.apply()
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))
        self.assertFalse((self.root / "deploy.lock").exists())
        self.assertEqual(self.receipt()["status"], "failed")

    def test_failed_backup_prevents_rollout(self):
        self.backup.side_effect = RuntimeError("backup")
        with self.assertRaisesRegex(RuntimeError, "backup"):
            self.apply()
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_unconfirmed_recovery_cleanup_blocks_rollout(self):
        self.backup.side_effect = deploy.recovery.store.RecoveryError("Cleanup unconfirmed")
        with self.assertRaisesRegex(ValueError, "Cleanup unconfirmed"):
            self.apply()
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertNotIn("backup", self.receipt())
        self.health.assert_not_called()
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_inconsistent_installed_image_prevents_rollout(self):
        config = dict(Labels={}, Entrypoint=deploy.recovery.COMPOSE_ENTRYPOINT)
        previous = dict(Id="app", Image="sha256:" + "a" * 64, Config=config)
        inspected = dict(Id="sha256:" + "b" * 64, Config=config)
        with patch.object(deploy, "local_state", return_value=("db", previous)), \
                patch.object(deploy.recovery.pg, "docker", side_effect=["{}", json.dumps([inspected])]) as docker, \
                patch.object(deploy.recovery, "installed", return_value="catalog"), \
                patch.object(deploy.recovery, "candidate", return_value="catalog"), \
                patch.object(deploy.recovery, "check_package"), patch.object(deploy.recovery, "storage"), \
                patch.object(deploy.recovery, "capture") as capture, \
                patch.object(deploy, "backup", wraps=self.original_backup):
            with self.assertRaisesRegex(ValueError, "Inconsistent installed image"):
                self.apply()
        docker.assert_called_with("image", "inspect", previous["Image"])
        capture.assert_not_called()
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_unknown_candidate_storage_prevents_rollout(self):
        config = {"services": {"app": {}, "db": {}, "extra": {}}}
        with patch.object(deploy.recovery.pg, "docker", return_value=json.dumps(config)), \
                patch.object(deploy.recovery, "installed", return_value=None), \
                patch.object(deploy, "backup", wraps=self.original_backup):
            with self.assertRaisesRegex(ValueError, "candidate sources"):
                self.apply()
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_unknown_first_start_volume_prevents_rollout(self):
        name = deploy.recovery.CATALOG_VOLUME
        volume = dict(Name=name, Driver="local", Options={"type": "other"})
        with patch.object(deploy.recovery.pg, "docker", side_effect=["{}", name, json.dumps([volume])]), \
                patch.object(deploy.recovery, "installed", return_value=None), \
                patch.object(deploy.recovery, "candidate", return_value=name), \
                patch.object(deploy.recovery, "check_package"), \
                patch.object(deploy.recovery.pg, "schema") as schema, \
                patch.object(deploy, "backup", wraps=self.original_backup):
            with self.assertRaisesRegex(ValueError, "local application volume"):
                self.apply()
        schema.assert_not_called()
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_unsupported_packaged_sources_prevent_rollout(self):
        config = {"services": {"app": {}, "db": {}}}
        with patch.object(deploy.recovery.pg, "docker", return_value=json.dumps(config)), \
                patch.object(deploy.recovery, "installed", return_value=None), \
                patch.object(deploy.recovery, "candidate") as candidate, \
                patch.object(deploy.recovery, "check_package", side_effect=ValueError("unsupported")) as package, \
                patch.object(deploy, "backup", wraps=self.original_backup):
            with self.assertRaisesRegex(ValueError, "unsupported"):
                self.apply()
        candidate.assert_called_once_with(config, "image")
        package.assert_called_once_with(self.prepare.call_args.args[0] / "package.tar")
        self.assertEqual(self.receipt()["status"], "failed")
        self.assertTrue(all(call.args[0] == "git" for call in self.run.call_args_list))

    def test_unhealthy_app(self):
        self.health.side_effect = ValueError("unhealthy")
        with self.assertRaisesRegex(ValueError, "unhealthy"):
            self.apply()
        self.assertEqual(self.receipt()["status"], "failed")

    def test_only_app_changes(self):
        self.apply()
        self.health.assert_called_once_with({}, "image", deploy.URL)
        rollout = [call.args for call in self.run.call_args_list if call.args[0] == "docker"]
        self.assertEqual(len(rollout), 1)
        self.assertIn("--no-deps", rollout[0])
        self.assertIn("--no-build", rollout[0])
        self.assertEqual(rollout[0][-1], "app")
        self.assertEqual(self.receipt()["status"], "healthy")
        self.assertEqual(self.receipt()["backup"], "verified-generation")


class ProjectPlanTests(unittest.TestCase):
    def test_adapter_accepts_only_the_declared_local_target_and_checks(self):
        plan = dict(project="iacockpit", default_branch="master", capability="deploy",
                    environment="local", skill="project-deploy", approval="required",
                    trigger="after-merge", checks=["promotion", "database", "image",
                                                   "readiness", "homepage", "functional"])
        with patch.dict(deploy.os.environ, {"IAFLOW_CLI": str(Path.cwd() / "iaflow")}), \
                patch.object(deploy, "run", return_value=json.dumps(plan)) as command:
            self.assertEqual(deploy.deployment_plan(), plan)
            for override in [dict(environment="prod"), dict(skill="other"), dict(checks=["homepage"]),
                             dict(approval="automatic"), dict(default_branch="other")]:
                command.return_value = json.dumps(dict(plan, **override))
                with self.assertRaises(ValueError):
                    deploy.deployment_plan()
