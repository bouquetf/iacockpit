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
        if args[0] == "compose":
            # Docker Desktop locates system plugins through these Windows paths.
            for key in ("ProgramData", "ProgramFiles"):
                if key in os.environ:
                    env[key] = os.environ[key]
            env["COMPOSE_DISABLE_ENV_FILE"] = "1"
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

    def project(self, candidate):
        name = self.name(candidate)
        labels = {OWNER: name, OWNER + ".package": candidate.package_sha256}
        networks = {
            "private": {"internal": True, "driver_opts": {"com.docker.network.bridge.gateway_mode_ipv4": "isolated"}},
            "front": {},
        }
        for index, (role, network) in enumerate(networks.items()):
            network.update(name=name + "-" + role, labels=labels)
            if self.pool:
                offset = 32 * (int(candidate.attempt[:4], 16) % 2048) + 16 * index
                network["ipam"] = {"config": [{"subnet": str(self.pool.network_address + offset) + "/28"}]}

        def service(role, image, user, cpus, memory, pids, **options):
            return dict(container_name=name + "-" + role, image=image, labels=labels, pull_policy="never",
                        read_only=True, cap_drop=["ALL"], security_opt=["no-new-privileges"],
                        dns=["127.0.0.1"], logging={"driver": "none"}, user=user, cpus=cpus,
                        mem_limit=memory, pids_limit=pids, **options)

        db = service("db", DATABASE, "999:999", 1, "1g", 100, networks=["private"],
                     tmpfs=["/var/lib/postgresql/data:uid=999,gid=999,mode=700,size=512m",
                            "/var/run/postgresql:uid=999,gid=999,size=4m", "/tmp:size=64m"],
                     environment={"POSTGRES_USER": "iacockpit", "POSTGRES_PASSWORD": "iacockpit"})
        app = service("app", self.image, "1000:1000", 2, "5g", 256, networks=["private"], memswap_limit="5g",
                      tmpfs=["/tmp:rw,exec,nosuid,nodev,size=8g,mode=1777"],
                      environment={"QUARKUS_HTTP_HOST": "0.0.0.0",
                                   "QUARKUS_DATASOURCE_JDBC_URL": "jdbc:postgresql://db:5432/iacockpit",
                                   "IACOCKPIT_TEST_ATTEMPT": candidate.attempt,
                                   "IACOCKPIT_TEST_REVISION": candidate.tested_sha,
                                   "IACOCKPIT_TEST_PACKAGE": candidate.package_sha256},
                      command=["sh", "-ec", "until test -f /tmp/ready; do sleep 1; done; "
                               "exec java -jar /tmp/quarkus-app/quarkus-run.jar"])
        proxy = service("proxy", PROXY, "1000:1000", 1, "128m", 32, networks=["front", "private"],
                        ports=["127.0.0.1::8080"], command=["sleep", "infinity"])
        return {"services": {"db": db, "app": app, "proxy": proxy}, "networks": networks}

    def create_project(self, candidate):
        name = self.name(candidate)
        project = self.project(candidate)
        # Compose can reuse existing networks or containers. Require a fresh attempt.
        check(not docker("container", "ls", "-aq", "--filter", "label=com.docker.compose.project=" + name))
        check(not docker("network", "ls", "-q", "--filter", "name=^" + name + "-(private|front)$"))
        docker("compose", "-p", name, "-f", "-", "create", "--no-build", "--pull", "never", "--no-recreate",
               data=json.dumps(project).encode())
        ids = {}
        for role, service in project["services"].items():
            item, = json.loads(docker("container", "inspect", service["container_name"]))
            labels = item["Config"]["Labels"]
            image = docker("image", "inspect", "--format", "{{.Id}}", service["image"])
            check(item["State"]["Status"] == "created" and item["Image"] == image)
            check(labels["com.docker.compose.project"] == name and labels["com.docker.compose.service"] == role)
            check(service["labels"].items() <= labels.items())
            ids[role] = item["Id"]
        return ids["db"], ids["app"], ids["proxy"]

    def start(self, candidate, package):
        self.name(candidate)
        check(valid_sha(candidate.tested_sha) and hashlib.sha256(package).hexdigest() == candidate.package_sha256)
        try:
            evidence.check_package(io.BytesIO(package))
        except tarfile.TarError as error:
            raise ValueError("Invalid package") from error
        db, app, proxy = self.create_project(candidate)
        docker("start", db)
        docker("start", app)
        docker("exec", "-i", app, "sh", "-ec",
               'cat >/tmp/package.tar; echo "$1  /tmp/package.tar" | sha256sum -c -; '
               'mkdir /tmp/home; tar -xf /tmp/package.tar -C /tmp', "release", candidate.package_sha256, data=package)
        docker("exec", db, "sh", "-ec", "until pg_isready -h 127.0.0.1 -U iacockpit; do sleep 1; done")
        docker("exec", app, "touch", "/tmp/ready")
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
