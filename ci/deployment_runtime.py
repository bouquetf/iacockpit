"""Run a verified package on an isolated Docker bridge outside the CI cluster."""

from functools import cache
import hashlib
from http.client import HTTPConnection, HTTPException
import io
from ipaddress import IPv4Network
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
import time

from . import evidence
from .promotion import check
from .runner.prepare import DATABASE
from .runner.probe import LIMITS, NETWORK, POSTGRES, RELEASE
from .source import valid_sha

PROXY = "node:22.20.0-slim@sha256:b21fe589dfbe5cc39365d0544b9be3f1f33f55f3c86c87a76ff65a02f8f5848e"
OWNER = "org.jaalon.iacockpit.test"
ROLES = ("proxy", "app", "db", "front", "private")


def run_docker(*args, data=None, timeout=60, env=None):
    # Keep CLI diagnostics and command arguments out of the service logs.
    try:
        output = subprocess.check_output(["docker", *args], input=data, timeout=timeout, env=env,
                                         stderr=subprocess.DEVNULL)
        return output.decode().strip()
    except (OSError, subprocess.SubprocessError, UnicodeDecodeError):
        raise RuntimeError("Docker command failed") from None


@cache
def local_host():
    # Pin the local endpoint for this process even when the CLI context changes.
    host = os.environ.get("DOCKER_HOST") or run_docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
    check(host.startswith("unix:///") or host.startswith("npipe:////./pipe/"))
    return host


def docker(*args, **kwargs):
    # Resolve the selected endpoint before isolating the CLI. Even with --host,
    # Docker injects proxies from config.json into newly created containers.
    host = local_host()
    with tempfile.TemporaryDirectory() as directory:
        env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "TEMP", "TMP") if key in os.environ}
        env["DOCKER_CONFIG"] = directory
        return run_docker("--host", host, *args, env=env, **kwargs)


def request(url, path, limit=1024 * 1024, types=()):
    match = re.fullmatch(r"http://127\.0\.0\.1:([1-9][0-9]{0,4})", url)
    check(match and int(match[1]) <= 65535)
    connection = HTTPConnection("127.0.0.1", int(match[1]), timeout=3)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        check(response.status == 200)
        check(not types or response.headers.get_content_type() in types)
        data = response.read(limit + 1)
        check(len(data) <= limit)
        return data
    except HTTPException as error:
        raise ValueError("Invalid response") from error
    finally:
        connection.close()


