"""Exercise an isolated Jenkins controller and two real inbound agents."""

import base64
import copy
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlencode
import uuid

from ci.jenkins.credentials import COMPOSE, export_credentials
from ci.registry import Registry
from ci.source import Config, JOBS, valid_target


def target_cases():
    target, tip = "refs/heads/topic/release-1.0", "a" * 40
    yield "", "", True
    yield target, tip, True
    for branch in ("a..b", "a//b", "a/.b", "a.lock/b", "a.lock", "a.", "a/", "main"):
        yield "refs/heads/" + branch, tip, False
    yield "", tip, False
    for invalid in ("", "0" * 40, "g" * 40, "a" * 64):
        yield target, invalid, False


class Cluster:
    """Disposable stack shared by integration tests and CI measurements."""

    def __init__(self, timeout=1800, hold=0, mode="metadata"):
        self.project = "ci025-" + uuid.uuid4().hex
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        self.url = f"http://127.0.0.1:{self.port}"
        self.env = dict(os.environ, CI_MODE=mode, CI_PORT=str(self.port), CI_TIMEOUT=str(timeout), CI_HOLD=str(hold))
        self.command = ["docker", "compose", "-p", self.project, "-f", str(COMPOSE)]

    def compose(self, *args):
        return subprocess.check_output(
            [*self.command, *args], env=self.env, encoding="utf-8", timeout=600
        ).strip()

    def __enter__(self):
        for kind in ("container", "network", "volume"):
            options = ["-a"] if kind == "container" else []
            args = ["docker", kind, "ls", "-q", *options, "--filter", "name=" + self.project]
            if subprocess.check_output(args, timeout=20):
                raise ValueError("Test project already exists")
        if subprocess.check_output(["docker", "image", "ls", "-q", self.project + "-controller"], timeout=20):
            raise ValueError("Test image already exists")
        self.directory = tempfile.TemporaryDirectory()
        self.home = Path(self.directory.name) / "credentials"
        try:
            self.compose("up", "-d", "--build")
            export_credentials(self.home, self.command, self.env)
            self.wait_ready()
            return self
        except BaseException:
            self.close()
            raise

    def close(self):
        try:
            self.compose("down", "--volumes", "--rmi", "local")
        finally:
            self.directory.cleanup()

    def __exit__(self, *exc):
        self.close()

    def request(self, path, fields=None, authenticated=True):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {}
        if authenticated:
            token = (self.home / "adapter.token").read_bytes()
            headers["Authorization"] = "Basic " + base64.b64encode(b"adapter:" + token).decode()
        try:
            if fields is None:
                conn.request("GET", path, headers=headers)
            else:
                headers["Content-Type"] = "application/x-www-form-urlencoded"
                conn.request("POST", path, urlencode(fields), headers)
            response = conn.getresponse()
            return response.status, response.getheader("Location"), response.read().decode()
        finally:
            conn.close()

    def get(self, path):
        status, _, text = self.request(path)
        if status != 200:
            raise ConnectionError(f"Unexpected Jenkins response {status} for {path}")
        return json.loads(text)

    def submit(self, job, fields):
        status, location, _ = self.request(f"/job/{job}/buildWithParameters", fields)
        if status != 201 or not location:
            raise ConnectionError(f"Unexpected admission response {status}")
        return location

    def wait_ready(self):
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                nodes = self.get("/computer/api/json")["computer"]
                online = {n["displayName"]: n["numExecutors"] for n in nodes if not n["offline"]}
                if online == {"Built-In Node": 0, "agent1": 1, "agent2": 1}:
                    return
            except (OSError, http.client.HTTPException):
                pass
            time.sleep(1)
        raise TimeoutError("Expected two online agents and a controller without executors")


