"""Measure package qualification in a disposable Jenkins installation, without promotion."""

import argparse
import json
import os
import platform
import re
import subprocess
import time

from . import promotion, review
from .broker import Broker
from .evidence import public_reason, read_json, summary, verified_passes, verify_manifest
from .measure import fixture, git
from .qualification_metrics import concurrency
from .registry import Registry
from .runner import browser
from .source import Config, valid_sha
from .test_broker import check_disclosure, copy_fixture
from .test_build import BuildTests, IMAGE, serving
from .test_cluster import Cluster


DEFECTS = {"cycle": "module dependency cycle", "dependency": "forbidden module dependency",
           "gateway": "gateway boundary violation"}


def compatible_pair(repo, revision):
    """Fork two non-empty changes from the reviewed tree in the disposable repository."""
    tree = git(repo, "rev-parse", revision + "^{tree}")
    base = git(repo, "commit-tree", tree, "-m", "root")
    blob = git(repo, "rev-parse", revision + ":CONTRIBUTING.md")

    def branch(name):
        git(repo, "read-tree", base)
        git(repo, "update-index", "--add", "--cacheinfo", "100644," + blob + ",probe-" + name + ".md")
        return git(repo, "commit-tree", git(repo, "write-tree"), "-p", base, "-m", name)

    return branch("target"), branch("source")


def boundary_pair(repo, revision, defect):
    """Create two independent parents whose intersection triggers the failing check."""
    legacy = "src/main/java/org/jaalon/iacockpit/project/ProjectResource.java"
    routes = git(repo, "ls-tree", "--name-only", revision, "--", legacy, "workspace/" + legacy).splitlines()
    if len(routes) != 1:
        raise ValueError("Expected exactly one ProjectResource.java in the reviewed revision")
    route = routes[0]
    helper = route.removesuffix("ProjectResource.java") + "ProbeContext.java"

    def contents(name):
        return subprocess.check_output(["git", "show", revision + ":" + name], cwd=repo, timeout=10)

    def put(name, data):
        oid = subprocess.check_output(["git", "hash-object", "-w", "--stdin"], cwd=repo,
                                      input=data, timeout=10).decode().strip()
        git(repo, "update-index", "--add", "--cacheinfo", "100644," + oid + "," + name)

    git(repo, "read-tree", revision)
    sample = (b"package org.jaalon.iacockpit.project;\n\n"
              b"class ProbeContext {\n    static Object lookup() {\n        return null;\n    }\n}\n")
    put(helper, sample)
    base = git(repo, "commit-tree", git(repo, "write-tree"), "-m", "root")
    put(helper, sample.replace(b"Object lookup", b"javax.sql.DataSource lookup"))
    put("probe.enabled", b"enabled\n")
    target = git(repo, "commit-tree", git(repo, "write-tree"), "-p", base, "-m", "target")
    git(repo, "read-tree", base)
    if defect == "cycle":
        name = "foundation/build.gradle.kts"
        put(name, contents(name) + b'\nif (rootProject.file("probe.enabled").exists()) {\n'
            b'    dependencies { api(project(":gateway")) }\n}\n')
    elif defect == "dependency":
        put("settings.gradle.kts", contents("settings.gradle.kts") + b'\ninclude("extra")\n')
        put("extra/build.gradle.kts", contents("foundation/build.gradle.kts"))
        name = "gateway/build.gradle.kts"
        put(name, contents(name) + b'\nif (rootProject.file("probe.enabled").exists()) {\n'
            b'    dependencies { api(project(":extra")) }\n}\n')
    elif defect == "gateway":
        declaration = b"public class ProjectResource {"
        put(route, contents(route).replace(declaration, declaration +
            b"\n    Object lookup() {\n        return ProbeContext.lookup();\n    }\n", 1))
    else:
        raise ValueError("Invalid defect")
    source = git(repo, "commit-tree", git(repo, "write-tree"), "-p", base, "-m", defect)
    return target, source


