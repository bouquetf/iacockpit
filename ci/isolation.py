"""Bound Docker execution and collect only the package tested by the runner."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import re
import subprocess
import time
import uuid

from . import python_checks
from .evidence import inspect_log, verify_package
from .runner import browser
from .runner.prepare import DATABASE
from .runner.probe import LIMITS, NETWORK, RUNNER, POSTGRES, command, docker
from .snapshot import MIB, candidate


def owned(owner):
    return "iacockpit.ci.owner=" + owner


def cleanup(owner, attempt=None):
    selectors = ["--filter", "label=" + owned(owner)]
    if attempt:
        selectors.extend(["--filter", "label=iacockpit.ci.attempt=" + attempt])
    for kind in ("container", "network"):
        arguments = ["-a"] if kind == "container" else []
        ids = docker(kind, "ls", "-q", "--no-trunc", *arguments, *selectors).splitlines()
        for identifier in ids:
            if not re.fullmatch("[0-9a-f]{64}", identifier):
                raise ValueError("Invalid resource ID")
            if kind == "container":
                docker("rm", "-fv", identifier)
            else:
                docker("network", "rm", identifier)


def bounded(container, args, limit, guard, *, binary=False, on_started=None):
    errors = subprocess.DEVNULL if binary else subprocess.STDOUT
    with ThreadPoolExecutor(max_workers=1) as pool, subprocess.Popen(
            ["docker", "exec", container, *args], stdout=subprocess.PIPE, stderr=errors) as process:
        if process.stdout is None:
            raise OSError("Missing capture pipe")

        def capture():
            prefix = b""
            if on_started:
                # Read only the trusted step.sh preamble. Preserve older runners' output verbatim.
                expected = f"Runner started {args[2]}\n".encode()
                prefix = process.stdout.read(len(expected))
                if prefix == expected:
                    on_started()
                    prefix = b""
            return prefix + process.stdout.read(max(0, limit + 1 - len(prefix)))

        result = pool.submit(capture)
        try:
            while not result.done():
                try:
                    result.result(timeout=3)
                except TimeoutError:
                    guard()
            data = result.result()
            if len(data) > limit:
                raise ValueError("Output limit exceeded")
            return process.wait(timeout=5), data
        finally:
            if process.poll() is None:
                process.kill()


def check_collision(name):
    for kind in ("container", "network"):
        args = ["-a"] if kind == "container" else []
        if docker(kind, "ls", "-q", *args, "--filter", "name=" + name):
            raise ValueError("Resource name collision")


def module_report(runner, guard, directory, remaining):
    # Reject linked files and directories. Do not copy XML bodies or machine identifiers.
    script = """set -eu
        cd "$1"
        test "$(pwd -P)" = "$1"
        for file in TEST-*.xml; do
            test ! -L "$file"
            test -f "$file"
            test "$(stat -c %h "$file")" = 1
            grep -m1 '^<testsuite ' "$file"
        done"""
    code, output = bounded(runner, ["sh", "-ec", script, "reports", directory], remaining, guard)
    if code:
        return None
    suites = output.decode(errors="replace").splitlines()
    tests = 0
    flyway = False
    gateway = 0
    for line in suites:
        match = re.match(r'^<testsuite name="([^"]+)" tests="(\d{1,6})" skipped="0" failures="0" errors="0"', line)
        if not match:
            return None
        tests += int(match[2])
        if match[1] == "org.jaalon.iacockpit.core.db.FlywayMigrationTest" and int(match[2]):
            flyway = True
        if match[1] == "org.jaalon.iacockpit.gateway.GatewayBoundaryTest":
            gateway += int(match[2])
    if not tests:
        return None
    return dict(suites=len(suites), tests=tests, skipped=0, failures=0, errors=0), flyway, gateway, len(output)


def java_reports(runner, guard, output, previous):
    # Only the trusted Gradle check knows which Java projects have test sources.
    # Keep candidate paths out of archived evidence and bound the whole collection.
    remaining = MIB
    modules = {}
    directories = set()
    gateway = 0
    for line in output.decode(errors="replace").splitlines():
        if not line.startswith("Runner JUnit "):
            continue
        entry = re.fullmatch(r"Runner JUnit ((?::[A-Za-z0-9_-][A-Za-z0-9_.-]*)*):test ([0-9]{1,9}|cached) "
                             r"(/tmp/src/(?:[A-Za-z0-9_-][A-Za-z0-9_.-]*/)*build/test-results/test)", line)
        if not entry or len(modules) >= 128:
            return None
        project, expected, directory = entry.groups()
        module = project or ":"
        if module not in (":", ":foundation", ":gateway"):
            module = hashlib.sha256(project.encode()).hexdigest()
        if module in modules or directory in directories:
            return None
        directories.add(directory)
        report = module_report(runner, guard, directory, remaining)
        if not report:
            return None
        counts, flyway, boundary_tests, size = report
        if module == ":":
            gateway = boundary_tests
        if module == ":" and (not flyway or directory != "/tmp/src/build/test-results/test"):
            return None
        if expected == "cached":
            if previous.get(module) != counts:
                return None
        elif counts["tests"] != int(expected):
            return None
        remaining -= size
        modules[module] = counts
    if ":" not in modules or (previous and modules.keys() != previous.keys()):
        return None
    totals = {key: sum(values[key] for values in modules.values()) for key in modules[":"]}
    if gateway:
        totals["gatewayBoundaryTests"] = gateway
    return dict(**totals, flyway=True, modules=modules)


def run_python(name, labels, archive, guard):
    container = docker("create", "--pull=never", "--network", "none", *labels, "--name", name + "-python",
                       *LIMITS, "--user=1000:1000", "--cpus=2", "--memory=1g", "--memory-swap=1g",
                       "--pids-limit=128", "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=512m,mode=1777",
                       "-e", "HOME=/tmp", python_checks.IMAGE, "sleep", "1800")
    try:
        docker("start", container)
        docker("exec", container, "mkdir", "/tmp/src")
        docker("exec", "-i", container, "tar", "-xf", "-", "-C", "/tmp/src", data=archive)
        return python_checks.collect(container, guard, bounded)
    finally:
        docker("rm", "-fv", container)


class Sandbox:
    def __init__(self, owner, evidence):
        self.owner = owner
        self.evidence = evidence
        self.data = evidence.data
        self.runner = None
        self.client = None
        self.python = None
        self.java_modules = {}
        self.browser = None

    def close(self):
        cleanup(self.owner, self.data["attempt"])

    def prepare(self, config, guard):
        archive, identity = candidate(config.repository, self.data["requestedSha"], self.data["targetSha"],
                                      self.data["phase"] == "combined")
        self.data.update(identity, sourceSha256=hashlib.sha256(archive).hexdigest())
        guard()
        name = "iacockpit026-" + uuid.uuid4().hex
        check_collision(name)
        labels = ["--label", owned(self.owner), "--label", "iacockpit.ci.attempt=" + self.data["attempt"]]
        self.labels = labels
        self.python = run_python(name, labels, archive, guard)
        guard()
        if not python_checks.complete(self.python):
            self.evidence.save()
            return
        network = docker("network", "create", *NETWORK, *labels, name)
        for suffix, options, image in (("-db", POSTGRES, DATABASE), ("-runner", RUNNER, self.data["tools"]["image"])):
            container = docker("create", "--pull=never", "--network", network, *labels,
                               "--name", name + suffix, *options, image)
            docker("start", container)
            self.runner = container
        docker("exec", self.runner, "mkdir", "/tmp/src")
        docker("exec", "-i", self.runner, "tar", "-xf", "-", "-C", "/tmp/src", data=archive)
        self.client = docker("exec", self.runner, "node", "/opt/contract.mjs", "snapshot")
        self.data["clientSha256"] = self.client
        self.evidence.save()

    def run(self, stage: str, guard, *, on_started=None):
        guard()
        if stage == "quick" and not python_checks.complete(self.python):
            return "incomplete Python suite", dict(python=self.python), None
        started = time.monotonic()
        code, output = bounded(self.runner, command(stage, self.client), 4 * MIB, guard, on_started=on_started)
        guard()
        reason, details = inspect_log(stage, code, output)
        package = None
        details["commandMs"] = int(1000 * (time.monotonic() - started))
        if stage == "quick":
            details["python"] = self.python
        if stage in ("java", "build") and reason == "verified":
            details["junit"] = java_reports(self.runner, guard, output, self.java_modules)
            if not details["junit"]:
                reason = "incomplete Java suite"
            elif self.browser and details["junit"].get("gatewayBoundaryTests", 0) < 4:
                reason = "missing gateway boundary tests"
            else:
                self.java_modules = details["junit"]["modules"]
        if stage == "package" and reason == "verified":
            script = """set -eu
                test ! -L /tmp/package.tar
                test -f /tmp/package.tar
                test "$(stat -c %h /tmp/package.tar)" = 1
                exec dd if=/tmp/package.tar iflag=nofollow bs=1M status=none"""
            code, data = bounded(self.runner, ["sh", "-ec", script], 128 * MIB, guard, binary=True)
            if code:
                raise ValueError("Cannot read regular package")
            digest = verify_package(data, output)
            package = data
            if self.browser and (not self.data["targetSha"] or self.data["mode"] != "source"):
                # Discard all build processes and the writable database before exercising the release.
                self.close()
                guard()
                report = browser.qualify(package, self.data["tools"]["image"], self.browser, self.labels, guard, bounded)
                details["browser"] = report
                if not browser.complete(report, digest, self.browser):
                    reason = "package browser checks failed"
        return reason, details, package