class ClusterTests(unittest.TestCase):
    def assert_isolated(self, project, nodes, port):
        self.assertEqual(set(nodes), {"controller", "agent1", "agent2"})
        for service, node in nodes.items():
            controller = service == "controller"
            index = service[-1]
            networks = ["lane1", "lane2", "ui"] if controller else ["lane" + index]
            self.assertEqual(set(node["NetworkSettings"]["Networks"]), {project + "_" + n for n in networks})
            config = node["HostConfig"]
            self.assertFalse(config["Privileged"])
            bindings = {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": str(port)}]}
            self.assertEqual(config["PortBindings"] or {}, bindings if controller else {})
            expected = (
                {"state": ("/var/jenkins_home", True), "key1": ("/opt/key1", True), "key2": ("/opt/key2", True)}
                if controller else {
                    "mail" + index: ("/home/jenkins/mail", True),
                    "work" + index: ("/home/jenkins/agent", True),
                    "cache" + index: ("/home/jenkins/.jenkins", True),
                    "key" + index: ("/run/connection", False),
                }
            )
            mounts = node["Mounts"]
            self.assertEqual(len(mounts), len(expected))
            for mount in mounts:
                self.assertEqual(mount["Type"], "volume")
            self.assertEqual(
                {m["Name"]: (m["Destination"], m["RW"]) for m in mounts},
                {project + "_" + name: details for name, details in expected.items()},
            )

    def check_graph(self, cluster):
        ids = cluster.compose("ps", "-q").splitlines()
        info = json.loads(subprocess.check_output(["docker", "inspect", *ids]))
        nodes = {n["Config"]["Labels"]["com.docker.compose.service"]: n for n in info}
        self.assert_isolated(cluster.project, nodes, cluster.port)
        for lane in ["lane1", "lane2"]:
            name = cluster.project + "_" + lane
            net, = json.loads(subprocess.check_output(["docker", "network", "inspect", name]))
            self.assertTrue(net["Internal"])
            self.assertEqual(len(net["Containers"]), 2)

        for defect in ("socket", "shared", "port", "network"):
            with self.subTest(defect=defect), self.assertRaises(AssertionError):
                bad = copy.deepcopy(nodes)
                agent = bad["agent1"]
                if defect == "socket":
                    agent["Mounts"].append({"Type": "bind", "Destination": "/var/run/docker.sock"})
                elif defect == "shared":
                    agent["Mounts"] = bad["agent2"]["Mounts"]
                elif defect == "port":
                    bad["controller"]["HostConfig"]["PortBindings"]["8080/tcp"][0]["HostIp"] = "0.0.0.0"
                else:
                    agent["NetworkSettings"]["Networks"] = bad["agent2"]["NetworkSettings"]["Networks"]
                self.assert_isolated(cluster.project, bad, cluster.port)

    def result(self, cluster, number, job="main"):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            status, _, data = cluster.request(f"/job/{job}/{number}/api/json")
            if status == 200 and (result := json.loads(data)["result"]):
                return result, cluster.request(f"/job/{job}/{number}/consoleText")[2]
            time.sleep(0.5)
        self.fail(f"Build {number} did not finish")

    def test_job_configuration_restart(self):
        from ci.test_build import create_broker, serving

        with Cluster() as cluster:
            root = cluster.home.parent
            context = root / "jenkins"
            shutil.copytree(COMPOSE.parent / "jenkins", context)
            override = root / "override.json"
            override.write_text(json.dumps({"services": {"controller": {"build": str(context)}}}))
            cluster.command.extend(["-f", str(override)])
            broker = create_broker(cluster)
            registry = broker.registry
            main, review = registry.config.refs
            jobs = {main: "j", review: "j" * 65}

            def rebuild():
                (context / "jobs.json").write_text(json.dumps({"iacockpit": jobs}))
                cluster.compose("up", "-d", "--build", "--force-recreate")
                cluster.wait_ready()

            before = registry.config.state.read_bytes()
            for name in ("j" * 65, "", "a.b"):
                jobs[review] = name
                with patch.dict(JOBS, {"iacockpit": jobs}), self.assertRaisesRegex(ValueError, "Invalid job name"):
                    Config.read(cluster.home / "monitor.json")
                rebuild()
                self.assertTrue("Invalid job name" in cluster.compose("logs", "controller"))
                self.assertEqual({job["name"] for job in cluster.get("/api/json")["jobs"]},
                                 {"master", "main", "review"})
                for existing in ("master", "main", "review"):
                    self.assertTrue(cluster.get(f"/job/{existing}/api/json")["buildable"])
                self.assertFalse(cluster.get("/queue/api/json")["items"])
                self.assertEqual(registry.config.state.read_bytes(), before)

            jobs[review] = "j" * 64
            with patch.dict(JOBS, {"iacockpit": jobs}):
                rebuild()
                registry = Registry(Config.read(cluster.home / "monitor.json"))
                self.assertFalse(cluster.get("/job/main/api/json")["buildable"])
                registry.admit(main, "a" * 40)
                self.assertEqual(self.result(cluster, 1, jobs[main])[0], "SUCCESS")
                registry.reconcile()
                cluster.env["CI_MODE"] = "build"
                rebuild()
                broker.registry = Registry(Config.read(cluster.home / "monitor.json"))
                self.assertEqual(self.result(cluster, 1, jobs[main])[0], "SUCCESS")
                with serving(broker):
                    # A missing synthetic commit must produce a broker reply, not a timeout.
                    broker.registry.admit(review, "b" * 40)
                    result, log = self.result(cluster, 1, jobs[review])
                    self.assertEqual(result, "FAILURE")
                    self.assertIn("quick BLOCKED", log)
                    self.assertNotIn("Running java", log)

    def test_target_admission_before_allocation(self):
        from ci.test_build import create_broker, serving

        ref, sha = "refs/heads/main", "b" * 40
        for mode in ("metadata", "build"):
            with Cluster(mode=mode) as cluster, serving(create_broker(cluster)):
                for number, (target, tip, expected) in enumerate(target_cases(), 1):
                    with self.subTest(mode=mode, target=target, tip=tip):
                        self.assertEqual(valid_target(ref, sha, target, tip), expected)
                        cluster.submit("main", dict(VERSION="1", REPOSITORY="iacockpit", REF=ref, SHA=sha,
                                                    ATTEMPT=uuid.uuid4().hex, PARENT="", TARGET_REF=target,
                                                    TARGET_SHA=tip))
                        result, log = self.result(cluster, number)
                        if not expected:
                            self.assertEqual(result, "FAILURE", log)
                            self.assertIn("Invalid admission", log)
                            self.assertNotIn("[Pipeline] node", log)
                        elif mode == "metadata":
                            self.assertEqual(result, "SUCCESS", log)
                            self.assertIn("Accepted " + sha, log)
                        else:
                            # The broker has no admission for this synthetic attempt.
                            self.assertEqual(result, "FAILURE", log)
                            self.assertIn("quick BLOCKED", log)

    def test_real_cluster(self):
        with Cluster() as cluster:
            self.check_graph(cluster)
            self.assertIn(cluster.request("/api/json", authenticated=False)[0], (401, 403))
            self.assertEqual(cluster.request("/script")[0], 403)
            self.assertEqual(cluster.request("/job/main/config.xml")[0], 403)
            fields = dict(VERSION="1", REPOSITORY="iacockpit", REF="refs/heads/main",
                          SHA="b" * 40, ATTEMPT=uuid.uuid4().hex, PARENT="")
            cluster.submit("main", fields)
            result, log = self.result(cluster, 1)
            self.assertEqual(result, "SUCCESS", log)
            self.assertIn("Accepted " + fields["SHA"], log)
            self.assertTrue(cluster.get("/job/main/1/api/json")["description"].startswith("METADATA ONLY"))

            queued = dict(fields, REF="refs/heads/review", ATTEMPT=uuid.uuid4().hex)
            status, _, _ = cluster.request("/job/review/buildWithParameters?delay=300sec", queued)
            self.assertEqual(status, 201)
            self.assertIn(queued["ATTEMPT"], json.dumps(cluster.get("/queue/api/json")))
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            self.assertIn(queued["ATTEMPT"], json.dumps(cluster.get("/queue/api/json")))
            self.assertEqual(self.result(cluster, 1)[0], "SUCCESS")
            invalid = dict(VERSION="2", REPOSITORY="other", REF="refs/heads/review",
                           SHA="x" * 40, ATTEMPT="../path", PARENT=fields["ATTEMPT"])
            for index, (key, value) in enumerate(invalid.items(), 2):
                with self.subTest(field=key):
                    cluster.submit("main", {**fields, key: value})
                    result, log = self.result(cluster, index)
                    self.assertEqual(result, "FAILURE", log)
                    self.assertIn("Invalid admission", log)
                    self.assertNotIn("[Pipeline] node", log)


if __name__ == "__main__":
    unittest.main()
