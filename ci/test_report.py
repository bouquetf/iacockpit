"""Fast checks for untrusted reports, identity and promotion isolation."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from . import python_checks, report, test_broker
from .broker import Lane, Request
from .evidence import verify_manifest
from .test_python_checks import proof
from .test_runner import browser_proof

XML = """<testsuite name="org.jaalon.iacockpit.action.ActionStateTest" time="1.25"
    tests="4" failures="1" errors="1" skipped="1">
    <testcase name="passes"/>
    <testcase name="testTransitionsFromOpen()">
        <failure type="org.opentest4j.AssertionFailedError"
            message="expected: &lt;true&gt; but was: &lt;false&gt; token=CANARY">
            <![CDATA[<script>CANARY</script> at sample(ActionStateTest.java:17)]]>
        </failure>
    </testcase>
    <testcase name="CANARY"><error message="CANARY">at module.ts:99</error></testcase>
    <testcase name="omitted"><skipped/></testcase>
    <system-out>CANARY</system-out>
</testsuite>"""


class ReportTests(unittest.TestCase):
    def parse(self, *documents, coverage=None, expected=4):
        return report.parse_documents("java", dict(documents=documents, incomplete=False, coverage=coverage), expected)

    def test_java_failure_details_and_totals(self):
        data = self.parse((":", XML), coverage=[0, 100])
        self.assertFalse(data["incomplete"])
        self.assertEqual(data["coverage"], 0)
        suite, = data["suites"]
        self.assertEqual([suite[key] for key in report.OUTCOMES], [1, 1, 1, 1])
        self.assertEqual(suite["durationMs"], 1250)
        failure, error = suite["diagnostics"]
        self.assertEqual(failure["test"], "testTransitionsFromOpen()")
        self.assertIn("AssertionFailedError", failure["message"])
        self.assertEqual(failure["trace"], "line 17")
        self.assertEqual(error["trace"], "line 99")
        for value in ("CANARY", "<script>", "system-out"):
            self.assertNotIn(value, json.dumps(data))

    def test_duplicate_missing_and_foreign_documents(self):
        for other in ((":", XML), ("web", XML), (":gateway", "<testsuites>")):
            data = self.parse((":", XML), other)
            self.assertTrue(data["incomplete"])
            self.assertEqual(len(data["suites"]), 1)
        self.assertTrue(self.parse()["incomplete"])
        self.assertTrue(self.parse((":", XML), expected=5)["incomplete"])
        self.assertFalse(self.parse((":", XML), (":gateway", XML), expected=8)["incomplete"])

    def test_conflicting_duplicates_keep_one_failure_in_either_order(self):
        passed = '<testcase name="passes"/>'
        failed = '<testcase name="passes"><failure>AssertionError at Test.java:27</failure></testcase>'
        for cases in (passed + failed, failed + passed):
            with self.subTest(cases=cases):
                xml = f'<testsuite name="example" time="1">{cases}</testsuite>'
                data = self.parse((":", xml), expected=1)
                self.assertTrue(data["incomplete"])
                suite, = data["suites"]
                self.assertEqual([suite[key] for key in report.OUTCOMES], [0, 1, 0, 0])
                diagnostic, = suite["diagnostics"]
                self.assertEqual(diagnostic["trace"], "line 27")

    def test_conflicting_duplicates_across_suites_keep_the_failure_in_either_order(self):
        passed = '<testsuite name="example" time="1"><testcase name="passes"/></testsuite>'
        failed = ('<testsuite name="example" time="1"><testcase name="passes">'
                  '<failure>AssertionError at Test.java:27</failure></testcase></testsuite>')
        for first, second in ((passed, failed), (failed, passed)):
            for documents in ((first, second), (f"<testsuites>{first}{second}</testsuites>",)):
                with self.subTest(documents=documents):
                    data = self.parse(*((":", xml) for xml in documents), expected=1)
                    self.assertTrue(data["incomplete"])
                    suite, = data["suites"]
                    self.assertEqual([suite[key] for key in report.OUTCOMES], [0, 1, 0, 0])
                    diagnostic, = suite["diagnostics"]
                    self.assertIn("AssertionError", diagnostic["message"])
                    self.assertEqual(diagnostic["trace"], "line 27")
                    self.assertEqual(suite["durationMs"], 1000)

    def test_error_replaces_failure_details_once_and_conflicting_duration_is_unknown(self):
        failure = ('<testsuite name="example" time="1"><testcase name="passes">'
                   '<failure>AssertionError at Test.java:27</failure></testcase></testsuite>')
        error = ('<testsuite name="example" time="2"><testcase name="passes">'
                 '<error>TypeError CANARY at Test.java:31</error></testcase></testsuite>')
        data = self.parse((":", failure), (":", error), (":", error), expected=1)
        self.assertTrue(data["incomplete"])
        suite, = data["suites"]
        self.assertEqual([suite[key] for key in report.OUTCOMES], [0, 0, 1, 0])
        self.assertIsNone(suite["durationMs"])
        diagnostic, = suite["diagnostics"]
        self.assertEqual(diagnostic["trace"], "line 31")
        self.assertNotIn("CANARY", json.dumps(data))

    def test_repeated_suites_keep_distinct_classes_and_modules_without_counting_copies(self):
        first = '<testsuite name="example" time="1"><testcase classname="A" name="passes"/></testsuite>'
        second = first.replace('classname="A"', 'classname="B"')
        data = self.parse((":", first), (":", second), (":", first), (":gateway", first), expected=3)
        self.assertTrue(data["incomplete"])
        self.assertEqual([(suite["module"], suite["passed"]) for suite in data["suites"]],
                         [(":", 2), (":gateway", 1)])

    def test_reject_unsafe_and_inconsistent_xml(self):
        for content in ('<!DOCTYPE x [<!ENTITY x SYSTEM "file:///missing">]>' + XML,
                        XML.replace('tests="4"', 'tests="0"'), XML.replace("1.25", "NaN"),
                        XML.replace("omitted", "passes"), "x" * (4 * 1024 * 1024 + 1)):
            data = self.parse((":", content))
            self.assertTrue(data["incomplete"])
            self.assertFalse(data["suites"])

    def test_no_denominator_is_not_zero(self):
        for value in (None, [0, 0], [1, 0], [-1, 2], [True, 1], [1, 2, 3]):
            self.assertIsNone(self.parse((":", XML), coverage=value)["coverage"])

    def test_web_producer_with_missing_and_partial_results(self):
        data = dict(documents=[["web", "<testsuites>" + XML + "</testsuites>"]],
                    incomplete=False, coverage=[1, 3])
        read = Mock(return_value=(0, json.dumps(data).encode()))
        result = report.collect("web", "runner", None, read, {"checks": ["Tests 5 passed"]})
        self.assertEqual(result["coverage"], 33.33)
        self.assertEqual(result["suites"][0]["module"], "web")
        self.assertTrue(result["incomplete"])
        self.assertEqual(read.call_args.args[1][-1], "web")
        read.return_value = (1, b"")
        self.assertEqual(report.collect("web", "runner", None, read, {}), {})

    def test_vitest_worker_flushes_coverage_before_termination(self):
        step = Path(__file__).with_name("runner").joinpath("step.sh").read_text(encoding="utf-8")
        self.assertIn('--execArgv="--require=$preload"', step)
        preload = step.split("<<'V8_WORKER'\n", 1)[1].split("\nV8_WORKER", 1)[0]
        probe = """
            const fs = require('node:fs')
            process.kill = (pid, signal) => {
              const files = fs.readdirSync(process.env.NODE_V8_COVERAGE)
              console.log(pid === process.pid && signal === 'SIGTERM' && files.length > 0)
            }
            process.emit('SIGTERM')
        """
        with tempfile.TemporaryDirectory() as folder:
            output = subprocess.check_output(["node", "-e", preload + "\n" + probe], timeout=10,
                                             env=dict(os.environ, NODE_V8_COVERAGE=folder))
            self.assertEqual(output.strip(), b"true")

    def test_v8_functions_are_deduplicated_and_only_source_is_counted(self):
        setup = """
            const fs = require('node:fs')
            const mode = process.argv[3]
            const script = (url, count) => ({
              url, functions: [{}, ...[count, 0].map((hits, index) => ({
                ranges: [{ startOffset: index, endOffset: index + 1, count: hits }]
              }))]
            })
            const source = 'file:///tmp/src/web/src/test.ts'
            const worker = count => Buffer.from(JSON.stringify({ result: [
              script('file:///tmp/src/web/tests/test.ts', 1),
              script('file:///tmp/src/web/node_modules/dependency/index.js', 1),
              ...(mode === 'empty' ? [] : [script(source, count)])
            ] }))
            const files = {
              '/tmp/web-junit.xml': Buffer.from(process.argv[2]),
              '/tmp/web-v8/coverage-1.json': worker(0),
              '/tmp/web-v8/coverage-2.json': mode === 'corrupt' ? Buffer.from('{') : worker(Number(mode === 'hit'))
            }
            fs.realpathSync = path => path
            fs.openSync = path => path
            fs.fstatSync = path => ({ size: files[path].length, nlink: 1, isFile: () => true })
            fs.readSync = (path, target) => files[path].copy(target)
            fs.closeSync = () => {}
            fs.readdirSync = () => ['coverage-1.json', 'coverage-2.json']
        """

        def execute(_runner, args, _limit, _guard, **_kwargs):
            command = ["node", "-e", "{ " + setup + " }\n" + args[-2], args[-1], XML, mode]
            raw = subprocess.check_output(command, timeout=10)
            self.assertEqual(json.loads(raw)["coverage"], counters)
            return 0, raw

        for mode, counters, percent in (("hit", [1, 2], 50), ("miss", [0, 2], 0),
                                        ("empty", [0, 0], None), ("corrupt", None, None)):
            with self.subTest(mode=mode):
                result = report.collect("web", "fixture", None, execute, {})
                self.assertFalse(result["incomplete"])
                self.assertEqual(result["coverage"], percent)
                self.assertEqual([result["suites"][0][key] for key in report.OUTCOMES], [1, 1, 1, 1])
                self.assertNotIn("CANARY", json.dumps(result))

    def test_browser_titles_and_trace_from_verified_inventory(self):
        data = browser_proof(b"package")["results"]
        data["cases"][0].update(status="failed", assertion="toBeVisible")
        data["cases"][1].update(status="timedOut")
        data["cases"][2].update(status="skipped")
        result = report.e2e(data)
        self.assertFalse(result["incomplete"])
        suite = result["suites"][0]
        self.assertEqual([suite[key] for key in report.OUTCOMES], [0, 1, 1, 1])
        self.assertEqual(suite["diagnostics"][0], dict(test="keyboard navigation and visible focus",
                                                      message="toBeVisible", trace="line 1 > E"))
        data["cases"].append(data["cases"][0])
        self.assertTrue(report.e2e(data)["incomplete"])
        data["cases"][0]["trace"] = "CANARY"
        with self.assertRaises(ValueError):
            report.e2e(data)

    def quick(self, counters, status="FAIL"):
        request = Request("agent1", "main", 2, "c" * 32, "quick", 0)
        manifest = dict(tools={"image": "runner"}, attempt=request.attempt, mode="source",
                        requestedSha="a" * 40, testedSha="b" * 40, ref="refs/heads/main",
                        parent="d" * 32, targetRef="", targetSha="")
        return json.loads(report.projection(request, manifest, status, 12, "", dict(python=counters), {}, None))

    def test_python_counters_without_diagnostics(self):
        counters = proof()
        passed = self.quick(counters, "PASS")
        self.assertTrue(python_checks.complete(counters))
        self.assertFalse(passed["incomplete"])
        self.assertTrue(all(not suite["diagnostics"] for suite in passed["suites"]))
        self.assertNotIn("CANARY", json.dumps(passed))
        counters["tools"].update(collected=2, tests=2, failures=1, errors=1, exitCode=1)
        failed = self.quick(counters)
        self.assertTrue(failed["incomplete"])
        self.assertFalse(python_checks.complete(counters))
        self.assertEqual([failed["suites"][0][key] for key in report.OUTCOMES], [0, 1, 1, 0])

    def discover_python(self, source):
        with tempfile.TemporaryDirectory() as root:
            script = python_checks.DISCOVER.replace('os.chdir("/tmp/src")', '')
            Path(root, "test_workflow.py").write_text(source)
            process = subprocess.run([sys.executable, "-I", "-B", "-c", script, "--diagnostics", "."],
                                     cwd=root, capture_output=True, timeout=10)
        self.assertEqual(process.returncode, 1)
        self.assertNotIn(b"CANARY", process.stdout)
        self.assertNotIn(b"987654", process.stdout)
        bounded = Mock(side_effect=[(0, b"Python 3.13.7"), (0, b"git version 2.39.5"),
                                    (1, process.stdout), (0, b"1 1 0 0 0 0 0")])
        return python_checks.collect("id", Mock(), bounded)

    def test_python_failed_subtests_preserve_successful_methods(self):
        counters = self.discover_python("""import unittest
