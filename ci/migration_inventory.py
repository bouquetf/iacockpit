"""Read local Compose and Jenkins state without invoking any admission path."""

import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote
import xml.etree.ElementTree as ET

from . import deployment_runtime
from .client import positive_id
from .source import JOBS


JENKINS = Path(__file__).with_name("jenkins")
LEGACY = json.loads((JENKINS / "legacy.json").read_bytes())
PREVIOUS = json.loads((JENKINS / "previous.json").read_bytes())
TARGETS = JOBS["iacockpit"]
PERMANENT = "iacockpit-ci"
SERVICES = {"controller", "agent1", "agent2"}
NETWORKS = {"ui", "lane1", "lane2"}
VOLUMES = {"state", "key1", "key2", "cache1", "cache2", "work1", "work2", "mail1", "mail2"}
LABEL = "com.docker.compose."


class Blocked(ValueError):
    """Only fixed operator-facing messages can reach the console."""


def require(condition, message):
    if not condition:
        raise Blocked(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def script_hash(script):
    return hashlib.sha256(script.replace("\r\n", "\n").encode()).hexdigest()


def expected(mode="build"):
    template = (JENKINS / "Jenkinsfile").read_text(encoding="utf-8")
    return {name: script_hash(template.replace("@REPO@", "iacockpit").replace("@ROLE@", role)
                              .replace("@JOB@", name).replace("@MODE@", mode)
                              .replace("@TIMEOUT@", "1800").replace("@HOLD@", "0"))
            for role, name in TARGETS.items()}


def pipeline(name, xml):
    root = ET.fromstring(xml)
    definition = root.find("definition")
    mode = "unknown"
    actual = None
    if (definition is not None and definition.get("class") == "org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition"
            and definition.findtext("sandbox") == "true"):
        actual = script_hash(definition.findtext("script", ""))
        if actual in LEGACY.get(name, {}):
            mode = "legacy-" + LEGACY[name][actual]["mode"]
        if actual in PREVIOUS.get(name, {}):
            mode = PREVIOUS[name][actual]
        for candidate in ("build", "metadata"):
            if actual == expected(candidate).get(name):
                mode = candidate
    # Jenkins serializes the loaded job again for HTTP, including different XML declaration quotes.
    config = ET.canonicalize(xml, with_comments=True)
    return dict(mode=mode, script=actual, expected=expected().get(name), config=digest(config),
                disabled=root.findtext("disabled") == "true")


def observers(home):
    # Count direct, absolute invocations only. Ambiguous invocations prevent a quiet verdict.
    if os.name == "nt":
        command = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                   "$ErrorActionPreference='Stop'; Get-CimInstance Win32_Process "
                   "-Filter \"Name LIKE 'python%.exe'\" | ForEach-Object { "
                   "if (!$_.CommandLine) {throw 'unreadable'}; $_.CommandLine }"]
    else:
        command = ["ps", "-ww", "-eo", "args="]
    lines = subprocess.check_output(command, timeout=10, stderr=subprocess.DEVNULL).decode().splitlines()
    count = 0
    for line in lines:
        if not re.search(r"(?:^|\s)-m\s+ci\s", line) or not re.search(r"\s(watch|scan|retry)(?:\s|$)", line):
            continue
        match = re.search(r'--config[= ]+("[^"]+"|\S+)', line)
        require(match, "Unknown observer configuration")
        path = Path(match[1].strip('"'))
        require(path.is_absolute(), "Relative observer configuration")
        if path.resolve() == home / "monitor.json":
            require(re.search(r"\swatch\s*$", line), "Another launcher is active")
            count += 1
    return count


