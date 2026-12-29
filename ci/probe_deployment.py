"""Opt-in Docker checks using a real package and synthetic qualification records."""

import io
from dataclasses import replace
import json
from http.client import HTTPConnection
import subprocess
import tarfile
from threading import Thread
import time
import unittest
import uuid

from . import dashboard, deployment, promotion
from .deployment_runtime import Runtime, docker, local_host, request
from .measure import git
from .test_broker import PromotionFixture


class FaultRuntime(Runtime):
    readiness_seconds = 3

    def health(self, candidate, url):
        if self.fault == "Health":
            docker("stop", self.name(candidate) + "-app")
        else:
            self.readiness_seconds = 60
        return super().health(candidate, url)

    def version(self, candidate, url):
        if self.fault == "Version":
            candidate = replace(candidate, tested_sha="f" * 40)
        return super().version(candidate, url)

    def smoke(self, candidate, url):
        if self.fault == "Smoke":
            create_project(url, "unexpected")
        return super().smoke(candidate, url)


def create_project(url, sentinel):
    client = HTTPConnection("127.0.0.1", int(url.split(":")[-1]), timeout=10)
    try:
        client.request("POST", "/api/v1/projects", json.dumps(dict(name=sentinel)),
                       {"Origin": url, "Content-Type": "application/json", "Idempotency-Key": uuid.uuid4().hex})
        response = client.getresponse()
        if response.status != 201:
            raise AssertionError("Creation failed")
        if not response.getheader("Location", "").startswith(url + "/api/v1/projects/"):
            raise AssertionError("Invalid TEST project location")
    finally:
        client.close()