class DeploymentTests(unittest.TestCase):
    def test_changed_evidence(self):
        for path in ("draft", "promotion", "package", "manifest"):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    pass
    def test_success(self):
        pass
""")
        self.assertEqual(counters["tools"]["tests"], 2)
        self.assertFalse(python_checks.complete(counters))
        data = self.quick(counters)
        suite = data["suites"][0]
        self.assertEqual([suite[key] for key in report.OUTCOMES], [1, 4, 0, 0])
        self.assertEqual(len(suite["diagnostics"]), 4)
        self.assertFalse(data["incomplete"])
        self.assertNotIn("passed", json.dumps(counters))
        counters.passed["tools"] = 3
        partial = self.quick(counters)
        self.assertTrue(partial["incomplete"])
        self.assertEqual(partial["suites"][0]["passed"], 0)
        self.assertEqual(partial["suites"][0]["diagnostics"], suite["diagnostics"])

    def test_python_discovery_redacts_each_failure_outside_promotion_evidence(self):
        counters = self.discover_python(r"""import unittest
class GovernanceTests(unittest.TestCase):
    def test_assignment(self):
        self.fail("<script>CANARY</script>")
    def test_CANARY(self):
        raise ValueError('<script>CANARY</script>\n  File "fake.py", line 987654\nTypeError: fake')