def docker_resources():
    """Never include environment variables, command lines or file contents in the inventory."""
    result = {}
    for kind in ("container", "network", "volume"):
        options = ["-a", "--no-trunc"] if kind == "container" else (["--no-trunc"] if kind == "network" else [])
        ids = deployment_runtime.docker(kind, "ls", "-q", *options).splitlines()
        if not ids:
            continue
        fields = {
            "container": ["Id", "Config.Labels", "Image", "State.Status", "HostConfig.PortBindings",
                          "Mounts", "NetworkSettings.Networks"],
            "network": ["Id", "Labels", "Name", "Containers"],
            "volume": ["Name", "Labels", "CreatedAt"],
        }[kind]
        template = "[" + ",".join("{{json ." + field + "}}" for field in fields) + "]"
        lines = deployment_runtime.docker(kind, "inspect", "--format", template, *ids).splitlines()
        require(len(lines) == len(ids), "Incomplete Docker inspection")
        for line in lines:
            identity, labels, *data = json.loads(line)
            labels = labels or {}
            project = labels.get(LABEL + "project", "")
            key = kind + "-" + digest(identity)
            if not re.fullmatch(r"iacockpit-ci|closure026|ci025-[a-zA-Z0-9_.-]+", project):
                result[key] = dict(project="foreign", fingerprint=digest(line))
                continue
            role = labels.get(LABEL + ("service" if kind == "container" else kind), "")
            row = dict(project=project, role=role, kind=kind, id=identity)
            if kind == "container":
                image, status, ports, mounts, networks = data
                row.update(image=image, status=status, ports=ports or {}, networks=sorted(networks or {}),
                           compose=digest(labels.get(LABEL + "project.config_files")),
                           directory=digest(labels.get(LABEL + "project.working_dir")),
                           volumes=sorted(item["Name"] for item in mounts if item["Type"] == "volume"),
                           destinations={item["Name"]: item["Destination"] for item in mounts
                                         if item["Type"] == "volume"},
                           mountCount=len(mounts),
                           bindings=[digest(item["Source"]) for item in mounts if item["Type"] == "bind"
                                     and item["Destination"] == "/opt/authorizations" and not item["RW"]])
            elif kind == "network":
                row.update(name=data[0], attached=sorted(data[1] or {}))
            else:
                row.update(created=data[0])
            result[key] = row
    return result


def topology(resources, project, home, port, *, legacy=False):
    selected = [item for item in resources.values() if item["project"] == project]
    require(project != "foreign", "Unknown project")
    by_kind = {}
    volume_roles = VOLUMES.copy()
    if legacy and sum(item["kind"] == "volume" for item in selected) == 7:
        volume_roles -= {"mail1", "mail2"}
    for kind, roles in (("container", SERVICES), ("network", NETWORKS), ("volume", volume_roles)):
        rows = [item for item in selected if item["kind"] == kind]
        require(len(rows) == len(roles) and {r["role"] for r in rows} == roles, "Incomplete project")
        by_kind[kind] = {r["role"]: r for r in rows}
    containers = by_kind["container"]
    controller = containers["controller"]
    for role, network in by_kind["network"].items():
        members = [item["id"] for service, item in containers.items()
                   if service == "controller" or role == "lane" + service[-1]]
        require(sorted(members) == network["attached"], "Unexpected network attachment")
    require(controller["ports"] == {"8080/tcp": [dict(HostIp="127.0.0.1", HostPort=str(port))]},
            "Unexpected controller binding")
    sources = [str(home) + ".authorizations"]
    if os.name == "nt":
        drive = home.drive[0].lower()
        suffix = home.as_posix()[2:] + ".authorizations"
        sources.extend(prefix + drive + suffix for prefix in ("/run/desktop/mnt/host/", "/host_mnt/"))
    require((legacy and not controller["bindings"]) or controller["bindings"] in [[digest(s)] for s in sources],
            "Unknown authorization source")
    for role, item in containers.items():
        require(item["compose"] == controller["compose"] and item["directory"] == controller["directory"]
                and {item["compose"], item["directory"]}.isdisjoint({digest(None), digest("")}),
                "Mixed Compose provenance")
        if role != "controller":
            require(not item["ports"], "Unexpected agent port")
        names = NETWORKS if role == "controller" else {"lane" + role[-1]}
        require(item["networks"] == sorted(by_kind["network"][name]["name"] for name in names),
                "Unexpected network membership")
        volumes = ({"state", "key1", "key2"} if role == "controller"
                   else {prefix + role[-1] for prefix in ("key", "cache", "work", "mail")})
        require(item["volumes"] == sorted(by_kind["volume"][name]["id"] for name in volumes & volume_roles),
                "Unexpected volume membership")
        require(item["mountCount"] == len(item["volumes"]) + (len(item["bindings"]) if role == "controller" else 0),
                "Unassigned Docker mount")
    state = by_kind["volume"]["state"]["id"]
    require(controller["destinations"][state] == "/var/jenkins_home", "Unexpected controller volume")
    return by_kind