def boundaries(broker, revision, checks):
    registry = broker.registry
    config = registry.config
    for defect, reason in DEFECTS.items():
        target, source = boundary_pair(config.repository, revision, defect)
        git(config.repository, "update-ref", config.target, target)
        git(config.repository, "update-ref", config.refs[0], source)
        attempt, state = registry.admit(config.refs[0], source)
        checks.assertEqual(state, "queued")
        row = checks.wait_batch(registry, {attempt: (defect, source)}, 1800)[attempt]
        checks.assert_clean(broker.owner)
        path = broker.root / attempt
        manifest = verify_manifest(path, row)
        print(summary(path, row, 80)[1], flush=True)
        checks.assertEqual(row["result"], "FAILURE")
        checks.assertEqual(manifest["parents"], [target, source])
        failed, = [stage for stage in manifest["stages"] if stage["status"] == "FAIL"]
        checks.assertEqual(public_reason(failed), reason)
        checks.assertEqual(promotion.decision(registry, row, None)[0], "FAIL")


def print_browser(ui):
    # A failed package may carry a report that did not pass the success gate.
    if (not isinstance(ui, dict) or not isinstance(ui.get("packageSha256"), str)
            or not re.fullmatch("[a-f0-9]{64}", ui["packageSha256"])
            or not browser.counter(ui.get("durationMs")) or not browser.counter(ui.get("exitCode"))):
        raise ValueError("Invalid browser counters")
    browser.validate_report(ui["results"])
    cases = ui["results"]["cases"]
    audits = [audit for case in cases for audit in case["audits"]]
    print("UI", ui["packageSha256"], ui["durationMs"], "ms", ui["exitCode"],
          len(cases), "cases", len(audits), "axe checks",
          sum(a["incomplete"] for a in audits), "incomplete",
          sum(a["violations"] for a in audits), "violations",
          sum(not c["traceBytes"] for c in cases), "missing traces", flush=True)
    for case in cases:
        for audit in case["audits"]:
            if audit["incomplete"]:
                print("Incomplete", case["suite"], case["index"], audit["state"], audit["incomplete"], flush=True)
        if case["status"] != "passed":
            print(case["suite"], case["index"], case["line"], case["status"],
                  case["assertion"], case.get("saveFocus"), flush=True)
            print("caseId", case["id"], "durationMs", case["durationMs"], "steps", case["steps"],
                  "traceBytes", case["traceBytes"], "traceSha256", case["traceSha256"] or "unavailable (not recorded)",
                  flush=True)


def print_reports(folder, manifest, markers=()):
    """Only expose public diagnostics from the exact reports already verified."""
    ui = None
    for stage in manifest["stages"]:
        if stage["report"] is None:
            continue
        report = read_json(folder / stage["report"], expected=stage["sha256"])
        if markers:
            check_disclosure(json.dumps(report).encode(), markers)
        if stage["status"] != "PASS":
            print(manifest["phase"], stage["id"], stage["status"], stage["durationMs"], "ms",
                  public_reason(stage), flush=True)
        if stage["id"] == "package" and "browser" in report:
            ui = report["browser"]
            print_browser(ui)
    return ui


def review_window(registry, row, seconds):
    """Keep the original disposable installation available without granting approval."""
    if not seconds:
        return
    home = registry.config.state.parent
    stop = home / "end-review"
    deadline = time.monotonic() + seconds
    print("Private review only. CI_HOME", home, "attempt", row["id"], "Jenkins", row["result"],
          "seconds", seconds, flush=True)
    while not stop.exists(follow_symlinks=False):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(1, remaining))
    print("Review window closed. No approval inferred.", flush=True)