class Runtime:
    readiness_seconds = 60

    def __init__(self, config):
        settings = evidence.read_json(config.state.parent / "test-runtime.json")
        check(set(settings) <= {"image", "pool"} and re.fullmatch("sha256:[a-f0-9]{64}", settings["image"]))
        self.pool = None
        if "pool" in settings:
            self.pool = IPv4Network(settings["pool"])
            check(self.pool.prefixlen == 16 and self.pool.subnet_of(IPv4Network("10.0.0.0/8")))
        self.image = settings["image"]
        self.prefix = "iacockpit028-" + hashlib.sha256(str(config.state.resolve()).encode()).hexdigest()[:16]

    def name(self, candidate):
        check(re.fullmatch("[0-9a-f]{32}", candidate.attempt))
        return self.prefix + "-" + candidate.attempt

    def start(self, candidate, package):
        name = self.name(candidate)
        check(valid_sha(candidate.tested_sha) and hashlib.sha256(package).hexdigest() == candidate.package_sha256)
        try:
            evidence.check_package(io.BytesIO(package))
        except tarfile.TarError as error:
            raise ValueError("Invalid package") from error
        labels = ("--label", OWNER + "=" + name, "--label", OWNER + ".package=" + candidate.package_sha256)

        def network(role, offset, *options):
            subnet = []
            if self.pool:
                index = int(candidate.attempt[:4], 16) % 2048
                subnet = ["--subnet", str(self.pool.network_address + 32 * index + offset) + "/28"]
            return docker("network", "create", *options, *subnet, *labels, name + "-" + role)

        private = network("private", 0, *NETWORK)
        front = network("front", 16)

        def create(role, network, *args):
            return docker("create", "--pull=never", "--network", network, *labels,
                          "--name", name + "-" + role, *args)

        db = create("db", private, *POSTGRES, DATABASE)
        docker("start", db)
        app = create("app", private, *RELEASE, "--network-alias=app", "-e", "QUARKUS_HTTP_HOST=0.0.0.0",
                     "-e", "QUARKUS_DATASOURCE_JDBC_URL=jdbc:postgresql://db:5432/iacockpit",
                     "-e", "IACOCKPIT_TEST_ATTEMPT=" + candidate.attempt,
                     "-e", "IACOCKPIT_TEST_REVISION=" + candidate.tested_sha,
                     "-e", "IACOCKPIT_TEST_PACKAGE=" + candidate.package_sha256,
                     self.image, "sh", "-ec", "until test -f /tmp/ready; do sleep 1; done; "
                     "exec java -jar /tmp/quarkus-app/quarkus-run.jar")
        docker("start", app)
        docker("exec", "-i", app, "sh", "-ec",
               'cat >/tmp/package.tar; echo "$1  /tmp/package.tar" | sha256sum -c -; '
               'mkdir /tmp/home; tar -xf /tmp/package.tar -C /tmp', "release", candidate.package_sha256, data=package)
        docker("exec", db, "sh", "-ec", "until pg_isready -h 127.0.0.1 -U iacockpit; do sleep 1; done")
        docker("exec", app, "touch", "/tmp/ready")
        proxy = create("proxy", front, *LIMITS, "--user=1000:1000", "--memory=128m", "--pids-limit=32",
                       "--cpus=1", "-p", "127.0.0.1::8080", PROXY, "sleep", "infinity")
        docker("network", "connect", private, proxy)
        docker("start", proxy)
        endpoint = docker("port", proxy, "8080/tcp")
        check(re.fullmatch(r"127\.0\.0\.1:[1-9][0-9]{0,4}", endpoint))
        script = Path(__file__).with_name("test_proxy.cjs").read_text(encoding="utf-8")
        docker("exec", "-d", proxy, "node", "-e", script, endpoint.split(":")[1])
        return "http://" + endpoint

    def health(self, candidate, url):
        deadline = time.monotonic() + self.readiness_seconds
        while time.monotonic() < deadline:
            try:
                if json.loads(request(url, "/q/health/ready", 65536)).get("status") == "UP":
                    return True
            except (OSError, ValueError, AttributeError, RecursionError):
                pass
            time.sleep(1)
        return False

    def version(self, candidate, url):
        digest = docker("exec", self.name(candidate) + "-app", "sha256sum", "/tmp/package.tar")
        banner = (f"<strong>TEST</strong> · Attempt {candidate.attempt} · SHA {candidate.tested_sha} "
                  f"· Package {candidate.package_sha256}</div>")
        return digest == candidate.package_sha256 + "  /tmp/package.tar" and banner.encode() in request(url, "/")

    def smoke(self, candidate, url):
        page = request(url, "/", types=("text/html",))
        scripts = re.findall(rb'<script\b[^>]*\bsrc="(/assets/[\w.-]+\.js)"', page)
        styles = re.findall(rb'<link\b[^>]*\bhref="(/assets/[\w.-]+\.css)"', page)
        return bool(b'id="root"' in page and scripts and styles and len(scripts + styles) <= 16
                    and all(request(url, path.decode(), 8 * 1024 * 1024, ("application/javascript", "text/javascript"))
                            for path in scripts)
                    and all(request(url, path.decode(), 8 * 1024 * 1024, ("text/css",)) for path in styles)
                    and request(url, "/api/v1/projects").strip() == b"[]")

    def remove(self, candidate):
        name = self.name(candidate)
        for role in ROLES:
            network = role in ("private", "front")
            kind = "network" if network else "container"
            args = [] if network else ["-a"]
            ids = docker(kind, "ls", *args, "--no-trunc", "-q", "--filter", "label=" + OWNER + "=" + name)
            for identifier in ids.splitlines():
                check(re.fullmatch("[a-f0-9]{64}", identifier))
                item, = json.loads(docker(kind, "inspect", identifier))
                labels = item["Labels"] if network else item["Config"]["Labels"]
                if item["Name"].lstrip("/") == name + "-" + role:
                    check(labels[OWNER] == name and labels[OWNER + ".package"] == candidate.package_sha256)
                    docker(kind, "rm", *([] if network else ["-f"]), identifier)