def log_hashes(identity):
    """Hash native logs in place. Jenkins renders different bytes through consoleText."""
    require(re.fullmatch("[a-f0-9]{64}", identity), "Invalid controller ID")
    root = "/var/jenkins_home/jobs"
    output = deployment_runtime.docker("exec", identity, "find", root, "-mindepth", "4", "-maxdepth", "4",
                                       "-type", "f", "-path", "*/builds/*/log", "-exec", "sha256sum", "--zero",
                                       "{}", "+")
    result = {}
    for record in output.split("\0"):
        if not record:
            continue
        match = re.fullmatch(r"([a-f0-9]{64})  " + root + r"/([^/]+)/builds/([1-9][0-9]*)/log", record)
        require(match, "Invalid build log identity")
        key = match[2], int(match[3])
        require(key not in result, "Duplicate build log")
        result[key] = match[1]
    return result


class Controller:
    """The operator is required to read the loaded config.xml. Never follow redirects."""

    def __init__(self, home, port):
        self.home = home
        self.port = port
        self.url = f"http://127.0.0.1:{port}"
        self.version = None

    def get(self, path):
        secret = (self.home / "admin.password").read_bytes()
        header = base64.b64encode(b"operator:" + secret).decode()
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request("GET", path, headers={"Authorization": "Basic " + header})
            response = connection.getresponse()
            require(response.status == 200, "Controller request failed")
            version = response.getheader("X-Jenkins") or self.version
            require(version and re.fullmatch(r"\d+(?:\.\d+)+", version)
                    and self.version in (None, version), "Unstable controller version")
            self.version = version
            limit = 16 * 1024 * 1024
            data = response.read(limit + 1)
            require(len(data) <= limit, "Controller response too large")
            return data
        finally:
            connection.close()

    def query(self, path):
        return json.loads(self.get(path))

    def inventory(self, identity):
        logs = log_hashes(identity)
        names = [item["name"] for item in self.query("/api/json?tree=jobs[name]")["jobs"]]
        jobs = {}
        for name in names:
            require(name not in ("", ".", "..") and "/" not in name, "Invalid job name")
            path = "/job/" + quote(name, safe="") + "/"
            xml = self.get(path + "config.xml")
            key = name if name in LEGACY or name in TARGETS.values() else "foreign-" + digest(name)
            item = pipeline(name, xml)
            builds = self.query(path + "api/json?tree=allBuilds[number,building,result,description]")["allBuilds"]
            require(all(type(b["building"]) is bool and b["result"] in
                        (None, "ABORTED", "FAILURE", "NOT_BUILT", "SUCCESS", "UNSTABLE") for b in builds),
                    "Unknown build result")
            for build in builds:
                require(build["building"] or (name, positive_id(build["number"])) in logs, "Missing build log")
            jobs[key] = dict(item,
                             builds=[dict(number=positive_id(b["number"]), building=b["building"], result=b["result"],
                                          logSha256=None if b["building"] else logs[name, b["number"]],
                                          descriptionDigest=digest(b.get("description") or ""),
                                          metadata=(b.get("description") or "").startswith("METADATA ONLY "))
                                     for b in builds])
        nodes = self.query("/computer/api/json?tree=computer[displayName,numExecutors,offline]")["computer"]
        queue = self.query("/queue/api/json?tree=items[id]")["items"]
        require(all(type(n["numExecutors"]) is int and type(n["offline"]) is bool for n in nodes), "Invalid node")
        return dict(version=self.version, jobs=jobs, queue=sorted(positive_id(item["id"]) for item in queue),
                    nodes=sorted([[node["displayName"] if node["displayName"] in ("Built-In Node", "agent1", "agent2")
                                   else "foreign", node["numExecutors"], node["offline"]] for node in nodes]))