def probe(revision, copies, negative=False, concurrent=False, review_seconds=0):
    if not valid_sha(revision):
        raise ValueError("Expected reviewed full SHA")
    if copies not in (1, 2):
        raise ValueError("Expected one or two package copies")
    if type(review_seconds) is not int or not 0 <= review_seconds <= 1800 or negative and review_seconds:
        raise ValueError("Review requires a package probe and at most 1800 seconds")
    checks = BuildTests()
    with Cluster(mode="build") as cluster:
        repo, config = fixture(cluster.home, cluster.port)
        copy_fixture(repo, revision)
        config.write_text(json.dumps(dict(json.loads(config.read_bytes()), target="refs/heads/master")))
        registry = Registry(Config.read(config))
        broker = Broker(registry, cluster.project, IMAGE, browser=os.environ["CI_BROWSER_IMAGE"])
        attempts = []
        readings = []
        print("Python", platform.python_version(), "runner", IMAGE, "browser", broker.browser, flush=True)
        with serving(broker):
            if negative:
                return boundaries(broker, revision, checks)
            target, source = compatible_pair(repo, revision)
            git(repo, "update-ref", registry.config.target, target)
            print("Reviewed root", revision, "target", target, "source", source, flush=True)
            if concurrent:
                row = concurrency(cluster, broker, checks, target, source)
                review_window(registry, row, review_seconds)
                return row
            git(repo, "update-ref", registry.config.refs[0], source)
            for _ in range(copies):
                admission = (registry.retry(attempts[-1]) if attempts
                             else registry.admit(registry.config.refs[0], source))
                attempt, state = admission
                checks.assertEqual(state, "queued")
                attempts.append(attempt)
                row = checks.wait_batch(registry, {attempt: ("package", source)}, 1800)[attempt]
                checks.assert_clean(broker.owner)
                path = broker.root / attempt
                checks.check_outputs(cluster, path, row, [(cluster.home / item).read_bytes()
                                                          for item in ("admin.password", "adapter.token")])
                start = time.monotonic()
                initial, combined = verified_passes(path, row)
                manifest = combined or initial
                selected = path / "combined" if combined else path
                collected = round((time.monotonic() - start) * 1000)
                print("Verification ms", collected, "versions", manifest["tools"], browser.VERSIONS, flush=True)
                for width in (80, 120):
                    status, display = summary(path, row, width)
                    print(display, flush=True)
                    checks.assertLessEqual(max(map(len, display.splitlines())), width)
                source_ui = print_reports(path, initial)
                selected_ui = print_reports(selected, combined) if combined else source_ui
                if row["result"] != "SUCCESS" or status != "PASS":
                    review_window(registry, row, review_seconds)
                checks.assertEqual(row["result"], "SUCCESS")
                checks.assertEqual(status, "PASS")
                checks.assertIsNotNone(combined)
                checks.assertEqual(initial["testedSha"], source)
                checks.assertEqual(manifest["mode"], "merge")
                checks.assertEqual(manifest["parents"], [target, source])
                checks.assertNotIn(manifest["testedSha"], (target, source))
                checks.assertIsNone(source_ui)
                digest = manifest["components"][0]["sha256"]
                checks.assertIsNotNone(selected_ui)
                checks.assertTrue(browser.complete(selected_ui, digest, broker.browser))
                durations = {m["phase"] + "_" + s["id"] + "Ms": s["durationMs"]
                             for m in (initial, combined) for s in m["stages"]}
                print("durationOverTarget", sum(durations.values()) > promotion.BUDGET, flush=True)
                context, snapshots = promotion.inputs(registry, row)
                checks.assertEqual(snapshots["reference"][0], target)
                checks.assertEqual(snapshots["candidate"][0], manifest["testedSha"])
                checks.assertIsNone(context["referenceExemption"])
                requirements = review.requirements(context, snapshots)
                for side in ("reference", "candidate"):
                    for tool in review.TOOLS:
                        report = requirements["reports"][side][tool]
                        checks.assertTrue(report["covered"])
                        checks.assertIsNone(report["complete"])
                        print(side, report["revision"], tool, len(report["covered"]), "required files", flush=True)
                print("Verified Jenkins receipt", context["manifestSha256"], context["durationMs"], "ms", flush=True)
                checks.assertEqual(promotion.decision(registry, row, None)[0], "BLOCKED")
                readings.append(dict(jenkinsMs=context["durationMs"], collectionMs=collected,
                                     admissionMs=round((row["admitted"] - row["detected"]) * 1000),
                                     **durations))
                print("Copy", attempt, readings[-1], "residual resources 0, leaked token markers 0", flush=True)
            review_window(registry, row, review_seconds)
        if len(readings) > 1:
            print("Absolute differences", {key: abs(readings[0][key] - readings[1][key]) for key in readings[0]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("--review-seconds", type=int, default=0,
                        help="Keep Jenkins and private archives available after qualification (0 to 1800 seconds)")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--copies", type=int, choices=(1, 2), default=1)
    modes.add_argument("--boundaries", action="store_true", help="Exercise three independent combined failures")
    modes.add_argument("--concurrency", action="store_true", help="Measure three browser builds on two branches")
    args = parser.parse_args()
    probe(args.revision, args.copies, args.boundaries, args.concurrency, args.review_seconds)
