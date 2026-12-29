"""Exercise an isolated Jenkins controller and two real inbound agents."""

import base64
import copy
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlencode
import uuid

from ci.client import parameters
from ci.jenkins.credentials import COMPOSE, export_credentials
from ci.registry import Registry
from ci.source import Config, JOBS, MASTER, valid_target

BRANCH_JOB = "iacockpit-branches"
MASTER_JOB = "iacockpit-master"


def graph_labels(cluster, job, build):
    """Extract only stage names from individual or bulk FlowNode XML, including compact XML."""
    if job not in (BRANCH_JOB, MASTER_JOB) or type(build) is not int or build < 1:
        raise ValueError("Invalid graph identity")
    script = r"""
        cd "/var/jenkins_home/jobs/$1/builds/$2"
        find . -path './workflow*/*.xml' -type f -size -16M \
            -exec grep -hoE '<(displayName|name)>(Admission|Verify evidence|(combined-)?(quick|java|web|contract|build|package))</(displayName|name)>' {} + |
            sort -u | head -40
    """
    raw = cluster.compose("exec", "-T", "controller", "sh", "-ec", script, "graph", job, str(build))
    return sorted(set(re.findall(r"<(?:displayName|name)>([^<>\r\n]+)</", raw)))


CHECKS_AUDIT = r"""
const assert = require('node:assert/strict');

function checkAudit(audit, outcome, width, contrast) {
    const violations = audit.violations.map(item => item.id);
    const incomplete = audit.incomplete.map(item => item.id);
    console.log(JSON.stringify({axe: audit.testEngine.version, outcome, width, violations,
                                incomplete, incompleteCount: incomplete.length, contrast, passes: audit.passes.length}));
    assert.deepEqual(violations, []);
    assert.ok(Number.isFinite(contrast) && contrast >= 4.5);
    // The independent contrast measurement covers only this rule. Other rules need review.
    assert.deepEqual(incomplete.filter(id => id !== 'color-contrast'), [], 'Unreviewed axe rules');
}
"""