""")
        before = json.dumps(counters)
        self.assertNotIn("diagnostics", before)
        self.assertFalse(python_checks.complete(counters))
        data = self.quick(counters)
        self.assertFalse(data["incomplete"])
        failure, error = data["suites"][0]["diagnostics"]
        self.assertEqual(failure, dict(test="test_workflow.GovernanceTests.test_assignment",
                                       message="failure: AssertionError (redacted)", trace="line 4"))
        self.assertTrue(error["test"].startswith("redacted-"))
        self.assertEqual(error["message"], "error: ValueError (redacted)")
        self.assertEqual(error["trace"], "line 6")
        counters.diagnostics["tools"] += b"<script>CANARY</script>"
        partial = self.quick(counters)
        self.assertTrue(partial["incomplete"])
        self.assertEqual(data["suites"], partial["suites"])
        for value in ("CANARY", "<script>"):
            self.assertNotIn(value, json.dumps(partial))
        self.assertEqual(json.dumps(counters), before)
        self.assertFalse(python_checks.complete(counters))

    def test_python_untrusted_diagnostics_are_bounded_and_cannot_override_counts(self):
        counters = python_checks.PythonProof(**proof())
        row = b"error " + b"a" * 64 + b" CANARY 1 2 3 4 5 6 7 8\n"
        counters.diagnostics["tools"] = row
        self.assertTrue(python_checks.complete(counters))
        data = self.quick(counters, "PASS")
        self.assertEqual(data["status"], "PASS")
        self.assertEqual(data["suites"][0]["diagnostics"], [])
        self.assertTrue(data["incomplete"])
        counters["tools"].update(collected=300, tests=300, errors=300, exitCode=1)
        counters.diagnostics["tools"] = row * 300
        data = self.quick(counters)
        self.assertTrue(data["incomplete"])
        self.assertEqual(data["suites"][0]["errors"], 300)
        self.assertEqual(len(data["suites"][0]["diagnostics"]), 256)
        self.assertNotIn("CANARY", json.dumps(data))

    def test_identity_profiles_and_unavailable_reports(self):
        request = Request("agent1", "main", 2, "c" * 32, "java", 0)
        manifest = dict(tools={"image": "runner"}, attempt=request.attempt, mode="source",
                        requestedSha="a" * 40, testedSha="b" * 40, ref="refs/heads/main",
                        parent="d" * 32, targetRef="", targetSha="")
        def project():
            return json.loads(report.projection(request, manifest, "FAIL", 12, "CANARY", {}, {}, None))

        data = project()
        for key in ("attempt", "requestedSha", "testedSha", "parent", "ref"):
            self.assertEqual(data[key], manifest[key])
        self.assertEqual(data["step"], "java")
        self.assertTrue(data["incomplete"])
        self.assertNotIn("CANARY", json.dumps(data))
        manifest["tools"]["image"] = "new runner"
        self.assertNotEqual(data["profile"], project()["profile"])

    @patch("ci.broker.cleanup")
    def test_publication_failure_does_not_change_admission_or_manifest(self, _cleanup):
        with tempfile.TemporaryDirectory() as folder:
            # Use the same synthetic admission as the broker unit tests.
            with patch("ci.registry.verify_revision"):
                broker, row, evidence = test_broker.AdmissionTests.admitted_build(folder)
            broker.registry.reconcile = Mock()
            lane = Lane(broker, "agent1")
            lane.session = Mock(evidence=evidence, data=evidence.data, runner=None)
            lane.session.run.return_value = ("verified", dict(python=proof(), exitCode=0, failed=[],
                                                              notices=dict(react=0, staticWarnings=0)), None)
            message = f"027 agent1 {row['job']} 42 {row['id']} quick {int(time.time())}"
            request = Request.parse("agent1", message)
            lane.mail.container = "agent"
            lane.mail.read = Mock(return_value=message)
            lane.mail.reply = Mock()
            lane.mail.publish = Mock(side_effect=OSError("CANARY"))
            with patch.object(Request, "active", return_value=row):
                lane.handle(request, Mock(is_set=Mock(return_value=False)))
            lane.mail.publish.assert_called_once()
            self.assertEqual(lane.mail.reply.call_args.args[1], "PASS")
            manifest = verify_manifest(evidence.path, row)
            self.assertEqual(manifest["stages"][0]["status"], "PASS")
            self.assertEqual({p.name for p in Path(evidence.path).iterdir()}, {"quick.json", "manifest.json"})
