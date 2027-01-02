"""Regression checks for the trusted, offline runner."""

import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from ci.runner import browser, prepare, probe
from ci.runner.prepare import ROOT, source
from ci.runner.probe import NETWORK, RUNNER, STAGES, command


class RunnerTest(unittest.TestCase):
    def test_current_profile_uses_only_the_approved_base_and_controls(self):
        self.assertNotEqual(prepare.IMAGES["historical"], prepare.IMAGES["current"])
        context = prepare.build_context("current")
        self.assertEqual(context, prepare.build_context("current"))
        with tarfile.open(fileobj=io.BytesIO(context)) as files:
            self.assertEqual(["Dockerfile"], files.getnames())
            recipe = files.extractfile("Dockerfile").read().decode()
        self.assertIn("FROM tools AS historical", recipe)
        current = recipe.split(f"FROM {prepare.BASE} AS current\n")[1]
        with tarfile.open(fileobj=io.BytesIO(source("current"))) as files:
            controls = ["web/package-lock.json", "web/package.json", "web/openapitools.json", "web/eslint.config.js",
                        "web/tsconfig.json", "web/tsconfig.node.json", "web/vite.config.ts",
                        "config/checkstyle/checkstyle.xml", "config/checkstyle/configuration_1_3.dtd"]
            inventory = "".join(f"{hashlib.sha256(files.extractfile(path).read()).hexdigest()}  {path}\n"
                                for path in controls)
            self.assertIn(hashlib.sha256(inventory.encode()).hexdigest() + "  /opt/controls.sha256", current)
            for line in (ROOT / "wrapper.sha256").read_text().splitlines():
                digest, path = line.split()
                self.assertEqual(digest, hashlib.sha256(files.extractfile(path).read()).hexdigest())

    def test_untrusted_origin_and_changed_git_archive_stop_before_installation(self):
        current = (ROOT / "Dockerfile").read_text().split(f"FROM {prepare.BASE} AS current\n")[1]
        # Exercise only the acquisition and installation guard, with no system paths or package manager.
        commands, end, _ = current.split("RUN ", 1)[1].partition("    apt-get clean;")
        self.assertTrue(end)
        commands = commands.replace("/var/cache/apt/archives", ".").replace("/opt/git-packages", "git-packages")
        commands = commands.replace("apt-get ", "fake_apt ")
        self.assertIn("b78f4a1d9cb536719aa960cd3ab1fac6cbf6e1f01c3d11ea7287df7689c0b7ca", commands)
        fake = """
            fake_apt() {
                case "$*" in
                    *"APT::Update::Error-Mode=any -o Acquire::AllowInsecureRepositories=false update")
                        if [ "$origin" = unsigned ]; then return 100; fi ;;
                    --download-only*"APT::Get::AllowUnauthenticated=false install git=1:2.39.5-0+deb12u3")
                        printf modified > git.deb ;;
                    --no-download*) echo installed; return 99 ;;
                    *) return 98 ;;
                esac
            }
        """
        shell = shutil.which("sh") or Path(shutil.which("git")).resolve().parents[1] / "bin/sh.exe"
        for origin, code in (("unsigned", 100), ("signed", 1)):
            with self.subTest(origin=origin), tempfile.TemporaryDirectory() as directory:
                result = subprocess.run([shell, "-c", fake + commands], cwd=directory, capture_output=True,
                                        env=dict(os.environ, origin=origin), timeout=10)
                self.assertEqual(code, result.returncode, result.stderr)
                self.assertNotIn(b"installed", result.stdout)
                self.assertEqual(origin == "signed", (Path(directory) / "git.deb").exists())
                if origin == "signed":
                    self.assertIn(b"git-packages.sha256: FAILED", result.stdout)

    def test_current_profile_refuses_occupied_tag_before_build(self):
        base = {"Id": prepare.BASE_ID, "RootFS": {"Layers": ["base"]}}
        with (patch.object(prepare, "inspect_image", return_value=base),
              patch("subprocess.check_output", return_value=b"occupied") as lookup,
              patch("subprocess.run", side_effect=AssertionError("Unexpected build")) as run,
              self.assertRaisesRegex(ValueError, "tag already exists")):
            prepare.prepare("current")
        lookup.assert_called_once_with(["docker", "image", "ls", "--quiet", prepare.IMAGES["current"]], timeout=30)
        run.assert_not_called()

    def test_current_profile_refuses_wrong_base_layers_or_occupied_tag(self):
        def build(args, **kwargs):
            self.assertEqual("build", args[1])
            self.assertEqual("current", args[args.index("--target") + 1])
            self.assertNotIn("-t", args)
            Path(args[args.index("--iidfile") + 1]).write_text("result", encoding="ascii")

        base = {"Id": prepare.BASE_ID, "RootFS": {"Layers": ["base"]}}
        with (patch.object(prepare, "inspect_image", return_value={"Id": "unexpected"}),
              patch("subprocess.run") as run, self.assertRaisesRegex(ValueError, "base image")):
            prepare.prepare("current")
        run.assert_not_called()
        for layer, reason in [("other", "layers"), ("base", "tag already exists")]:
            result = {"Id": "result", "RootFS": {"Layers": [layer, "git"]}}
            with (self.subTest(reason=reason), patch.object(prepare, "inspect_image", side_effect=[base, result]),
                  patch("subprocess.check_output", side_effect=[b"", b"occupied"]),
                  patch("subprocess.run", side_effect=build),
                  self.assertRaisesRegex(ValueError, reason)):
                prepare.prepare("current")

    def test_git_round_trip_and_redacted_failures(self):
        node = shutil.which("node")
        for case in ("available", "missing", "not executable"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
                env.update(HOME=directory, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
                if case != "available":
                    env["PATH"] = directory
                if case == "not executable":
                    (root / ("git.exe" if os.name == "nt" else "git")).write_text("SYNTHETIC_MARKER")
                result = subprocess.run([node, "-"], input=probe.GIT_PROBE, capture_output=True,
                                        cwd=directory, env=env, timeout=15)
                self.assertEqual(0 if case == "available" else 42, result.returncode, result.stderr)
                self.assertEqual(b"", result.stdout)
                if case == "available":
                    self.assertTrue((root / "probe.git/objects").is_dir())
                    self.assertEqual(b"", result.stderr)
                else:
                    self.assertEqual(b"Git unavailable or bare repository round trip failed", result.stderr.strip())

    def test_skipped_witness_is_reserved_for_the_historical_profile(self):
        with patch.object(probe, "docker", side_effect=AssertionError("Unexpected Docker call")) as docker:
            with self.assertRaisesRegex(ValueError, "skipped.*historical"):
                probe.probe("skipped", "current")
            docker.assert_not_called()
        with patch.object(probe, "docker", side_effect=subprocess.CalledProcessError(1, "inspect")) as docker:
            with self.assertRaises(subprocess.CalledProcessError):
                probe.probe("skipped")
            docker.assert_called_once_with("image", "inspect", "--format", "{{.Id}}", prepare.IMAGES["historical"])

    def test_git_failure_stops_before_gradle_or_database(self):
        image = "sha256:" + "a" * 64
        error = subprocess.CalledProcessError(42, "git probe")
        with (patch.object(probe, "docker", side_effect=[image, error]) as docker,
              self.assertRaises(subprocess.CalledProcessError)):
            probe.probe(None, "current")
        self.assertEqual(2, docker.call_count)
        self.assertEqual(prepare.IMAGES["current"], docker.call_args_list[0].args[-1])
        args = docker.call_args.args
        for option in ("run", "--rm", "--network=none", "--pull=never", "--user=1000:1000", "--read-only", image):
            self.assertIn(option, args)
        self.assertFalse(set(args) & {"-v", "--mount", "--privileged", "--publish"})
        self.assertEqual(probe.GIT_PROBE, docker.call_args.kwargs["data"])

    def test_bootstrap_chain_without_checkout(self):
        with tarfile.open(fileobj=io.BytesIO(source())) as archive:
            self.assertNotIn(".git", archive.getnames())
            for line in (ROOT / "wrapper.sha256").read_text().splitlines():
                expected, path = line.split()
                member = archive.extractfile(path)
                if member is None:
                    self.fail(f"Unreadable wrapper entry: {path}")
                with member:
                    self.assertEqual(expected, hashlib.sha256(member.read()).hexdigest())

    def test_fixed_commands(self):
        snapshot = "b" * 64
        self.assertEqual(("quick", "java", "web", "contract", "build", "package"), STAGES)
        for stage in STAGES:
            self.assertEqual(["sh", "/opt/step.sh", stage] + ([snapshot] if stage == "contract" else []),
                             command(stage, snapshot))
        for stage, digest in [("shell", snapshot), ("contract", "bad"), ("", snapshot)]:
            with self.assertRaises(ValueError):
                command(stage, digest)
        self.assertIn("--internal", NETWORK)
        self.assertIn("--read-only", RUNNER)
        self.assertIn("--cap-drop=ALL", RUNNER)
        self.assertIn("--user=1000:1000", RUNNER)

    def test_served_web_bundle(self):
        page = ('<div id="root"></div><script type="module" src="/assets/app.js"></script>'
                '<link rel="stylesheet" href="/assets/app.css">')
        files = {"/": [page, "text/html"], "/assets/app.js": ["start()", "text/javascript"],
                 "/assets/app.css": ["body {}", "text/css"]}
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "web/dist"
            (bundle / "assets").mkdir(parents=True)
            for path, (content, _) in files.items():
                (bundle / (path[1:] or "index.html")).write_text(content, encoding="utf-8")

            def verify(responses, error=None):
                mock = """
                    const files = JSON.parse(process.argv[3])
                    globalThis.fetch = async url => {
                      const file = files[new URL(url).pathname]
                      return file ? new Response(file[0], { headers: { 'Content-Type': file[1] } })
                                  : new Response(null, { status: 404 })
                    }
                    await import(process.argv[1])
                """
                result = subprocess.run(["node", "--input-type=module", "-e", mock,
                                         (ROOT / "contract.mjs").as_uri(), "ui", json.dumps(responses)],
                                        cwd=temporary, capture_output=True, timeout=10)
                if error:
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(error, result.stderr)
                else:
                    self.assertEqual(0, result.returncode, result.stderr)

            verify(files)
            verify({}, b"HTTP 404")
            verify({**files, "/assets/app.js": ["old()", "text/javascript"]}, b"Web content mismatch")
            verify({**files, "/assets/app.css": files["/"]}, b"Web content type")
            del files["/assets/app.css"]
            verify(files, b"HTTP 404")

    def test_complete_comparison_without_git(self):
        with tempfile.TemporaryDirectory() as temporary:
            left, right = (Path(temporary) / side for side in ["expected", "actual"])

            def compare(message=None):
                result = subprocess.run(["node", ROOT / "contract.mjs", "compare", left, right],
                                        capture_output=True, timeout=10)
                if message:
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn(message, result.stderr)
                else:
                    self.assertEqual(0, result.returncode, result.stderr)

            compare(b"ENOENT")
            for path in (left, right):
                path.mkdir()
            compare(b"Empty client")
            for path in (left, right):
                (path / ".metadata").mkdir()
                (path / ".metadata" / "version").write_bytes(b"v1")
            compare()
            extra = right / "extra.ts"
            extra.write_bytes(b"")
            compare(b"added")
            extra.unlink()
            same_size = right / ".metadata" / "version"
            same_size.write_bytes(b"v2")
            compare(b"modified")
            same_size.unlink()
            compare(b"removed")
            same_size.hardlink_to(left / ".metadata" / "version")
            compare(b"Unsupported client entry")


def browser_proof(package, inventory=browser.TITLES, states=browser.AUDITS):
    cases = []
    for suite, titles in inventory.items():
        for number, title in enumerate(titles):
            audits = [dict(state=state, violations=0, incomplete=1, rules=["color-contrast"])
                      for state in states.get(title, ())]
            label = hashlib.sha256(title.encode()).hexdigest()
            cases.append(dict(suite=suite, index=len(cases), line=number + 1, durationMs=10, assertion=None,
                              status="passed", traceBytes=12, trace="E", traceSha256="a" * 64, steps=1,
                              id=label, audits=audits))
    data = dict(browser.VERSIONS, cases=cases, expected=len(cases), status="passed")
    return dict(image="sha256:" + "c" * 64, packageSha256=hashlib.sha256(package).hexdigest(),
                criterion=browser.CRITERION, profileSha256=browser.profile_hash(browser.scripts()),
                command=" ".join(browser.COMMAND), results=data, exitCode=0, durationMs=500)


class BrowserTests(unittest.TestCase):
    def test_public_qualification_counters(self):
        from contextlib import redirect_stdout
        from .qualify_probe import print_browser

        proof = browser_proof(b"package")
        proof["private"] = "SYNTHETIC_MARKER"
        with redirect_stdout(io.StringIO()) as output:
            print_browser(proof)
        self.assertIn("45 cases 13 axe checks 13 incomplete 0 violations 0 missing traces", output.getvalue())
        self.assertNotIn("SYNTHETIC_MARKER", output.getvalue())
        for field in ("durationMs", "exitCode", "packageSha256"):
            with (patch.dict(proof, {field: "SYNTHETIC_MARKER"}), redirect_stdout(io.StringIO()) as output,
                  self.assertRaises(ValueError)):
                print_browser(proof)
            self.assertEqual(output.getvalue(), "")

    def test_exact_package_and_coverage(self):
        proof = browser_proof(b"first")
        digest, image = proof["packageSha256"], proof["image"]
        self.assertTrue(browser.complete(proof, digest, image))
        self.assertFalse(browser.complete(proof, hashlib.sha256(b"second").hexdigest(), image))
        self.assertFalse(browser.complete(proof, digest, "sha256:" + "d" * 64))
        for key, value in (("exitCode", 1), ("durationMs", 0), ("command", "test")):
            with self.subTest(key=key):
                self.assertFalse(browser.complete({**proof, key: value}, digest, image))
        cases = proof["results"]["cases"]
        for key, value in (("index", 1), ("traceBytes", 0), ("status", "skipped"), ("id", cases[1]["id"]),
                           ("steps", 0), ("audits", []),
                           ("audits", [dict(state="release", violations=1, incomplete=0, rules=[])])):
            with self.subTest(key=key), patch.dict(cases[-1], {key: value}):
                self.assertFalse(browser.complete(proof, digest, image))
        for key, value in (("axe", "4.13"), ("playwright", "1.65"), ("expected", True), ("private", "marker")):
            with self.subTest(key=key), patch.dict(proof["results"], {key: value}), self.assertRaises(ValueError):
                browser.complete(proof, digest, image)
        cases.pop()
        self.assertFalse(browser.complete(proof, digest, image))

    def test_expected_ids_and_audit_states_are_not_interchangeable(self):
        proof = browser_proof(b"package")
        cases = proof["results"]["cases"]

        def complete():
            return browser.complete(proof, proof["packageSha256"], proof["image"])

        self.assertTrue(complete())
        for suite in browser.SUITES:
            case = next(case for case in cases if case["suite"] == suite)
            with self.subTest(suite=suite), patch.dict(case, id="f" * 64):
                self.assertFalse(complete())
        ui = [case for case in cases if case["suite"] == "ui" and case["audits"]]
        self.assertEqual([len(case["audits"]) for case in ui], [1, 1, 1, 1, 3])
        first, second, details, shared, links = ui
        self.assertEqual(shared["audits"][0]["state"], "shared-action")
        with patch.dict(shared, audits=[]):
            self.assertFalse(complete())
        shared_audits = shared["audits"]
        with patch.dict(shared, audits=details["audits"]), patch.dict(details, audits=shared_audits):
            self.assertFalse(complete())
        with patch.dict(first, audits=details["audits"]), patch.dict(details, audits=second["audits"]):
            self.assertFalse(complete())
        with patch.dict(links, audits=list(reversed(links["audits"]))):
            self.assertFalse(complete())
        audits = [audit for case in ui for audit in case["audits"]]
        for case in ui:
            case["audits"] = []
        first["audits"] = audits
        self.assertEqual(len(audits), 7)
        self.assertFalse(complete())

    def test_legacy_inventory_is_read_only_and_bound_to_its_profile(self):
        from ci import evidence

        proof = browser_proof(b"package")
        digest, image = proof["packageSha256"], proof["image"]
        legacy = "9b7b9a4ffa3cd225d72e18b5a24344d54a03681d54961e37012b8e50a3e28b20"
        self.assertTrue(evidence.valid_browser_archive(proof, digest))
        with patch.dict(proof, profileSha256=legacy):
            self.assertFalse(evidence.valid_browser_archive(proof, digest))
        proof = browser_proof(b"package", evidence.ARCHIVED_TITLES, evidence.ARCHIVED_AUDITS)
        self.assertFalse(evidence.valid_browser_archive(proof, digest))
        with patch.dict(proof, profileSha256=evidence.PREVIOUS_BROWSER_PROFILE):
            self.assertTrue(evidence.valid_browser_archive(proof, digest))
            self.assertFalse(browser.complete(proof, digest, image))
        data = proof["results"]
        cases = data["cases"]
        shared = next(case for case in cases if any(a["state"] == "shared-action" for a in case["audits"]))
        cases.remove(shared)
        for index, case in enumerate(cases):
            case["index"] = index
        data["expected"] = len(cases)
        self.assertEqual(len(cases), 47)
        self.assertEqual(sum(len(case["audits"]) for case in cases), 14)
        self.assertFalse(evidence.valid_browser_archive(proof, digest))
        self.assertFalse(browser.complete(proof, digest, image))
        with patch.dict(proof, profileSha256="a" * 64):
            self.assertFalse(evidence.valid_browser_archive(proof, digest))
        with patch.dict(proof, profileSha256=legacy):
            self.assertTrue(evidence.valid_browser_archive(proof, digest))
            self.assertFalse(browser.complete(proof, digest, image))
            self.assertFalse(evidence.valid_browser_archive(proof, "b" * 64))
            with patch.dict(cases[-1], audits=[]):
                self.assertFalse(evidence.valid_browser_archive(proof, digest))
            with patch.dict(cases[0], id=shared["id"]):
                self.assertFalse(evidence.valid_browser_archive(proof, digest))

    def test_only_bounded_axe_and_focus_details_are_public(self):
        proof = browser_proof(b"package")
        data = proof["results"]
        release = data["cases"][-1]
        audit, = release["audits"]
        for change in (dict(state="SYNTHETIC_MARKER"), dict(rules=["SYNTHETIC_MARKER"]),
                       dict(incomplete=0), dict(rules=[]), dict(nodes=["SYNTHETIC_MARKER"]),
                       dict(incomplete=2, rules=["color-contrast", "color-contrast"])):
            with self.subTest(change=change), patch.dict(audit, change), self.assertRaises(ValueError):
                browser.validate_report(data)
        with patch.dict(release, status="failed", saveFocus="body"):
            browser.validate_report(data)
            self.assertFalse(browser.complete(proof, proof["packageSha256"], proof["image"]))
            with patch.dict(release, saveFocus="SYNTHETIC_MARKER"), self.assertRaises(ValueError):
                browser.validate_report(data)
        with patch.dict(release, saveFocus="lost"), self.assertRaises(ValueError):
            browser.validate_report(data)

    def test_fresh_isolated_runtime_and_redaction(self):
        payload = b"host verified tar"
        proof = browser_proof(payload)
        resources = iter(["net", "db", "app", "browser"])

        def docker(*args, **_kwargs):
            if args[:2] == ("network", "create") or args[0] == "create":
                return next(resources)
            return ""

        for status in ("passed", "failed"):
            data = dict(proof["results"], status=status)
            with (self.subTest(status=status), patch("ci.runner.browser.docker", side_effect=docker) as calls,
                  patch("ci.isolation.bounded", side_effect=[(0, b""), (int(status != "passed"), b"SYNTHETIC_MARKER"),
                                                             (0, json.dumps(data).encode())]) as bounded):
                actual = browser.qualify(payload, "runner", proof["image"], ["--label", "test"], lambda: None, bounded)
                self.assertEqual(actual["results"], data)
                self.assertNotIn("SYNTHETIC_MARKER", json.dumps(actual))
                self.assertEqual(bounded.call_args_list[1].args[1], browser.COMMAND)
                self.assertIn("--internal", calls.call_args_list[0].args)
                self.assertEqual(calls.call_args.args, ("rm", "-fv", "browser"))
                self.assertEqual(sum(call.kwargs.get("data") == payload for call in calls.call_args_list), 1)
                creates = [call.args for call in calls.call_args_list if call.args[0] == "create"]
                self.assertEqual(len(creates), 3)
                for command in creates:
                    self.assertIn("--read-only", command)
                    self.assertIn("--cap-drop=ALL", command)
                    self.assertIn("--pull=never", command)
                    self.assertFalse(set(command) & {"-v", "--mount", "--publish", "--privileged", "host"})
                self.assertIn("container:app", creates[2])
                for command, memory, temporary in ((creates[1], 5, 8), (creates[2], 3, 2)):
                    self.assertIn("--cpus=2", command)
                    self.assertIn(f"--memory={memory}g", command)
                    self.assertIn(f"--memory-swap={memory}g", command)
                    self.assertIn(f"--tmpfs=/tmp:rw,exec,nosuid,nodev,size={temporary}g,mode=1777", command)
                resources = iter(["net", "db", "app", "browser"])
