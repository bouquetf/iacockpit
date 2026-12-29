"""Exercise deployment boundaries offline. Run this module directly for the local Docker proxy check."""

from contextlib import redirect_stderr
from dataclasses import replace
import hashlib
from http.client import HTTPConnection
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Thread
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from . import dashboard, deployment, service, test_deployment
from .deployment_runtime import DATABASE, PROXY, Runtime, docker, local_host, request
from .runner.probe import LIMITS, POSTGRES, RELEASE


MARKER = "SYNTHETIC_028_STDERR"


def proxy_config(directory):
    settings = {"proxies": {"default": {"httpProxy": "http://synthetic.invalid:8080"}}}
    (Path(directory) / "config.json").write_text(json.dumps(settings), encoding="utf-8")


def exercise_docker_output():
    """Run inside a separate service process so inherited OS handles are observable."""
    fixture = test_deployment.DeploymentTests()
    fixture.setUp()
    check_output = subprocess.check_output

    def substitute(command, **kwargs):
        if command[0] != "docker":
            return check_output(command, **kwargs)
        context = command[1] == "context"
        result = "unix:///var/run/docker.sock" if context else "ready"
        child = f"import sys, time; print('{MARKER}', file=sys.stderr, flush=True); print('{result}', flush=True)"
        if fault == ("context" if context else "command"):
            child += "; sys.exit(1)"
        elif fault == "timeout" and not context:
            child += "; time.sleep(10)"
        return check_output([sys.executable, "-B", "-c", child], **kwargs)

    try:
        fixture.create(target=False)
        fixture.runtime.version.side_effect = lambda *_: docker("version", timeout=1) == "ready"
        for fault in (None, "command", "context", "timeout"):
            fixture.queue()
            local_host.cache_clear()
            with patch.dict("os.environ", DOCKER_HOST=""), patch("subprocess.check_output", substitute):
                code = service.deploy_pending(fixture.registry, fixture.runtime)
            fixture.assertEqual(code, int(bool(fault)))
            history = deployment.history(fixture.registry)
            report = dashboard.render(fixture.registry, "/attempt/" + fixture.row["id"])
            fixture.assertNotIn(MARKER, str(history) + report)
            if fault is None:
                healthy, = history
                fixture.assertEqual(healthy["status"], "ACTIVE")
                fixture.qualify(fixture.row["ref"], fixture.row["sha"], fixture.row["id"], number=43)
            else:
                current, failed = history
                fixture.assertEqual(current, healthy)
                fixture.assertEqual(failed["attempt"], fixture.row["id"])
                fixture.assertEqual(failed["status"], "FAILED")
                fixture.assertIn("Version check failed", report)
    finally:
        fixture.doCleanups()


