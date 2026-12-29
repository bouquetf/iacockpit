"""Exercise the local pre-commit entry point in disposable Git repositories."""

from contextlib import chdir
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("inspect_index.py").resolve()
PROFILE = ".idea/inspectionProfiles/Project_Default.xml"
SOURCE = "src/example.py"


def write(path, data):
    raw = json.dumps(data).encode()
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


def sarif(content, path=SOURCE):
    rule = dict(id="Example", defaultConfiguration=dict(enabled=True))
    driver = dict(name="Python", version="263", rules=[rule])
    findings = []
    summary = dict(total=0)
    if content.startswith(b"bad"):
        location = dict(physicalLocation=dict(artifactLocation=dict(uri=path)),
                        logicalLocations=[dict(fullyQualifiedName="private.symbol")])
        findings.append(dict(ruleId="Example", level="error", locations=[location],
                             properties=dict(ideaSeverity="ERROR", qodanaSeverity="Critical"),
                             message=dict(text="private source"),
                             partialFingerprints={"equalIndicator/v1": "a" * 64}))
        summary = dict(total=1, critical=1)
    run = dict(tool=dict(driver=driver), results=findings,
               properties=dict(configProfile="path", baselineSource="NONE", qodanaNewResultSummary=summary),
               invocations=[dict(executionSuccessful=True, exitCode=0)])
    return dict(version="2.1.0", runs=[run])


def adapter(phase):
    """Provide deterministic synthetic SARIF and IDE pieces, without running a linter."""
    home = Path(__file__).parent
    mode = (home / "mode").read_text()
    request = json.load(sys.stdin)
    if mode == "offline":
        return 1
    plan = dict(jdk=25, dependencies="b" * 64, environment="c" * 64)
    if mode in ("inventory-swap", "unbound"):
        plan["approvalSha256"] = "a" * 64
        if mode == "inventory-swap":
            # Both plans claim A, but inspect will hand back the valid pair B.
            plan["inventories"] = dict(reference="1" * 64, candidate="2" * 64)
    if mode == "drift" and Path("candidate").exists():
        plan["dependencies"] = "d" * 64
    approvals = {}
    if phase == "inspect":
        with (home / "calls").open("a") as out:
            out.write("scan\n")
        if mode == "fail":
            return 1
        if mode == "pause":
            while not (home / "resume").exists():
                time.sleep(0.01)
    for side in ("reference", "candidate"):
        state = request[side]
        python_path, = (path for path in state["covered"] if path.endswith(".py"))
        required = {path: ["Example"] for path in state["covered"]}
        gaps = {PROFILE: ["Example"]}
        sources = [dict(kind="qodana", engine="Python", version="263", command="inspect python",
                        covered={python_path: ["Example"]}),
                   dict(kind="ide", engine="jetbrains", version="263", command="inspect ide", covered=gaps.copy())]
        if (side == "reference" and mode == "lost-rule") or mode == "reassigned":
            required[python_path].append("Mandatory")
            assigned = 1 if mode == "reassigned" and side == "candidate" else 0
            sources[assigned]["covered"].setdefault(python_path, []).append("Mandatory")
        if mode == "lost-moved-gap":
            required[python_path].append("Mandatory")
            sources[1]["covered"][python_path] = ["Mandatory"]
            if side == "reference":
                gaps[python_path] = ["Mandatory"]
        if side == "candidate" and mode == "lost-gap":
            gaps = {}
        plan[side] = dict(required=required, ideRequired=gaps, sources=sources)
        if phase == "plan":
            continue
        tree = Path(side)
        if mode == "mutated":
            (tree / python_path).write_bytes(b"edited")
        assert not (tree / ".git").exists() and not (tree / "private.txt").exists()
        assert (tree / "binary.dat").read_bytes() == b"\0\xff\r\n"
        assert "GIT_INDEX_FILE" not in os.environ
        folder = Path(side + "-reports")
        folder.mkdir()
        expected = dict(revision=state["revision"], fingerprint=state["fingerprint"],
                        profile=request["profile"], complete=True)
        ide = dict(expected, tool="jetbrains", command="inspect ide", durationMs=1, version="263",
                   scope="all-project-sources", findings=[], covered=sorted(sources[1]["covered"]))
        scan = sarif((tree / python_path).read_bytes(), python_path)
        if side == "reference" and mode in ("lost-rule", "reassigned"):
            scan["runs"][0]["tool"]["driver"]["rules"].append(
                dict(id="Mandatory", defaultConfiguration=dict(enabled=True)))
        for source, data in zip(sources, [scan, ide], strict=True):
            name = source["kind"] + ".json"
            source.update(file=name, sha256=write(folder / name, data), durationMs=1, exitCode=0, complete=True)
        if mode == "missing":
            sources.pop()
        manifest = dict(expected, **plan[side])
        approvals[side] = write(folder / "inventory.json", manifest)
        if mode == "interrupted":
            return 130
    print(json.dumps(plan if phase == "plan" else approvals))
    return 0