CHECKS_BROWSER = CHECKS_AUDIT + r"""
const {chromium, expect} = require('@playwright/test');
const {AxeBuilder} = require('@axe-core/playwright');
const {origin, authorization, path, attempt, outcome} = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const report = origin + path + 'build-checks/';
const failed = outcome === 'FAILURE';
let phase = 'launch';

async function measure(page) {
    const audit = await new AxeBuilder({page}).analyze();
    const contrast = await page.evaluate(() => {
        function luminance(color) {
            if (!/^rgb\(\d+, \d+, \d+\)$/.test(color)) throw new Error('Expected opaque RGB');
            const values = color.match(/\d+/g).map(Number).map(value => value / 255)
                .map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
            return values[0] * 0.2126 + values[1] * 0.7152 + values[2] * 0.0722;
        }
        const background = luminance(getComputedStyle(document.body).backgroundColor);
        const ratios = Array.from(document.querySelectorAll('body, main, main *'), element => {
            const style = getComputedStyle(element);
            if (style.opacity !== '1' || style.backgroundImage !== 'none' ||
                (element !== document.body && style.backgroundColor !== 'rgba(0, 0, 0, 0)')) {
                throw new Error('Expected a uniform report background');
            }
            const foreground = luminance(style.color);
            return (Math.max(foreground, background) + 0.05) / (Math.min(foreground, background) + 0.05);
        });
        return Math.min(...ratios);
    });
    checkAudit(audit, outcome, page.viewportSize().width, contrast);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
}

async function visit(browser, width, keyboard) {
    const context = await browser.newContext({viewport: {width, height: 800}, serviceWorkers: 'block'});
    await context.route('**/*', route => new URL(route.request().url()).origin === origin
        ? route.continue({headers: {...route.request().headers(), authorization}}) : route.abort());
    const page = await context.newPage();
    page.setDefaultTimeout(10000);
    async function activate(link, reverse = false) {
        await expect(link).toBeVisible();
        await expect(link).toHaveAccessibleName(/\S/);
        if (!keyboard) return link.click();
        for (let count = 0; count < 150; count++) {
            await page.keyboard.press(reverse ? 'Shift+Tab' : 'Tab');
            if (await link.evaluate(el => el === document.activeElement)) {
                await expect(link).toBeInViewport();
                // Dismiss the account dropdown after leaving its trigger, or it can capture Enter.
                const logout = page.locator('.jenkins-dropdown a[href="/logout"]');
                if (await logout.isVisible()) {
                    await page.keyboard.press('Escape');
                    await expect(logout).toBeHidden();
                }
                if (page.url().startsWith(report)) {
                    await expect(link).toHaveCSS('outline-style', 'solid');
                    await expect(link).toHaveCSS('outline-width', '3px');
                }
                await expect(link).toBeFocused();
                return page.keyboard.press('Enter');
            }
        }
        throw new Error('Unreachable link');
    }

    console.log(JSON.stringify({playwright: require('@playwright/test/package.json').version,
                                path, outcome, width, keyboard}));
    phase = 'history';
    await page.goto(new URL('../', origin + path).href);
    const build = page.locator('a[href="' + path + '"]:visible').filter({hasText: 'refs/heads/'});
    await expect(build).toHaveAccessibleName(/#\d+ refs\/heads\/\S+ [0-9a-f]{40,64}/);
    await activate(build);
    await expect(page).toHaveURL(origin + path);
    phase = 'build action';
    const action = page.getByRole('link', {name: 'Build checks', exact: true}).first();
    if (!await action.isVisible()) {
        const menu = page.locator('#side-panel-toggle, #menu-toggle, .jenkins-mobile-menu__button')
            .filter({visible: true}).first();
        if (await menu.isVisible()) await activate(menu);
    }
    await activate(action);
    phase = 'report';
    await expect(page).toHaveURL(report);
    await expect(page.getByRole('heading', {level: 1})).toHaveText('Build checks #' + path.split('/')[3] + ' - ' + outcome);
    await expect(page.getByRole('main')).toContainText(attempt);
    await expect(page.locator('script, iframe, object')).toHaveCount(0);
    expect((await page.content()).includes('REPORT_CANARY')).toBe(false);
    if (outcome === 'ABORTED' || failed) {
        await expect(page.getByRole('status')).toContainText('Incomplete report');
    } else {
        await expect(page.getByRole('main')).toContainText('No tests were executed');
    }
    if (keyboard) await measure(page);
    if (failed) {
        phase = 'failed check';
        await activate(page.locator('a[href="#java"]'));
        const section = page.locator('#java');
        await expect(section).toBeInViewport();
        await expect(section.getByRole('heading', {name: 'testTransitionsFromOpen()', exact: true})).toBeVisible();
        await expect(section).toContainText('AssertionFailedError');
        phase = 'diagnostic';
        const url = origin + path + 'artifact/' + attempt + '-' + path.split('/')[3] + '-java.json';
        const [response] = await Promise.all([
            page.waitForResponse(url),
            activate(section.getByRole('link', {name: 'Diagnostic JSON'}))
        ]);
        expect(response.status()).toBe(200);
        if (!response.headers()['content-disposition']?.startsWith('attachment')) {
            await page.waitForURL(url);
            expect((await response.json()).attempt).toBe(attempt);
            await page.goBack();
        }
        await expect(page).toHaveURL(report + '#java');
    }
    phase = 'return';
    await activate(page.getByRole('link', {name: 'Back to build'}), failed);
    await expect(page).toHaveURL(origin + path);
    await context.close();
    console.log(JSON.stringify({phase, ok: true}));
}

(async () => {
    const browser = await chromium.launch();
    try {
        for (const width of [320, 412, 1280, 1440]) {
            for (const keyboard of [true, false]) await visit(browser, width, keyboard);
        }
    } finally {
        await browser.close();
    }
})().catch(error => {
    console.log(JSON.stringify({phase, error: error.name}));
    process.exitCode = 1;
});
"""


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
        for _ in range(10):
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                self.port = sock.getsockname()[1]
                if self.port not in (8080, 15432, 18080):
                    break
        else:
            raise OSError("No disposable controller port")
        self.url = f"http://127.0.0.1:{self.port}"
        self.env = dict(os.environ, CI_MODE=mode, CI_PORT=str(self.port), CI_TIMEOUT=str(timeout), CI_HOLD=str(hold))
        self.command = ["docker", "compose", "-p", self.project, "-f", str(COMPOSE)]

    def compose(self, *args):
        return subprocess.check_output(
            [*self.command, *args], env=self.env, encoding="utf-8", timeout=600
        ).strip()

    def __enter__(self):
        self.check_empty_project()
        self.directory = tempfile.TemporaryDirectory()
        self.home = Path(self.directory.name) / "credentials"
        self.authorizations = self.home.with_name(self.home.name + ".authorizations")
        self.authorizations.mkdir(mode=0o700)
        self.env["CI_HOME"] = str(self.home)
        try:
            self.compose("up", "-d", "--build")
            export_credentials(self.home, self.command, self.env)
            self.wait_ready()
            return self
        except BaseException:
            self.close()
            raise

    def check_empty_project(self):
        for kind in ("container", "network", "volume"):
            options = ["-a"] if kind == "container" else []
            args = ["docker", kind, "ls", "-q", *options, "--filter", "name=" + self.project]
            if subprocess.check_output(args, timeout=20):
                raise ValueError(f"Unexpected test project {kind}")
        if subprocess.check_output(["docker", "image", "ls", "-q", self.project + "-controller"], timeout=20):
            raise ValueError("Unexpected test image")

    def close(self):
        try:
            self.compose("down", "--volumes", "--rmi", "local")
        finally:
            self.directory.cleanup()
            self.check_empty_project()

    def __exit__(self, *exc):
        self.close()

    def operator_script(self, script):
        """Run a fixed test fixture against this temporary controller only."""
        password = (self.home / "admin.password").read_bytes()
        headers = {"Authorization": "Basic " + base64.b64encode(b"operator:" + password).decode()}
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            connection.request("GET", "/crumbIssuer/api/json", headers=headers)
            response = connection.getresponse()
            crumb = json.loads(response.read())
            headers[crumb["crumbRequestField"]] = crumb["crumb"]
            headers["Cookie"] = response.getheader("Set-Cookie", "").split(";")[0]
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            connection.request("POST", "/scriptText", urlencode({"script": script}), headers)
            response = connection.getresponse()
            content = response.read().decode()
            if response.status != 200 or not content.startswith("OK "):
                raise AssertionError("Disposable Jenkins fixture failed")
            return content[3:].strip()
        finally:
            connection.close()

    def readers(self):
        tokens = self.operator_script("""
            import hudson.security.*
            import hudson.model.Item
            import jenkins.model.Jenkins
            import jenkins.security.ApiTokenProperty
            import org.jenkinsci.plugins.matrixauth.PermissionEntry
            def server = Jenkins.get()
            def matrix = new ProjectMatrixAuthorizationStrategy()
            matrix.add(Jenkins.ADMINISTER, PermissionEntry.user('operator'))
            [Jenkins.READ, Item.READ, Item.BUILD].each { matrix.add(it, PermissionEntry.user('adapter')) }
            def tokens = ['iacockpit-branches', 'iacockpit-master'].collect { job ->
                def name = job + '-reader'
                def user = server.securityRealm.createAccount(name, UUID.randomUUID().toString())
                matrix.add(Jenkins.READ, PermissionEntry.user(name))
                def access = new AuthorizationMatrixProperty([])
                access.add(Item.READ, PermissionEntry.user(name))
                server.getItem(job).addProperty(access)
                user.getProperty(ApiTokenProperty).generateNewToken('temporary').plainValue
            }
            server.authorizationStrategy = matrix
            println('OK ' + tokens.join(' '))
        """).split()
        return {job: "Basic " + base64.b64encode(f"{job}-reader:{token}".encode()).decode()
                for job, token in zip((BRANCH_JOB, MASTER_JOB), tokens, strict=True)}

    def inspect_checks(self, path, attempt, outcome, authorization=None):
        if authorization is None:
            token = (self.home / "adapter.token").read_bytes()
            authorization = "Basic " + base64.b64encode(b"adapter:" + token).decode()
        # Never pass credentials in argv, browser traces or assertion diagnostics.
        config = dict(origin=self.url, authorization=authorization, path=path, attempt=attempt, outcome=outcome)
        result = subprocess.run(
            ["node", "-e", CHECKS_BROWSER], cwd=COMPOSE.parents[1] / "web",
            input=json.dumps(config), capture_output=True, text=True, timeout=180,
        )
        print(result.stdout, flush=True)
        if result.returncode:
            raise AssertionError("Build checks browser probe failed (requires web dependencies and Chromium)")

    def request(self, path, fields=None, authenticated=True, *, authorization=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        headers = {}
        if authorization:
            headers["Authorization"] = authorization
        elif authenticated:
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
    def test_build_checks_axe_review(self):
        script = CHECKS_AUDIT + """
const {audit, contrast} = JSON.parse(require('fs').readFileSync(0, 'utf8'));
checkAudit(audit, 'FAILURE', 320, contrast);
"""
        for incomplete, violations, contrast, accepted in (
            ([], [], 4.5, True),
            (["color-contrast"], [], 4.5, True),
            (["color-contrast"], [], 4.49, False),
            (["color-contrast", "link-name"], [], 7, False),
            ([], ["link-name"], 7, False),
        ):
            with self.subTest(incomplete=incomplete, violations=violations, contrast=contrast):
                audit = dict(testEngine=dict(version="fixture"), passes=[],
                             incomplete=[dict(id=rule, nodes=[dict(html="PRIVATE")]) for rule in incomplete],
                             violations=[dict(id=rule) for rule in violations])
                result = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=10,
                                        input=json.dumps(dict(audit=audit, contrast=contrast)))
                self.assertEqual(json.loads(result.stdout), dict(
                    axe="fixture", outcome="FAILURE", width=320, violations=violations,
                    incomplete=incomplete, incompleteCount=len(incomplete), contrast=contrast, passes=0))
                self.assertEqual(result.returncode, 0 if accepted else 1, result.stderr)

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
            if controller:
                mount, = [item for item in mounts if item["Destination"] == "/opt/authorizations"]
                self.assertEqual((mount["Type"], mount["RW"]), ("bind", False))
                self.assertTrue(mount["Source"])
                mounts = [item for item in mounts if item is not mount]
            self.assertEqual(len(mounts), len(expected))
            for mount in mounts:
                self.assertEqual(mount["Type"], "volume")
            self.assertEqual(
                {m["Name"]: (m["Destination"], m["RW"]) for m in mounts},
                {project + "_" + name: details for name, details in expected.items()},
            )

    def check_graph(self, cluster):
        marker = uuid.uuid4().hex
        (cluster.authorizations / "marker").write_text(marker)
        self.assertEqual(cluster.compose("exec", "-T", "controller", "cat", "/opt/authorizations/marker"), marker)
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

    def result(self, cluster, number, job=BRANCH_JOB):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            status, _, data = cluster.request(f"/job/{job}/{number}/api/json")
            if status == 200:
                build = json.loads(data)
                if not build["building"] and build["result"]:
                    return build["result"], cluster.request(f"/job/{job}/{number}/consoleText")[2]
            time.sleep(0.5)
        self.fail(f"Build {number} did not finish")

    def migration_qualification(self, active):
        from . import deployment_runtime, migration
        from .measure import fixture, git
        from .migration_backup import capture, ledger, tree_hash

        with Cluster() as cluster:
            docker = deployment_runtime.docker

            def scoped(kind, action, *options):
                if action == "ls":
                    options += ("--filter", "label=com.docker.compose.project=" + cluster.project)
                return docker(kind, action, *options)

            repo, path = fixture(cluster.home, cluster.port)
            config = Config.read(path)
            registry = Registry(config)
            with (patch.object(deployment_runtime, "docker", scoped),
                  patch("ci.migration.observers", return_value=0),
                  patch("ci.migration_backup.observers", return_value=0)):
                group = migration.resources()[cluster.project]
                report, _, data = migration.inspect(config, cluster.project, group["fingerprint"])
                self.assertTrue(report["metadataOnly"])
                state = report["stack"]["volume"]["state"]["id"]
                cluster.compose("stop")
                backup = cluster.home.parent / "backup"
                fingerprint = capture(config, report, backup)
                if active:
                    cluster.compose("start")
                    cluster.wait_ready()
                    git(repo, "commit", "--allow-empty", "-m", "Active qualification")
                    sha = git(repo, "rev-parse", "HEAD")
                    git(repo, "update-ref", config.refs[0], sha)
                    attempt, _ = registry.admit(config.refs[0], sha)
                    busy, _, data = migration.inspect(config, cluster.project, group["fingerprint"])
                    self.assertEqual(busy["registry"]["pending"], [attempt])
                    self.assertTrue(busy["controller"]["queue"] or
                                    busy["controller"]["jobs"][BRANCH_JOB]["builds"])
                    with self.assertRaisesRegex(ValueError, "Outstanding work"):
                        migration.simulate(backup, fingerprint, busy, data)
                    self.assertEqual(self.result(cluster, 1)[0], "SUCCESS")
                    registry.reconcile()
                    cluster.compose("stop")
                    with self.assertRaisesRegex(ValueError, "Admissions are not paused"):
                        capture(config, busy, backup)
                    with self.assertRaisesRegex(ValueError, "Registry changed"):
                        capture(config, report, backup)
                else:
                    decision = migration.simulate(backup, fingerprint, report, data)
                    self.assertEqual(decision["decision"], "simulation-only")
                    self.assertEqual(tree_hash(backup), fingerprint)
                    (backup / "state.tar").unlink()
                    with self.assertRaises(OSError):
                        migration.simulate(backup, fingerprint, report, ledger(cluster.home))
                return state, config.key

    def migration_restore(self, cluster, backup, fingerprint, index):
        from .migration_backup import copy_bundle, file_hash, tree_hash

        root = cluster.home.parent
        cluster.home.rename(root / f"interrupted-home-{index}")
        cluster.authorizations.rename(root / f"interrupted-auth-{index}")
        target = root / f"restore-{index}"
        self.assertEqual(copy_bundle(backup, target, fingerprint), fingerprint)
        (target / "home").rename(cluster.home)
        (target / "authorizations").rename(cluster.authorizations)
        self.assertEqual(tree_hash(cluster.home), tree_hash(backup / "home"))
        self.assertEqual(tree_hash(cluster.authorizations), tree_hash(backup / "authorizations"))
        volume = f"restored{index}"
        override = root / f"{volume}.json"
        mount = dict(type="volume", source=volume, target="/var/jenkins_home", volume=dict(nocopy=True))
        override.write_text(json.dumps({"volumes": {volume: {}}, "services": {
            "controller": {"volumes": [mount]}}}))
        cluster.command.extend(["-f", str(override)])
        archive = target / "state.tar"
        with archive.open("rb") as source:
            subprocess.run([*cluster.command, "run", "--rm", "--no-deps", "-T", "--user", "root",
                            "--entrypoint", "sh", "controller", "-ec",
                            'cd /var/jenkins_home && test -z "$(ls -A)" && tar -xf - && chown -R jenkins:jenkins .'],
                           stdin=source, env=cluster.env, timeout=120, check=True)
        self.assertEqual(file_hash(archive), file_hash(backup / "state.tar"))
        cluster.env["CI_MODE"] = "metadata"
        cluster.compose("up", "-d", "--force-recreate")
        cluster.wait_ready()
        restored = cluster.compose("ps", "-q", "controller")
        info, = json.loads(subprocess.check_output(["docker", "inspect", restored], timeout=20))
        state, = [mount for mount in info["Mounts"] if mount["Destination"] == "/var/jenkins_home"]
        self.assertEqual(state["Name"], cluster.project + "_" + volume)
        return Registry(Config.read(cluster.home / "monitor.json"))

    def test_migration_archives_only_attributed_jobs(self):
        from .measure import fixture, git
        from .migration_backup import copy_bundle, history, ledger, tree_hash
        from .migration_inventory import Controller, LEGACY, TARGETS, digest
        from .test_migration import job_xml

        idle, active = (self.migration_qualification(flag) for flag in (False, True))
        self.assertNotEqual(idle[0], active[0])
        self.assertNotEqual(idle[1], active[1])
        with Cluster() as cluster:
            controller = Controller(cluster.home, cluster.port)
            self.assertEqual({job["mode"] for job in controller.inventory(cluster.compose("ps", "-q", "controller"))["jobs"].values()}, {"metadata"})
            repo, path = fixture(cluster.home, cluster.port)
            registry = Registry(Config.read(path))
            ref = registry.config.refs[0]
            git(repo, "commit", "--allow-empty", "-m", "Migration rehearsal")
            sha = git(repo, "rev-parse", "HEAD")
            git(repo, "update-ref", ref, sha)
            self.assertEqual(registry.admit(ref, sha)[1], "queued")
            result, log = self.result(cluster, 1)
            self.assertEqual(result, "SUCCESS")
            self.assertIn("Accepted " + sha, log)
            registry.reconcile()
            registry.stop()
            self.assertTrue(registry.stopping())
            (cluster.authorizations / "marker").write_text(uuid.uuid4().hex)
            # Seed complete native Jenkins configurations, preserving plugin fields and defaults.
            template = controller.get(f"/job/{BRANCH_JOB}/config.xml")
            for name in (*LEGACY, "foreign"):
                script = re.search(rb"<script>.*?</script>", job_xml(name), re.S)[0]
                xml = re.sub(rb"<script>.*?</script>", lambda _: script, template, flags=re.S)
                subprocess.run([*cluster.command, "exec", "-T", "controller", "sh", "-ec",
                                'cd /var/jenkins_home/jobs && mkdir "$1" && cat > "$1/config.xml"', "seed", name],
                               input=xml, env=cluster.env, timeout=30, check=True)
            root = cluster.home.parent
            # The old image did not know the legacy fingerprints yet.
            old = root / "legacy.json"
            old.write_text("{}")
            override = root / "legacy-compose.json"
            override.write_text(json.dumps({"services": {"controller": {
                "volumes": [old.as_posix() + ":/opt/legacy.json:ro"]}}}))
            base = len(cluster.command)
            old_command = ["-f", str(override)]
            cluster.command.extend(old_command)
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            initial = controller.inventory(cluster.compose("ps", "-q", "controller"))
            for name in LEGACY:
                self.assertFalse(initial["jobs"][name]["disabled"])
                self.assertEqual(initial["jobs"][name]["mode"], "legacy-metadata")
            for name in TARGETS.values():
                self.assertEqual(initial["jobs"][name]["mode"], "metadata")
            foreign = "foreign-" + digest("foreign")
            identity = cluster.compose("ps", "-q", "controller")
            cluster.compose("stop")
            export = root / "export"
            export.mkdir()
            shutil.copytree(cluster.home, export / "home")
            shutil.copytree(cluster.authorizations, export / "authorizations")
            original = history(cluster.home, ledger(cluster.home))
            (export / "inventory.json").write_text(json.dumps(dict(controller=initial, registry=original, observers=0, url=controller.url)))
            with (export / "state.tar").open("xb") as output:
                subprocess.run(["docker", "cp", identity + ":/var/jenkins_home/.", "-"],
                               stdout=output, env=cluster.env, timeout=120, check=True)
            backup = root / "backup"
            fingerprint = copy_bundle(export, backup)
            # Release the old disposable volumes before overriding the state mount.
            cluster.compose("down", "--volumes")
            previous = None
            for index in range(2):
                restored = self.migration_restore(cluster, backup, fingerprint, index)
                self.assertEqual(controller.inventory(cluster.compose("ps", "-q", "controller")), initial)
                self.assertEqual(self.result(cluster, 1), (result, log))
                self.assertEqual(history(cluster.home, ledger(cluster.home, restored.config)), original)
                del cluster.command[base:base + len(old_command)]
                cluster.env["CI_MODE"] = "build"
                for _ in range(2):
                    cluster.compose("up", "-d", "--force-recreate")
                    cluster.wait_ready()
                    self.assertIsNone(restored.admit(ref, sha))
                    self.assertEqual(history(cluster.home, ledger(cluster.home)), original)
                    current = controller.inventory(cluster.compose("ps", "-q", "controller"))
                    self.assertEqual(current["queue"], [])
                    jobs = current["jobs"]
                    self.assertEqual(jobs[foreign], initial["jobs"][foreign])
                    for name in LEGACY:
                        self.assertTrue(jobs[name]["disabled"])
                        self.assertEqual(jobs[name]["mode"], "legacy-metadata")
                    for name in TARGETS.values():
                        self.assertFalse(jobs[name]["disabled"])
                        self.assertEqual(jobs[name]["mode"], "build")
                        self.assertEqual(jobs[name]["builds"], initial["jobs"][name]["builds"])
                    self.assertTrue(cluster.get("/job/foreign/api/json")["buildable"])
                    if previous:
                        self.assertEqual(previous, current)
                    previous = current
                self.assertEqual(tree_hash(backup), fingerprint)
                if index == 0:
                    cluster.compose("down", "--volumes")
                    cluster.command[base:] = old_command
                    (cluster.home / "monitor.json").write_text("interrupted configuration")
                    (cluster.authorizations / "marker").write_text("interrupted authorizations")
                    restored.stop()

    def test_adopt_previous_unmarked_jobs_only(self):
        from ci.migration_inventory import expected, pipeline
        from ci.test_migration import job_xml

        previous = (COMPOSE.parent / "fixtures/070.Jenkinsfile").read_text(encoding="utf-8")
        with Cluster() as cluster:
            # Seed the two former jobs using the reviewed template on this disposable controller.
            def seed(name, mismatched):
                import xml.etree.ElementTree as ET

                xml = job_xml(name, template=previous)
                source = ET.fromstring(xml).findtext("definition/script")
                encoded = base64.b64encode(source.encode()).decode()
                cluster.operator_script(f"""
                    def job = jenkins.model.Jenkins.get().getItem('{name}')
                    def script = new String('{encoded}'.decodeBase64(), 'UTF-8')
                    job.definition = new org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition(script, true)
                    job.save()
                    def marker = new File(job.rootDir, 'iacockpit.sha256')
                    if ({str(mismatched).lower()}) marker.text = 'mismatched'
                    else marker.delete()
                    println('OK seeded')
                """)
                return pipeline(name, xml)["script"]

            def current(name):
                return cluster.operator_script(f"""
                    def job = jenkins.model.Jenkins.get().getItem('{name}')
                    def script = job.definition.script.replace('\\r\\n', '\\n')
                    println('OK ' + java.security.MessageDigest.getInstance('SHA-256')
                        .digest(script.getBytes('UTF-8')).encodeHex().toString())
                """)

            old = {name: seed(name, name == MASTER_JOB) for name in (BRANCH_JOB, MASTER_JOB)}
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            self.assertIn("Unmanaged job conflicts", cluster.compose("logs", "controller"))
            for name in old:
                self.assertEqual(current(name), old[name])
            seed(MASTER_JOB, False)
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            for name, script in expected("metadata").items():
                self.assertNotEqual(script, old[name])
                self.assertEqual(current(name), script)

    def test_job_configuration_restart(self):
        from ci.measure import git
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
            jobs = {"branches": "j", "master": "j" * 65}

            def rebuild():
                (context / "jobs.json").write_text(json.dumps({"iacockpit": jobs}))
                cluster.compose("up", "-d", "--build", "--force-recreate")
                cluster.wait_ready()

            before = registry.config.state.read_bytes()
            for name in ("j" * 65, "", "a.b"):
                jobs["master"] = name
                with patch.dict(JOBS, {"iacockpit": jobs}), self.assertRaisesRegex(ValueError, "Invalid job name"):
                    Config.read(cluster.home / "monitor.json")
                rebuild()
                self.assertTrue("Invalid job name" in cluster.compose("logs", "controller"))
                self.assertEqual({job["name"] for job in cluster.get("/api/json")["jobs"]},
                                 {MASTER_JOB, BRANCH_JOB})
                for existing in (MASTER_JOB, BRANCH_JOB):
                    self.assertTrue(cluster.get(f"/job/{existing}/api/json")["buildable"])
                self.assertFalse(cluster.get("/queue/api/json")["items"])
                self.assertEqual(registry.config.state.read_bytes(), before)

            jobs["master"] = "j" * 64
            with patch.dict(JOBS, {"iacockpit": jobs}):
                rebuild()
                registry = Registry(Config.read(cluster.home / "monitor.json"))
                for previous in (MASTER_JOB, BRANCH_JOB):
                    self.assertFalse(cluster.get(f"/job/{previous}/api/json")["buildable"])
                repo = registry.config.repository
                registry.admit(main, git(repo, "rev-parse", main))
                self.assertEqual(self.result(cluster, 1, jobs["branches"])[0], "SUCCESS")
                registry.reconcile()
                cluster.env["CI_MODE"] = "build"
                rebuild()
                broker.registry = Registry(Config.read(cluster.home / "monitor.json"))
                self.assertEqual(self.result(cluster, 1, jobs["branches"])[0], "SUCCESS")
                with serving(broker):
                    # Remove a synthetic object after authorization but before the broker reads it.
                    sha = git(repo, "commit-tree", git(repo, "write-tree"), "-m", "temporary")
                    git(repo, "update-ref", review, sha)
                    broker.registry.admit(review, sha)
                    (repo / ".git/objects" / sha[:2] / sha[2:]).rename(root / "missing")
                    result, log = self.result(cluster, 2, jobs["branches"])
                    self.assertEqual(result, "FAILURE")
                    self.assertIn("quick BLOCKED", log)
                    self.assertIn("Unverified stage: quick - runner or admission unavailable", log)
                    self.assertNotIn("Running java", log)

    def test_stage_replies_and_offline_diagnostics(self):
        from ci.broker import Broker, INBOX, docker
        from ci.evidence import manifest_hash, summary
        from ci.measure import fixture, git
        from ci.snapshot import candidate
        from ci.test_build import serving
        from ci.test_python_checks import proof
        from ci.test_runner import browser_proof

        # Keep real admission, Git combination, mailbox, evidence and Pipeline steps.
        # Only the runner and its package are synthetic.
        marker = "SYNTHETIC_MARKER"

        def prepare(session, config, guard):
            data = session.data
            archive, identity = candidate(config.repository, data["requestedSha"], data["targetSha"],
                                          data["phase"] == "combined")
            guard()
            data.update(identity, sourceSha256=hashlib.sha256(archive).hexdigest(), clientSha256="d" * 64)
            session.evidence.save()

        def run(stage, guard, *, on_started=None):
            guard()
            facts = dict(python=proof(), exitCode=0, failed=[], notices=dict(react=0), checks=["Tests 1 passed"],
                         junit=dict(flyway=True, tests=1, suites=1, skipped=0, failures=0, errors=0))
            if stage == "package" and broker.browser:
                facts["browser"] = browser_proof(b"package")
                time.sleep(0.6)
            return "verified", facts, b"package" if stage == "package" else None

        def substitute(replacement):
            def transmit(*args, **kwargs):
                if INBOX in args and "data" in kwargs and "publish" not in args:
                    identity, status, duration, digest, reason = kwargs["data"].split()
                    if digest != b"-":
                        self.assertEqual(len(digest), 64)
                        self.assertNotEqual(digest, replacement)
                        kwargs["data"] = b" ".join((identity, status, duration, replacement, reason)) + b"\n"
                return docker(*args, **kwargs)

            return patch("ci.broker.docker", side_effect=transmit)

        def inconsistent_reply(*args, **kwargs):
            if "data" in kwargs:
                kwargs["data"] = kwargs["data"].replace(b" BLOCKED ", b" PASS ")
            return docker(*args, **kwargs)

        offline = Path(self.enterContext(tempfile.TemporaryDirectory()))
        with Cluster(mode="build") as cluster:
            repo, path = fixture(cluster.home, cluster.port)
            path.write_text(json.dumps(dict(json.loads(path.read_bytes()), target=MASTER,
                                            refs=["refs/heads/main", MASTER])))
            registry = Registry(Config.read(path))
            broker = Broker(registry, cluster.project, "sha256:" + "a" * 64)
            ref = registry.config.refs[0]

            def revision(content, *parents):
                (repo / "value").write_text(content)
                git(repo, "add", "value")
                return git(repo, "commit-tree", git(repo, "write-tree"), *parents, "-m", "fixture")

            base = revision("base")
            source = revision("source", "-p", base)
            target = revision(marker, "-p", base)
            git(repo, "update-ref", ref, source)
            git(repo, "update-ref", MASTER, base)
            with (serving(broker), patch("ci.isolation.Sandbox.prepare", prepare),
                  patch("ci.isolation.Sandbox.run", side_effect=run)):
                self.assertEqual(registry.admit(ref, source)[1], "queued")
                result, log = self.result(cluster, 1)
                self.assertEqual(result, "SUCCESS")
                self.assertIn("package REUSED", log)
                self.assertIn("(Verify evidence)", log)
                path = f"/job/{BRANCH_JOB}/1/"
                self.assertIn(path + "build-checks/#quick",
                              cluster.request(path + "logText/progressiveHtml?start=0")[2])
                self.assertIn("Target SHA " + base, cluster.request(path + "build-checks/")[2])
                self.assertIn("BUILD ONLY", cluster.get(f"/job/{BRANCH_JOB}/1/api/json")["description"])
                self.assertNotIn(marker, log)
                git(repo, "update-ref", MASTER, target)
                conflict, state = registry.admit(ref, source)
                self.assertEqual(state, "queued")
                result, log = self.result(cluster, 2)
                self.assertEqual(result, "FAILURE")
                self.assertIn("Unverified stage: combined-quick - merge conflict", log)
                self.assertNotIn("Running combined-java", log)
                self.assertNotIn("(Verify evidence)", log)
                self.assertNotIn(marker, log)
                with patch("ci.isolation.Sandbox.prepare", side_effect=OSError(marker)):
                    self.assertEqual(registry.retry(conflict)[1], "queued")
                    result, log = self.result(cluster, 3)
                    self.assertEqual(result, "FAILURE")
                    self.assertIn("Unverified stage: quick - runner or admission unavailable", log)
                    self.assertNotIn("Running java", log)
                    self.assertNotIn("(Verify evidence)", log)
                    self.assertNotIn(marker, log)
                    with patch("ci.broker.docker", side_effect=inconsistent_reply):
                        self.assertEqual(registry.retry(conflict)[1], "queued")
                        result, log = self.result(cluster, 4)
                        self.assertEqual(result, "FAILURE")
                        self.assertIn("Invalid stage reply", log)
                        self.assertNotIn("Running java", log)
                        self.assertNotIn(marker, log)
                git(repo, "update-ref", MASTER, base)
                broker.browser = "sha256:" + "c" * 64
                for job, first, status in ((BRANCH_JOB, 5, "REUSED"), (MASTER_JOB, 1, "PASS")):
                    if job == BRANCH_JOB:
                        attempt, state = registry.retry(registry.history()[0]["id"])
                    else:
                        attempt, state = registry.admit(MASTER, base)
                    self.assertEqual(state, "queued")
                    result, log = self.result(cluster, first, job)
                    self.assertEqual(result, "SUCCESS")
                    self.assertIn(f"package {status}", log)
                    self.assertNotIn(marker, log)
                    digest = manifest_hash(broker.root / attempt)
                    description = cluster.get(f"/job/{job}/{first}/api/json")["description"]
                    self.assertEqual(description, f"027 qualified {attempt} {digest}")
                    agent = json.loads((broker.root / attempt / "manifest.json").read_bytes())["agent"]
                    self.assertIn(agent, ("agent1", "agent2"))
                    cluster.compose("exec", "-T", agent, "sh", "-ec",
                                    "test ! -w /run && test -r /run/iacockpit-receipt && test ! -w /run/iacockpit-receipt")
                    for number, replacement in enumerate((b"-", b"a" * 64, b"build-only"), first + 1):
                        with self.subTest(job=job, replacement=replacement), substitute(replacement):
                            self.assertEqual(registry.retry(attempt)[1], "queued")
                            result, log = self.result(cluster, number, job)
                            self.assertEqual(result, "FAILURE")
                            self.assertIn(f"package {status}", log)
                            reason = "Missing" if replacement == b"-" else "Invalid"
                            self.assertIn(f"{reason} qualification receipt", log)
                            self.assertNotIn(marker, log)
            registry.reconcile()
            rows = registry.history()
            self.assertEqual([row["result"] for row in rows], ["SUCCESS", "FAILURE", "FAILURE", "FAILURE"] * 3)
            for row in rows:
                shutil.copytree(broker.root / row["id"], offline / row["id"])

        reasons = ("verified", "merge conflict", "runner or admission unavailable", "runner or admission unavailable")
        reasons += (("verified",) + ("Jenkins did not confirm qualification",) * 3) * 2
        for row, reason in zip(rows, reasons, strict=True):
            folder = offline / row["id"]
            for report in folder.rglob("*.json"):
                self.assertNotIn(marker.encode(), report.read_bytes())
            for width in (80, 120):
                status, display = summary(folder, row, width)
                self.assertEqual(status, "PASS" if row["result"] == "SUCCESS" else "BLOCKED")
                self.assertIn(reason, display)
                self.assertNotIn(marker, display)

    def test_target_admission_before_allocation(self):
        from ci.test_build import create_broker, serving

        ref, sha = "refs/heads/main", "b" * 40
        for mode in ("metadata", "build"):
            with Cluster(mode=mode) as cluster, serving(create_broker(cluster)):
                for number, (target, tip, expected) in enumerate(target_cases(), 1):
                    with self.subTest(mode=mode, target=target, tip=tip):
                        self.assertEqual(valid_target(ref, sha, target, tip), expected)
                        cluster.submit(BRANCH_JOB, dict(VERSION="1", REPOSITORY="iacockpit", REF=ref, SHA=sha,
                                                    ATTEMPT=uuid.uuid4().hex, PARENT="", TARGET_REF=target,
                                                    TARGET_SHA=tip))
                        result, log = self.result(cluster, number)
                        # Even a well-formed request without a host grant must fail closed.
                        self.assertEqual(result, "FAILURE", log)
                        self.assertIn("Invalid admission", log)
                        self.assertNotIn("[Pipeline] node", log)

    def test_real_cluster(self):
        from ci.measure import fixture, git

        with Cluster() as cluster:
            self.check_graph(cluster)
            self.assertIn(cluster.request("/api/json", authenticated=False)[0], (401, 403))
            self.assertEqual(cluster.request("/script")[0], 403)
            self.assertEqual(cluster.request(f"/job/{BRANCH_JOB}/config.xml")[0], 403)
            repo, path = fixture(cluster.home, cluster.port)
            registry = Registry(Config.read(path))
            ref = registry.config.refs[0]
            git(repo, "commit", "--allow-empty", "-m", "Published")
            sha = git(repo, "rev-parse", "HEAD")
            git(repo, "update-ref", ref, sha)
            self.assertEqual(registry.admit(ref, sha)[1], "queued")
            fields = parameters(registry.history()[0])
            result, log = self.result(cluster, 1)
            self.assertEqual(result, "SUCCESS", log)
            self.assertIn("Accepted " + fields["SHA"], log)
            self.assertIn("(Admission)", log)
            self.assertTrue(cluster.get(f"/job/{BRANCH_JOB}/1/api/json")["description"].startswith("METADATA ONLY"))
            page = f"/job/{BRANCH_JOB}/1/build-checks/"
            self.assertIn(cluster.request(page, authenticated=False)[0], (401, 403))
            self.assertIn("No tests were executed", cluster.request(page)[2])

            cluster.inspect_checks(f"/job/{BRANCH_JOB}/1/", fields["ATTEMPT"], result)

            queued = dict(fields, REF="refs/heads/review", ATTEMPT=uuid.uuid4().hex)
            status, _, _ = cluster.request(f"/job/{BRANCH_JOB}/buildWithParameters?delay=300sec", queued)
            self.assertEqual(status, 201)
            self.assertIn(queued["ATTEMPT"], json.dumps(cluster.get("/queue/api/json")))
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            self.assertIn(queued["ATTEMPT"], json.dumps(cluster.get("/queue/api/json")))
            self.assertEqual(self.result(cluster, 1)[0], "SUCCESS")
            marker = f"#1 {fields['REF']} {fields['SHA']} - Admitted {fields['ATTEMPT']}"
            self.assertEqual(cluster.get(f"/job/{BRANCH_JOB}/1/api/json")["displayName"], marker)
            self.assertEqual({job["name"] for job in cluster.get("/api/json")["jobs"]},
                             {MASTER_JOB, BRANCH_JOB})
            # A replay of exactly the same fields cannot acquire a second claim.
            cluster.submit(BRANCH_JOB, fields)
            result, log = self.result(cluster, 2)
            self.assertEqual(result, "FAILURE", log)
            self.assertNotIn("[Pipeline] node", log)
            self.assertNotEqual(cluster.get(f"/job/{BRANCH_JOB}/2/api/json")["displayName"], marker)
            registry.reconcile()
            original, = registry.history()
            self.assertEqual(original["result"], "SUCCESS")
            self.assertTrue(original["url"].endswith("/1/"))
            invalid = dict(VERSION="2", REPOSITORY="other", REF="refs/heads/review",
                           SHA="x" * 40, ATTEMPT="../path", PARENT=fields["ATTEMPT"])
            for index, (key, value) in enumerate(invalid.items(), 3):
                with self.subTest(field=key):
                    cluster.submit(BRANCH_JOB, {**fields, key: value})
                    result, log = self.result(cluster, index)
                    self.assertEqual(result, "FAILURE", log)
                    self.assertIn("Invalid admission", log)
                    self.assertNotIn("[Pipeline] node", log)

    def test_authorization_after_executor_wait(self):
        from ci.broker import Mailbox
        from ci.measure import fixture, git

        with Cluster(mode="build", timeout=120) as cluster:
            repo, path = fixture(cluster.home, cluster.port)
            refs = ["refs/heads/" + name for name in ("left", "right", "waiting")]
            path.write_text(json.dumps(dict(json.loads(path.read_bytes()), refs=refs)))
            registry = Registry(Config.read(path))
            mail = {agent: Mailbox(cluster.project, agent) for agent in ("agent1", "agent2")}
            for box in mail.values():
                box.connect()
            for case in ("valid", "revoked", "expired"):
                with self.subTest(case=case):
                    for ref in refs:
                        git(repo, "commit", "--allow-empty", "-m", case + " " + ref)
                        git(repo, "update-ref", ref, git(repo, "rev-parse", "HEAD"))
                    self.check_executor_wait(cluster, registry, mail, case)

    def check_executor_wait(self, cluster, registry, mail, case):
        from ci import promotion
        from ci.broker import Request
        from ci.measure import git

        def submit(ref):
            sha = git(registry.config.repository, "rev-parse", ref)
            attempt, status = registry.admit(ref, sha)
            self.assertEqual(status, "queued")
            return attempt

        def messages():
            return {agent: Request.parse(agent, text) for agent, box in mail.items() if (text := box.read())}

        def occupied():
            nodes = cluster.get("/computer/api/json?tree=computer[displayName,executors[idle]]")["computer"]
            return {node["displayName"] for node in nodes if any(not e["idle"] for e in node["executors"])}

        # Withhold the first replies. Neither executor can finish until we release it.
        left, right, waiting = registry.config.refs
        blockers = {submit(left), submit(right)}
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            held = messages()
            if {r.attempt for r in held.values()} == blockers:
                break
            time.sleep(0.2)
        else:
            self.fail(f"Missing blocking requests: {held}")
        self.assertEqual(occupied(), set(mail))
        attempt = submit(waiting)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            queue = cluster.get("/queue/api/json?tree=items[id,inQueueSince,task[url,name]]")["items"]
            if len(queue) == 1 and queue[0]["task"].get("_class", "").endswith("$PlaceholderTask"):
                break
            time.sleep(0.2)
        else:
            self.fail(f"No executor request for {attempt}: {queue}")
        registry.reconcile()
        rows = {r["id"]: r for r in registry.history()}
        row = rows[attempt]
        self.assertEqual(row["status"], "running")
        path = row["url"].removeprefix(cluster.url)
        number = int(path.split("/")[-2])
        self.assertTrue(queue[0]["task"]["url"].endswith(path.lstrip("/")), queue)
        console = cluster.request(path + "consoleText")[2]
        reserved = int(re.search(rf"Reserved {attempt} at (\d+)", console)[1])
        self.assertLessEqual(reserved, queue[0]["inQueueSince"])
        self.assertNotIn("Running on ", console)
        owners = {}
        for agent, request in held.items():
            owner = rows[request.attempt]
            self.assertEqual(owner["url"], f"{cluster.url}/job/{request.job}/{request.build}/")
            log = cluster.request(owner["url"].removeprefix(cluster.url) + "consoleText")[2]
            start = int(re.search(rf"Started {request.attempt} on {agent} at (\d+)", log)[1])
            self.assertLessEqual(start, reserved)
            owners[agent] = dict(ref=owner["ref"], sha=owner["sha"], attempt=request.attempt,
                                 job=request.job, build=request.build, started=start)
        self.assertEqual(messages(), held)
        self.assertEqual(occupied(), set(mail))
        ticket = cluster.authorizations / attempt
        if case == "revoked":
            ticket.unlink()
        elif case == "expired":
            # Age only the timestamp, publishing atomically like the host.
            data = json.loads(ticket.read_bytes())
            data["issued"] = reserved - 1800001
            pending = ticket.with_suffix(".pending")
            pending.write_text(json.dumps(data))
            pending.replace(ticket)
        check = 'test ! -e "$1"' if case == "revoked" else 'test "$(sha256sum < "$1" | cut -d" " -f1)" = "$2"'
        digest = "" if case == "revoked" else hashlib.sha256(ticket.read_bytes()).hexdigest()
        observed = int(cluster.compose("exec", "-T", "controller", "sh", "-ec", check + "; date +%s%3N",
                                       "ticket", "/opt/authorizations/" + attempt, digest))
        self.assertLessEqual(queue[0]["inQueueSince"], observed)
        self.assertEqual(messages(), held)
        self.assertEqual(occupied(), set(mail))
        print("Executor wait", dict(case=case, owners=owners, job=row["job"], build=number,
                                    ref=row["ref"], sha=row["sha"], attempt=attempt, reserved=reserved,
                                    queue=queue, observed=observed), flush=True)

        # End the fixture stages with a deterministic failure, without starting a runner.
        released, other = mail
        mail[released].reply(held[released], "FAIL", 0, reason="check-failed")
        received = None
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            current = messages()
            self.assertEqual(current.get(other), held[other])
            if released in current and current[released] != held[released]:
                request = current[released]
                self.assertEqual((request.job, request.build, request.attempt, request.step),
                                 (row["job"], number, attempt, "quick"))
                if received is None:
                    received = request
                    self.assertEqual(occupied(), set(mail))
                    mail[released].reply(request, "FAIL", 0, reason="check-failed")
                self.assertEqual(request, received)
            if not cluster.get(path + "api/json?tree=building")["building"]:
                break
            time.sleep(0.2)
        else:
            self.fail(f"No terminal decision for {attempt}: {current}")
        mail[other].reply(held[other], "FAIL", 0, reason="check-failed")
        for request in held.values():
            self.assertEqual(self.result(cluster, request.build)[0], "FAILURE")
        result, log = self.result(cluster, number)
        stages = graph_labels(cluster, row["job"], number)
        # WorkspaceActionImpl survives even a short assignment missed by polling.
        script = r"""
            cd "/var/jenkins_home/jobs/$1/builds/$2"
            find . -path './workflow*/*.xml' -type f -exec awk '
                { count += gsub(/<[^/<> ]*WorkspaceActionImpl/, "") }
                END { if (!NR) exit 1; print count + 0 }
            ' {} +
        """
        counts = cluster.compose("exec", "-T", "controller", "sh", "-ec", script,
                                 "graph", row["job"], str(number)).splitlines()
        self.assertTrue(counts, "Missing execution graph")
        workspaces = sum(map(int, counts))
        starts = re.findall(rf"Started {attempt} on (agent[12]) at (\d+)", log)
        reason = "Invalid admission after executor wait"
        registry.reconcile()
        finished = registry.history()[-1]
        self.assertEqual((finished["id"], finished["result"]), (attempt, result))
        decision = promotion.decision(registry, finished, None)[0]
        archive = (cluster.home / "builds" / attempt).exists()
        print("Executor decision", dict(case=case, attempt=attempt, result=result, stages=stages,
                                        workspaces=workspaces, starts=starts, request=received, archive=archive,
                                        promotion=decision, refused=reason in log), flush=True)
        self.assertFalse(archive)
        self.assertEqual(decision, "BLOCKED")
        if case == "valid":
            self.assertEqual(stages, ["Admission", "quick"])
            self.assertEqual(workspaces, 1)
            self.assertEqual(len(starts), 1)
            self.assertEqual(starts[0][0], released)
            self.assertGreaterEqual(int(starts[0][1]), observed)
            self.assertIsNotNone(received)
            self.assertIn("Unverified stage: quick - check failed", log)
        else:
            self.assertEqual(workspaces, 0)
            self.assertEqual(stages, ["Admission"])
            self.assertNotIn("Running on ", log)
            self.assertNotIn("Started " + attempt, log)
            self.assertIsNone(received)
            self.assertIn(result, ("FAILURE", "ABORTED"))
            self.assertIn(reason, log)

    def test_synchronized_roles_and_lost_acknowledgement(self):
        from ci import promotion
        from ci.measure import fixture, git, interval, peak
        from ci.service import scan
        from ci.test_build import BuildTests

        with Cluster(hold=4) as cluster:
            cluster.compose("up", "-d", "--force-recreate")
            cluster.wait_ready()
            jobs = cluster.get("/api/json?tree=jobs[name,buildable]")["jobs"]
            self.assertCountEqual([job["name"] for job in jobs if job["buildable"]], [BRANCH_JOB, MASTER_JOB])
            repo, path = fixture(cluster.home, cluster.port)
            origin = cluster.home.parent / "published"
            origin.mkdir()
            git(origin, "init", "--template=", "-b", "master")
            witness = "error 'Candidate pipeline must not execute'"
            (origin / "Jenkinsfile").write_text(witness)
            git(origin, "add", "Jenkinsfile")
            git(origin, "commit", "-m", "Base")
            target = git(origin, "rev-parse", "HEAD")
            branches = ["refs/heads/story/070", "refs/heads/fix/b"]
            for ref in branches:
                sha = git(origin, "commit-tree", "HEAD^{tree}", "-p", target, "-m", ref)
                git(origin, "update-ref", ref, sha)
            path.write_text(json.dumps(dict(repository=str(repo), origin=str(origin), refs=branches,
                                            port=cluster.port)))
            config = Config.read(path)
            registry = Registry(config)
            submit = registry.client.submit
            cli = [sys.executable, "-B", "-m", "ci", "--config", str(path)]

            def wait_for_step(number, message):
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    status, _, text = cluster.request(f"/job/{BRANCH_JOB}/{number}/consoleText")
                    if status == 200 and message in text:
                        return text
                    time.sleep(0.1)
                self.fail(f"Build {number} did not reach {message}")

            def drop_response(row):
                if row["ref"] == MASTER:
                    # Make the overlap assertion independent of Jenkins queue ordering.
                    for number in (1, 2):
                        wait_for_step(number, "Sleeping for")
                self.assertEqual(submit(row)[0], "queued")
                raise ConnectionResetError

            with patch.object(registry.client, "submit", side_effect=drop_response):
                self.assertEqual(scan(registry), 1)
            resumed = Registry(config)
            self.assertEqual(scan(resumed), 0)
            a, b, master = resumed.history()
            self.assertEqual([r["job"] for r in (a, b, master)], [BRANCH_JOB, BRANCH_JOB, MASTER_JOB])
            self.assertEqual((master["ref"], master["sha"], master["target_ref"], master["target_sha"]),
                             (MASTER, target, "", ""))
            for row in (a, b):
                self.assertEqual((row["target_ref"], row["target_sha"]), (MASTER, target))
            retry = subprocess.check_output([*cli, "retry", a["id"]], text=True, timeout=60)
            self.assertTrue(retry.startswith("queued "))
            for number, job in ((1, BRANCH_JOB), (2, BRANCH_JOB), (1, MASTER_JOB), (3, BRANCH_JOB)):
                result, log = self.result(cluster, number, job)
                self.assertEqual(result, "SUCCESS", log)
                self.assertNotIn(witness, log)
                self.assertEqual(graph_labels(cluster, job, number), ["Admission"])
            resumed.reconcile()
            rows = resumed.history()
            self.assertEqual(len(rows), 4)
            self.assertEqual(rows[-1]["parent"], a["id"])
            self.assertEqual(retry.split(), ["queued", rows[-1]["id"]])
            for row in rows:
                self.assertEqual(git(repo, "show", row["sha"] + ":Jenkinsfile"), witness)
                self.assertEqual(promotion.decision(resumed, row, None)[0], "BLOCKED")
            intervals = [interval(cluster, row) for row in rows]
            print("Jenkins agent occupancy", intervals, flush=True)
            self.assertEqual(peak(intervals[:2]), 2)
            self.assertEqual(peak(intervals), 2)
            self.assertGreaterEqual(intervals[-1]["start_ms"], intervals[0]["end_ms"])

            # Exercise each guard independently, without a previous claim masking it.
            def unused(row, **changes):
                ticket = json.loads((cluster.authorizations / row["id"]).read_bytes())
                ticket.update(changes)
                fields = dict(parameters(row), ATTEMPT=uuid.uuid4().hex)
                ticket["parameters"] = fields
                (cluster.authorizations / fields["ATTEMPT"]).write_text(json.dumps(ticket))
                return fields

            before = resumed.history()
            refs = git(repo, "show-ref")
            for number, job, fields in ((2, MASTER_JOB, unused(a)), (4, BRANCH_JOB, unused(master)),
                                        (5, BRANCH_JOB, dict(unused(a), SHA="d" * 40)),
                                        (6, BRANCH_JOB, dict(unused(a), REF="refs/heads/unknown")),
                                        (7, BRANCH_JOB, unused(a, origin="0" * 64)),
                                        (8, BRANCH_JOB, unused(a, issued=1)),
                                        (9, BRANCH_JOB, dict(unused(a), TARGET_SHA="e" * 40)),
                                        (10, BRANCH_JOB, dict(unused(a), PARENT="a" * 32))):
                cluster.submit(job, fields)
                result, log = self.result(cluster, number, job)
                self.assertEqual(result, "FAILURE", log)
                self.assertIn("Invalid admission", log)
                self.assertNotIn("[Pipeline] node", log)

            self.assertEqual(resumed.history(), before)
            self.assertEqual(git(repo, "show-ref"), refs)
            # Revoke the second authorization while the branch is held.
            self.assertEqual(resumed.retry(a["id"])[1], "queued")
            wait_for_step(11, "Sleeping for")
            child, status = resumed.retry(a["id"])
            self.assertEqual(status, "queued")
            self.assertNotIn("[Pipeline] node", wait_for_step(12, "[Pipeline] lock"))
            (cluster.authorizations / child).unlink()
            self.assertEqual(self.result(cluster, 11)[0], "SUCCESS")
            result, log = self.result(cluster, 12)
            self.assertEqual(result, "FAILURE", log)
            self.assertIn("Invalid admission after branch reservation", log)
            self.assertNotIn("[Pipeline] node", log)

            # Only master moves. Both branch pairs and the integrated revision need fresh attempts.
            next_target = git(origin, "commit-tree", "HEAD^{tree}", "-p", target, "-m", "New target")
            git(origin, "update-ref", MASTER, next_target, target)
            before = len(resumed.history())
            for _ in range(2):
                subprocess.run([*cli, "scan"], check=True, timeout=60)
            fresh = resumed.history()[before:]
            self.assertEqual([(r["ref"], r["sha"], r["target_sha"]) for r in fresh],
                             [(a["ref"], a["sha"], next_target), (b["ref"], b["sha"], next_target),
                              (MASTER, next_target, "")])
            with self.assertRaisesRegex(ValueError, "Unpublished target"):
                resumed.retry(a["id"])
            expected = {r["id"]: (r["job"], r["sha"]) for r in fresh}
            finished = BuildTests().wait_batch(resumed, expected, 90)
            self.assertTrue(all(r["result"] == "SUCCESS" for r in finished.values()))
            status = subprocess.check_output([*cli, "status"], text=True, timeout=60)
            self.assertEqual([json.loads(line) for line in status.splitlines()], [dict(r) for r in resumed.history()])


if __name__ == "__main__":
    unittest.main()