class DeploymentProbe(PromotionFixture, unittest.TestCase):
    def inventory(self):
        prefix = self.runtime.prefix + "-"
        resources = {}
        for kind, field in (("container", "Names"), ("network", "Name"), ("volume", "Name")):
            options = ["-a"] if kind == "container" else []
            names = docker(kind, "ls", *options, "--filter", "name=" + prefix, "--format", "{{." + field + "}}")
            resources[kind] = sorted(name for name in names.splitlines() if name.startswith(prefix))
        return resources

    def verify_cleanup(self, before):
        after = self.inventory()
        print("Docker inventory after", self.runtime.prefix, after, flush=True)
        self.assertEqual(after, before)

    def package(self, content):
        return self.payload

    def queue(self):
        verdict, details = promotion.decision(self.registry, self.row, self.approved)
        self.assertEqual(verdict, "PASS")
        deployment.enqueue_pass(self.registry, self.row, details)

    def launch(self, sentinel):
        self.queue()
        item = deployment.history(self.registry)[-1]
        candidate = deployment.Candidate.from_record(item)
        self.addCleanup(self.runtime.remove, candidate)
        self.assertTrue(deployment.process(self.registry, self.runtime), deployment.history(self.registry))
        active = deployment.history(self.registry)[-1]
        self.assertEqual(active["status"], "ACTIVE")
        url = active["url"]
        self.assertIn(url, dashboard.render(self.registry, "/attempt/" + candidate.attempt))
        name = self.runtime.name(candidate)
        app, db, proxy = json.loads(docker("inspect", name + "-app", name + "-db", name + "-proxy"))
        for role, container in (("app", app), ("db", db), ("proxy", proxy)):
            labels = container["Config"]["Labels"]
            self.assertEqual(labels["com.docker.compose.project"], name)
            self.assertEqual(labels["com.docker.compose.service"], role)
            variables = {entry.partition("=")[0].lower() for entry in container["Config"]["Env"]}
            self.assertFalse(variables & {"http_proxy", "https_proxy", "all_proxy"})
        private = name + "-private"
        self.assertTrue(json.loads(docker("network", "inspect", private))[0]["Internal"])
        self.assertFalse(proxy["Mounts"])
        for instance in (app, db):
            self.assertEqual(set(instance["NetworkSettings"]["Networks"]), {private})
            self.assertFalse(instance["HostConfig"]["PortBindings"])
            self.assertFalse(instance["Mounts"])
        self.assertIn("/var/lib/postgresql/data", db["HostConfig"]["Tmpfs"])
        self.assertEqual(set(proxy["NetworkSettings"]["Networks"]), {private, name + "-front"})
        self.assertEqual(proxy["NetworkSettings"]["Ports"]["8080/tcp"],
                         [{"HostIp": "127.0.0.1", "HostPort": url.split(":")[-1]}])
        for headers in ({"Host": "invalid.example", "Origin": url}, {"Origin": "http://invalid.example"}, {}):
            client = HTTPConnection("127.0.0.1", int(url.split(":")[-1]), timeout=5)
            try:
                client.request("POST", "/api/v1/projects", b"{}", headers)
                self.assertEqual(client.getresponse().status, 403)
            finally:
                client.close()
        create_project(url, sentinel)
        self.queue()
        self.assertTrue(deployment.process(self.registry, self.runtime))
        self.assertEqual(active, deployment.history(self.registry)[-1])
        print("Verified isolated instance and replay", name, url, candidate.package_sha256, flush=True)
        return candidate, url, sentinel

    def test_isolated_deployments_survive_disposable_controller_stop(self):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w", format=tarfile.GNU_FORMAT) as archive:
            archive.add("build/quarkus-app", arcname="quarkus-app")
        self.payload = stream.getvalue()
        self.create(target=False)
        image = docker("image", "inspect", "--format", "{{.Id}}", "iacockpit027-runner:workflow-9257246")
        (self.home / "test-runtime.json").write_text(json.dumps(dict(image=image, pool="10.238.0.0/16")))
        self.runtime = Runtime(self.registry.config)
        before = self.inventory()
        print("Docker inventory before", self.runtime.prefix, before, flush=True)
        self.assertFalse(any(before.values()))
        self.addCleanup(self.verify_cleanup, before)
        controller = docker("run", "-d", "--pull=never", "--network=none", "--name", self.runtime.prefix + "-jenkins",
                            "--tmpfs=/var/jenkins_home:uid=1000,gid=1000,size=512m", "--memory=1g",
                            "jenkins/jenkins:lts-jdk21")
        self.addCleanup(docker, "rm", "-f", controller)
        self.assertFalse(json.loads(docker("inspect", controller))[0]["Mounts"])
        first = self.launch("synthetic-main")
        ref = "refs/heads/review"
        git(self.repo, "update-ref", ref, self.row["sha"])
        self.qualify(ref, self.row["sha"])
        second = self.launch("synthetic-review")
        self.assertNotEqual(first[1], second[1])
        for _ in range(60):
            logs = subprocess.check_output(["docker", "--host", local_host(), "logs", controller],
                                           stderr=subprocess.STDOUT, timeout=10)
            if b"Jenkins is fully up and running" in logs:
                break
            time.sleep(1)
        else:
            self.fail("Disposable controller unavailable")
        docker("stop", controller)
        for candidate, url, sentinel in (first, second):
            self.assertTrue(self.runtime.health(candidate, url))
            self.assertTrue(self.runtime.version(candidate, url))
            self.assertEqual([item["name"] for item in json.loads(request(url, "/api/v1/projects"))], [sentinel])
            print("Verified after Jenkins stop", candidate.ref, sentinel, flush=True)
        with dashboard.server_for(self.registry, 0) as server:
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                args = [value for candidate, _, sentinel in (first, second)
                        for value in (candidate.attempt, candidate.tested_sha, sentinel)]
                subprocess.run(["node", "ci/probe_dashboard.cjs", f"http://127.0.0.1:{server.server_port}/",
                                *args], check=True, timeout=90)
            finally:
                server.shutdown()
                worker.join()
        self.failures(second)

    def failures(self, active):
        candidate, url, sentinel = active
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=43)
        for fault in ("Health", "Version", "Smoke"):
            self.queue()
            runtime = FaultRuntime(self.registry.config)
            runtime.fault = fault
            rejected = deployment.Candidate.from_record(deployment.history(self.registry)[-1])
            self.addCleanup(runtime.remove, rejected)
            self.assertFalse(deployment.process(self.registry, runtime))
            entry = deployment.history(self.registry)[-1]
            self.assertEqual(entry["reason"], fault + " check failed")
            self.assertEqual(entry["cleanup"], 0)
            self.assertTrue(self.runtime.version(candidate, url))
            print("Verified rejection", fault, flush=True)
        self.queue()
        (self.folder / "package.tar").write_bytes(b"truncated")
        self.assertFalse(deployment.process(self.registry, self.runtime))
        self.assertEqual(deployment.history(self.registry)[-1]["status"], "FAILED")
        self.assertTrue(self.runtime.version(candidate, url))
        self.assertEqual([item["name"] for item in json.loads(request(url, "/api/v1/projects"))], [sentinel])
        print("Verified incomplete package rejection", flush=True)
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=44)
        self.queue()
        self.qualify(self.row["ref"], self.row["sha"], self.row["id"], number=45)
        self.assertFalse(deployment.process(self.registry, self.runtime))
        self.assertEqual(deployment.history(self.registry)[-1]["status"], "FAILED")
        self.assertTrue(self.runtime.version(candidate, url))
        print("Verified superseded attempt rejection", flush=True)


if __name__ == "__main__":
    unittest.main()