class RuntimeTests(unittest.TestCase):
    def test_docker_output_is_private_on_success_failure_and_timeout(self):
        script = "from ci.test_deployment_runtime import exercise_docker_output; exercise_docker_output()"
        result = subprocess.run([sys.executable, "-B", "-c", script], capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(MARKER.encode() in result.stdout + result.stderr, "Docker marker leaked")
        self.assertEqual(result.stderr.count(b"TEST deployment unavailable or rejected"), 3)

    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.config = SimpleNamespace(state=self.home / "admissions.sqlite3")
        self.settings = self.home / "test-runtime.json"
        self.image = "sha256:" + "a" * 64
        self.settings.write_text(json.dumps(dict(image=self.image)))
        self.runtime = Runtime(self.config)
        self.candidate = deployment.Candidate("f" * 32, "refs/heads/main", "a" * 40, "b" * 40,
                                              "c" * 64, "d" * 64, "combined", "e" * 64)

    def test_requires_pinned_local_image_and_dedicated_private_pool(self):
        for config in (dict(image="runner:latest"), dict(image=self.image, pool="8.8.0.0/16"),
                       dict(image=self.image, pool="10.0.0.0/8"), dict(image=self.image, port=8080)):
            self.settings.write_text(json.dumps(config))
            with self.assertRaises(ValueError):
                Runtime(self.config)

    def test_refuses_remote_docker_hosts(self):
        for endpoint in ("tcp://example.org:2376", "ssh://example.org", "npipe:////server/pipe/docker_engine"):
            with patch.dict("os.environ", DOCKER_HOST=endpoint), self.assertRaises(ValueError):
                local_host.__wrapped__()
            with patch.dict(os.environ, DOCKER_HOST=""), \
                    patch("subprocess.check_output", return_value=endpoint.encode()) as inspect, \
                    self.assertRaises(ValueError):
                local_host.__wrapped__()
            self.assertEqual(inspect.call_args.args[0][:3], ["docker", "context", "inspect"])

    def test_engine_commands_ignore_inherited_proxy_config(self):
        proxy_config(self.home)
        endpoint = "unix:///var/run/docker.sock"
        directories = []

        def capture(command, **kwargs):
            self.assertEqual(command[:3], ["docker", "--host", endpoint])
            if command[3] == "compose":
                self.assertEqual(kwargs["env"]["COMPOSE_DISABLE_ENV_FILE"], "1")
                self.assertNotIn("COMPOSE_FILE", kwargs["env"])
            config = Path(kwargs.get("env", os.environ)["DOCKER_CONFIG"])
            self.assertNotEqual(config, self.home)
            self.assertNotIn("DOCKER_CONTEXT", kwargs["env"])
            self.assertEqual(list(config.iterdir()), [])
            directories.append(config)
            return b"created"

        local_host.cache_clear()
        self.addCleanup(local_host.cache_clear)
        with patch.dict(os.environ, DOCKER_CONFIG=str(self.home), DOCKER_HOST=endpoint,
                        DOCKER_CONTEXT="synthetic", COMPOSE_FILE="untrusted.yml"), \
                patch("subprocess.check_output", side_effect=capture):
            self.assertEqual(docker("create", "--pull=never", PROXY), "created")
            self.assertEqual(docker("compose", "version"), "created")
            self.assertEqual(os.environ["DOCKER_CONFIG"], str(self.home))
        self.assertFalse(any(directory.exists() for directory in directories))

    @patch("ci.deployment_runtime.docker")
    def test_invalid_archive_or_attempt_never_creates_resources(self, docker):
        payload = b"invalid"
        for candidate in (self.candidate, replace(self.candidate, attempt="--help"),
                          replace(self.candidate, package_sha256=hashlib.sha256(payload).hexdigest())):
            with self.assertRaises(ValueError):
                self.runtime.start(candidate, payload)
        docker.assert_not_called()

    @patch("ci.deployment_runtime.docker")
    def test_compose_groups_services_by_attempt(self, docker):
        self.settings.write_text(json.dumps(dict(image=self.image, pool="10.42.0.0/16")))
        runtime = Runtime(self.config)
        name = runtime.name(self.candidate)
        self.assertNotEqual(name, runtime.name(replace(self.candidate, attempt="0" * 32)))
        docker.side_effect = ["", "", RuntimeError("Stop after rendering")]
        with self.assertRaisesRegex(RuntimeError, "Stop after rendering"):
            runtime.create_project(self.candidate)
        self.assertEqual(docker.call_args.args, ("compose", "-p", name, "-f", "-", "create",
                                                  "--no-build", "--pull", "never", "--no-recreate"))
        project = json.loads(docker.call_args.kwargs["data"])
        services = project["services"]
        self.assertEqual(set(services), {"app", "db", "proxy"})
        for role, service in services.items():
            self.assertEqual(service["container_name"], name + "-" + role)
            self.assertEqual(service["labels"]["org.jaalon.iacockpit.test"], name)
            self.assertTrue(service["read_only"])
            self.assertEqual(service["pull_policy"], "never")
            if role != "proxy":
                self.assertEqual(service["networks"], ["private"])
                self.assertNotIn("ports", service)
        self.assertEqual(services["proxy"]["ports"], ["127.0.0.1::8080"])
        self.assertEqual(services["proxy"]["networks"], ["front", "private"])
        networks = project["networks"]
        self.assertTrue(networks["private"]["internal"])
        self.assertEqual(networks["private"]["ipam"]["config"], [{"subnet": "10.42.255.224/28"}])
        self.assertEqual(networks["front"]["ipam"]["config"], [{"subnet": "10.42.255.240/28"}])

    @patch("ci.deployment_runtime.docker")
    def test_existing_resources_prevent_compose_create(self, docker):
        for responses in (["existing"], ["", "existing"]):
            docker.reset_mock()
            docker.side_effect = responses
            with self.assertRaises(ValueError):
                self.runtime.create_project(self.candidate)
            self.assertTrue(all(call.args[1] == "ls" for call in docker.call_args_list))

    @patch("ci.deployment_runtime.HTTPConnection")
    def test_probes_refuse_external_targets_and_redirects(self, connection):
        for url in ("http://example.org", "http://127.0.0.1:8000@elsewhere", "http://127.0.0.1:65536"):
            with self.assertRaises(ValueError):
                request(url, "/")
        connection.assert_not_called()
        connection.return_value.getresponse.return_value.status = 302
        with self.assertRaises(ValueError):
            request("http://127.0.0.1:8081", "/")
        connection.assert_called_once()

    @patch("ci.deployment_runtime.docker")
    def test_cleanup_rejects_mismatched_labels(self, docker):
        name = self.runtime.name(self.candidate)
        docker.side_effect = ["b" * 64, json.dumps([dict(Name="/" + name + "-proxy",
                                                          Config=dict(Labels={}))])]
        with self.assertRaises(KeyError):
            self.runtime.remove(self.candidate)
        self.assertEqual(docker.call_count, 2)

    @patch("ci.dashboard.deployment.history", return_value=[])
    def test_dashboard_never_logs_raw_requests(self, history):
        registry = Mock(config=self.config)
        marker = "deadbeef" * 4
        registry.history.return_value = [dict(id=marker, ref="main", sha="a" * 40, status="finished")]
        with dashboard.server_for(registry, 0) as server, redirect_stderr(io.StringIO()) as logs:
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                target = "/attempt/" + marker
                for path, headers, status in ((target, {}, 200), (target, {"Host": marker}, 403),
                                              ("/?token=" + marker, {}, 404)):
                    client = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
                    try:
                        client.request("GET", path, headers=headers)
                        response = client.getresponse()
                        self.assertEqual(response.status, status)
                        response.read()
                    finally:
                        client.close()
            finally:
                server.shutdown()
                worker.join()
        self.assertNotIn(marker, logs.getvalue())

    @patch("ci.dashboard.deployment.history")
    def test_dashboard_escapes_history_and_links_only_active_loopback_urls(self, history):
        history.return_value = []
        registry = Mock(config=self.config)
        registry.history.return_value = []
        self.assertIn("No attempts yet", dashboard.render(registry, "/"))
        attempt = self.candidate.attempt
        registry.history.return_value = [dict(id=attempt, ref="<main>", sha="a" * 40, status="finished")]
        item = dict(attempt=attempt, tested_sha="b" * 40, package_sha256="d" * 64, phase="combined",
                    status="PENDING", reason=None, url="http://127.0.0.1:8081")
        history.return_value = [item]
        for status in ("PENDING", "STARTING", "FAILED", "RETIRED"):
            item.update(status=status, reason="<script>")
            html = dashboard.render(registry, "/")
            self.assertIn(status, html)
            self.assertIn("&lt;main&gt;", html)
            self.assertNotIn("<script>", html)
            self.assertNotIn("Open TEST", html)
        item.update(status="ACTIVE", reason=None)
        html = dashboard.render(registry, "/attempt/" + attempt)
        self.assertIn("Open TEST", html)
        self.assertIn("Reports unavailable or inconsistent", html)
        item.update(url="https://elsewhere")
        self.assertNotIn("Open TEST", dashboard.render(registry, "/"))
        self.assertIsNone(dashboard.render(registry, "/attempt/../"))


def check_local_proxy():
    """Create stopped witnesses only, using the default local socket and preloaded images."""
    host = local_host()
    image = docker("image", "inspect", "--format", "{{.Id}}", "iacockpit027-runner:workflow-9257246")
    if not re.fullmatch("sha256:[a-f0-9]{64}", image):
        raise ValueError("Invalid runner image")
    database = [arg for arg in POSTGRES if arg != "--network-alias=db"]
    roles = {"control": (*LIMITS, PROXY), "app": (*RELEASE, image),
             "db": (*database, DATABASE), "proxy": (*LIMITS, PROXY)}
    inherited = {}
    for role, options in roles.items():
        args = ("create", "--pull=never", "--network=none", *options, "true")
        if role == "control":
            identifier = subprocess.check_output(["docker", "--host", host, *args], timeout=60,
                                                 stderr=subprocess.DEVNULL).decode().strip()
        else:
            identifier = docker(*args)
        if not re.fullmatch("[a-f0-9]{64}", identifier):
            raise ValueError("Invalid container ID")
        try:
            template = '{{.State.Status}} {{.HostConfig.NetworkMode}} ' \
                       '{{range .Config.Env}}{{println (index (split . "=") 0)}}{{end}}'
            status, network, *names = docker("inspect", "--format", template, identifier).split()
            if (status, network) != ("created", "none"):
                raise ValueError("Unexpected container state")
            inherited[role] = sorted(set(names) & {"HTTP_PROXY", "http_proxy"})
        finally:
            if docker("rm", "-v", identifier) != identifier:
                raise RuntimeError("Witness removal failed")
        print(role, status, network, inherited[role], "removed", flush=True)
    if inherited != {"control": ["HTTP_PROXY", "http_proxy"], "app": [], "db": [], "proxy": []}:
        raise AssertionError("Unexpected proxy inheritance")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        proxy_config(directory)
        env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "TEMP", "TMP") if key in os.environ}
        with patch.dict(os.environ, env, DOCKER_CONFIG=directory, clear=True):
            check_local_proxy()