class InspectIndex(unittest.TestCase):
    def git(self, *args, data=None):
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.repo, input=data, stderr=subprocess.PIPE, env=self.env).decode().strip()

    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.repo = self.home / "repo"
        self.repo.mkdir()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "--quiet")
        self.git("config", "core.autocrlf", "false")
        self.source = self.repo / SOURCE
        self.source.parent.mkdir()
        self.source.write_bytes(b"good\n")
        profile = self.repo / PROFILE
        profile.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT.parents[1] / PROFILE, profile)
        (self.repo / "binary.dat").write_bytes(b"\0\xff\r\n")
        self.git("add", ".")
        self.head = self.git("commit-tree", self.git("write-tree"), data=b"fixture\n")
        self.git("update-ref", "HEAD", self.head)
        (self.repo / "private.txt").write_text("private source")
        hooks = self.repo / ".git/hooks"
        hooks.mkdir(exist_ok=True)
        (hooks / "pre-commit").write_bytes(b"existing hook\n")
        self.cache = self.home / "cache"
        self.cache.mkdir()
        self.runner = self.home / "adapter.py"
        shutil.copyfile(__file__, self.runner)
        self.mode = self.home / "mode"
        self.mode.write_text("normal")
        self.calls = self.home / "calls"
        self.command = [sys.executable, "-I", "-B", str(SCRIPT), "--runner", str(self.runner),
                        "--cache", str(self.cache), "--policy", "errors-v1"]

    def invoke(self, expected, *args):
        process = subprocess.run([*self.command, *args], cwd=self.repo, env=self.env,
                                 capture_output=True, timeout=30)
        self.assertEqual(expected, process.returncode, process.stderr + process.stdout)
        self.assertNotIn(b"private", process.stdout)
        self.assertNotIn(str(self.home).encode(), process.stdout)
        result = json.loads(process.stdout)
        self.assertEqual(["pass", "regression", "pending"][expected], result["status"])
        return result

    def stage(self, content):
        self.source.write_bytes(content)
        self.git("add", SOURCE)

    def state(self):
        return {path.relative_to(self.repo): sha256(path.read_bytes()).digest()
                for path in self.repo.rglob("*") if path.is_file()}

    def prepare(self, output, *extra):
        process = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--prepare", str(output),
                                  "--policy", "errors-v1", *extra], cwd=self.repo, env=self.env,
                                 capture_output=True, timeout=30)
        self.assertEqual(2, process.returncode, process.stderr + process.stdout)
        result = json.loads(process.stdout)
        self.assertEqual("pending", result["status"])
        return result["action"]

    def test_prepare_exports_only_head_and_index_and_never_approves(self):
        self.stage(b"bad\n")
        self.source.write_bytes(b"good\n")
        before = self.state()
        output = self.home / "prepared"
        self.assertEqual("prepared-for-review", self.prepare(output))
        self.assertEqual(b"good\n", (output / "reference" / SOURCE).read_bytes())
        self.assertEqual(b"bad\n", (output / "candidate" / SOURCE).read_bytes())
        request = json.loads((output / "request.json").read_bytes())
        self.assertEqual("errors-v1", request["policy"])
        self.assertEqual(self.head, request["reference"]["revision"])
        self.assertNotEqual(request["candidate"]["fingerprint"], request["reference"]["fingerprint"])
        for side in ("candidate", "reference"):
            self.assertFalse((output / side / "private.txt").exists())
            self.assertEqual(b"\0\xff\r\n", (output / side / "binary.dat").read_bytes())
        self.assertEqual(before, self.state())
        self.assertFalse(self.calls.exists())

    def test_prepare_refuses_existing_local_relative_or_mixed_outputs(self):
        output = self.home / "prepared"
        output.mkdir()
        (output / "request.json").write_bytes(b"keep")
        for path, args in ((output, []), (self.repo / "new", []), ("relative", []),
                           (self.home / "mixed", ["--cache", str(self.cache)]),
                           (self.home / "mixed", ["--runner", str(self.runner)])):
            self.assertEqual("recollect-or-review", self.prepare(path, *args))
        self.assertEqual(b"keep", (output / "request.json").read_bytes())
        self.assertEqual(["request.json"], [path.name for path in output.iterdir()])
        self.assertFalse((self.home / "mixed").exists())
        self.assertFalse((self.repo / "new").exists())
        self.assertFalse((self.repo / "relative").exists())

    def test_prepare_withholds_request_on_index_drift(self):
        from tools import inspect_index

        original = inspect_index.materialize

        def mutate(root, trees):
            original(root, trees)
            self.stage(b"changed\n")

        output = self.home / "prepared"
        args = SimpleNamespace(prepare=output, runner=None, cache=None, policy="errors-v1")
        with chdir(self.repo), patch.dict(os.environ, self.env, clear=True), \
                patch.object(inspect_index, "materialize", side_effect=mutate) as copied:
            with self.assertRaises(ValueError):
                inspect_index.check(args)
            copied.assert_called_once()
        self.assertFalse((output / "request.json").exists())

    def test_partial_stage_blocks_despite_clean_disk_and_preserves_every_file(self):
        self.stage(b"bad\n")
        self.source.write_bytes(b"good\n")
        (self.repo / PROFILE).write_bytes(b"unstaged")
        before = self.state()
        report = self.invoke(1)
        self.assertEqual(self.head, report["reference"])
        self.assertEqual(dict(new=1, unchanged=0, worsened=0, improved=0, resolved=0), report["counts"])
        self.assertEqual("error", report["regressions"][0]["severity"])
        self.assertEqual(SOURCE, report["regressions"][0]["path"])
        self.assertEqual("Example", report["regressions"][0]["rule"])
        self.assertEqual(before, self.state())
        self.assertEqual([], list(self.cache.iterdir()))

    def test_three_cold_and_warm_pairs_consider_only_staged_bytes(self):
        for index in range(3):
            self.stage(f"good {index}\n".encode())
            cold = self.invoke(0)
            self.source.write_bytes(b"bad\n")
            warm = self.invoke(0)
            self.assertFalse(cold["reused"])
            self.assertTrue(warm["reused"])
            self.assertEqual(cold["evidence"], warm["evidence"])
            self.assertEqual(index + 1, len(self.calls.read_text().splitlines()))
            print(json.dumps(dict(coldMs=cold["durationMs"], warmMs=warm["durationMs"],
                                  evidence=cold["evidence"], head=self.head, inputs=cold["inputs"])))

    def test_cannot_reuse_incomplete_stale_or_truncated_evidence(self):
        self.invoke(0)
        cache, = self.cache.iterdir()
        for change in ("missing", "origin", "report", "truncated"):
            with self.subTest(change=change):
                bundle = json.loads(cache.read_bytes())
                if change == "missing":
                    del bundle["proofs"]["candidate"]["report"]
                elif change == "origin":
                    bundle["proofs"]["reference"]["origin"] = "worktree"
                elif change == "report":
                    bundle["reports"]["candidate"]["findings"] = [{}]
                write(cache, bundle)
                if change == "truncated":
                    cache.write_bytes(b"{")
                self.assertFalse(self.invoke(0)["reused"])
        self.mode.write_text("offline")
        self.invoke(2)
        self.mode.write_text("normal")
        self.assertFalse(self.invoke(0, "--policy", "regressions-v1")["reused"])

    def test_local_pass_cannot_replace_independent_ci_review(self):
        from ci import review

        self.invoke(0)
        cache, = self.cache.iterdir()
        snapshots = {"candidate": (self.head, {SOURCE: self.git("rev-parse", ":" + SOURCE)})}
        with self.assertRaises(ValueError):
            review.compare(json.loads(cache.read_bytes()), {"incompleteAxe": 0}, snapshots)

    def test_hook_index_takes_precedence_without_changing_the_regular_index(self):
        original = self.repo / ".git/index"
        alternate = self.home / "alternate"
        shutil.copyfile(original, alternate)
        self.env["GIT_INDEX_FILE"] = str(alternate)
        self.stage(b"bad\n")
        self.source.write_bytes(b"good\n")
        before = self.state()
        staged = alternate.read_bytes()
        self.invoke(1)
        self.assertEqual(staged, alternate.read_bytes())
        del self.env["GIT_INDEX_FILE"]
        self.invoke(0)
        self.assertEqual(before, self.state())

    def test_pending_on_changed_index_or_head_during_scan(self):
        for target in ("index", "head"):
            with self.subTest(target=target):
                self.mode.write_text("pause")
                resume = self.home / "resume"
                resume.unlink(missing_ok=True)
                self.calls.unlink(missing_ok=True)
                with subprocess.Popen(self.command, cwd=self.repo, env=self.env,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
                    try:
                        deadline = time.monotonic() + 10
                        while not self.calls.exists() and time.monotonic() < deadline and process.poll() is None:
                            time.sleep(0.01)
                        self.assertTrue(self.calls.exists())
                        if target == "index":
                            self.stage(b"changed\n")
                        else:
                            other = self.git("commit-tree", self.git("write-tree"), data=b"other\n")
                            self.git("update-ref", "HEAD", other)
                    finally:
                        resume.touch()
                    output, error = process.communicate(timeout=10)
                    self.assertEqual(2, process.returncode, error + output)
                    self.assertEqual("pending", json.loads(output)["status"])
                self.assertEqual([], list(self.cache.iterdir()))

    def test_rejects_inventory_swap_between_identical_plans_or_missing_binding(self):
        for mode in ("inventory-swap", "unbound"):
            with self.subTest(mode=mode):
                self.mode.write_text(mode)
                self.invoke(2)
                self.assertEqual([], list(self.cache.iterdir()))

    def test_retry_after_interrupted_inspection_uses_fresh_outputs(self):
        before = self.state()
        self.mode.write_text("interrupted")
        self.invoke(2)
        self.assertEqual([], list(self.cache.iterdir()))
        self.mode.write_text("normal")
        self.assertFalse(self.invoke(0)["reused"])
        self.assertTrue(self.invoke(0)["reused"])
        self.assertEqual(before, self.state())

    def test_missing_engine_ide_piece_or_dependency_drift_blocks(self):
        for scenario in ("missing", "fail", "drift", "mutated"):
            with self.subTest(scenario=scenario):
                self.mode.write_text(scenario)
                self.invoke(2)
        self.assertEqual([], list(self.cache.iterdir()))

    def test_exact_rename_keeps_rules_and_engines_before_cache_lookup(self):
        self.git("mv", SOURCE, "src/renamed.py")
        self.assertFalse(self.invoke(0)["reused"])
        self.assertTrue(self.invoke(0)["reused"])
        for mode in ("lost-rule", "lost-moved-gap", "reassigned"):
            with self.subTest(mode=mode):
                self.mode.write_text(mode)
                self.invoke(2)
        self.assertEqual(["scan"], self.calls.read_text().splitlines())

    def test_incompatible_rule_inventories_are_rejected_before_scanning(self):
        for mode in ("lost-rule", "lost-gap", "reassigned"):
            with self.subTest(mode=mode):
                self.mode.write_text(mode)
                self.invoke(2)
        self.assertFalse(self.calls.exists())

    def test_index_mutation_during_cache_write_invalidates_the_verdict(self):
        from tools import inspect_index

        original = inspect_index.save_cache

        def mutate(cache, bundle):
            original(cache, bundle)
            self.stage(b"bad\n")

        args = SimpleNamespace(prepare=None, runner=self.runner, cache=self.cache, policy="errors-v1")
        with chdir(self.repo), patch.dict(os.environ, self.env, clear=True), \
                patch.object(inspect_index, "save_cache", side_effect=mutate) as save:
            with self.assertRaises(ValueError):
                inspect_index.check(args)
            save.assert_called_once()
        self.invoke(1)

    def test_rejects_local_commands_cache_and_profile_changes(self):
        local = self.repo / "adapter.py"
        shutil.copyfile(__file__, local)
        self.invoke(2, "--runner", str(local))
        self.invoke(2, "--cache", str(self.repo))
        (self.repo / PROFILE).write_bytes(b"other")
        self.git("add", PROFILE)
        self.invoke(2)
        self.assertFalse(self.calls.exists())


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] in ("plan", "inspect"):
        raise SystemExit(adapter(sys.argv[1]))
    unittest.main()
