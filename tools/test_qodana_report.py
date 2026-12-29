"""Synthetic fixtures exercise evidence handling without activating a linter."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from copy import deepcopy
from functools import partial
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

# Isolated discovery adds only tools/ to the import path.
with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from ci import review
    from tools import diagnostics, qodana_report as qodana
    from tools.inspection_inputs import digest


def encode(data):
    return json.dumps(data, sort_keys=True).encode()


def result(path, rule, severity, level):
    location = dict(physicalLocation=dict(artifactLocation=dict(uri=path, uriBaseId="SRCROOT")),
                    logicalLocations=[dict(fullyQualifiedName="private.symbol")])
    priority = {"note": "Moderate", "warning": "High", "error": "Critical"}[level]
    return dict(ruleId=rule, level=level, locations=[location],
                properties=dict(ideaSeverity=severity, qodanaSeverity=priority),
                message=dict(text="private source"), partialFingerprints={"equalIndicator/v1": digest(b"anchor")})


def report(engine, rules, rows):
    driver = dict(name=engine, version="263", rules=[])
    descriptors = [dict(id=rule, defaultConfiguration=dict(enabled=True)) for rule in rules]
    counts = Counter(row["properties"]["qodanaSeverity"].lower() for row in rows)
    properties = dict(configProfile="path", baselineSource="NONE", qodanaNewResultSummary=dict(counts, total=len(rows)))
    run = dict(tool=dict(driver=driver, extensions=[dict(rules=descriptors)]), properties=properties,
               results=rows, invocations=[dict(executionSuccessful=True, exitCode=0)])
    return dict(version="2.1.0", runs=[run])


class IdeWitness(unittest.TestCase):
    path = "src/Example.java"
    log = "Inspecting with the 'Project Default' profile\nDone.\n\n"
    problem = (b'<problem><file>file://$PROJECT_DIR$/src/Example.java</file><line>1</line><offset>19</offset>'
               b'<problem_class id="unused" severity="WARNING">Unused</problem_class></problem>')

    def located(self, column=20, *, line=1, rule="unused", weak=False):
        row = result(self.path, rule, "WEAK WARNING" if weak else "WARNING", "note" if weak else "warning")
        row["locations"][0]["physicalLocation"]["region"] = dict(startLine=line, startColumn=column)
        return row

    def compare(self, problem=problem, *, rows=None, **options):
        exports = {"unused.xml": b"<problems>" + problem + b"</problems>",
                   ".descriptions.xml": b"<inspections/>"}
        if rows is None:
            rows = [self.located()]
        native = report("JVM", ["unused", "Other"], rows)
        findings = qodana.sarif(native, dict(engine="JVM", version="263"), {(self.path, "unused")})
        args = dict(exports=exports, findings=findings, native=native, path=self.path, exit_code=0, log=self.log)
        return qodana.check_ide_witness(**{**args, **options})

    def test_exact_native_occurrences_including_weak_warnings(self):
        two = self.problem + self.problem.replace(b"19", b"47")
        self.assertEqual(2, self.compare(two, rows=[self.located(48), self.located()]))
        weak = self.problem.replace(b"WARNING", b"WEAK_WARNING").replace(b"1</line>", b"2</line>")
        self.assertEqual(1, self.compare(weak.replace(b"19", b"4"), rows=[self.located(5, line=2, weak=True)]))

    def test_duplicates_and_position_drift_suspend_comparison(self):
        duplicate = self.problem * 2
        distinct = self.problem + self.problem.replace(b"19", b"47")
        for xml, column in ((duplicate, 20), (duplicate, 48), (distinct, 20), (distinct, 70)):
            with self.subTest(xml=xml, column=column), self.assertRaises(ValueError):
                self.compare(xml, rows=[self.located(), self.located(column)])
        with self.assertRaises(ValueError):
            self.compare(rows=[self.located(line=2)])
        with self.assertRaises(ValueError):
            self.compare(self.problem + self.problem.replace(b"WARNING", b"WEAK_WARNING"),
                         rows=[self.located(), self.located(weak=True)])

    def test_missing_ambiguous_or_invalid_xml_coordinates(self):
        for tag in (b"<line>1</line>", b"<offset>19</offset>"):
            for value in (b"", tag * 2, tag.replace(b">1", b">-1"), tag.replace(b">1", b">+1"),
                          tag.replace(b"</", b"<extra/></")):
                with self.subTest(tag=tag, value=value), self.assertRaises(ValueError):
                    self.compare(self.problem.replace(tag, value))
        self.assertEqual(1, self.compare(self.problem.replace(b"19", b"0"), rows=[self.located(1)]))

    def test_missing_or_invalid_sarif_coordinates(self):
        for field in ("startLine", "startColumn"):
            for value in (None, True, 1.0, "1", 0, -1):
                row = self.located(1)
                region = row["locations"][0]["physicalLocation"]["region"]
                if value is None:
                    del region[field]
                else:
                    region[field] = value
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    self.compare(self.problem.replace(b"19", b"0"), rows=[row])
        with self.assertRaises(ValueError):
            self.compare(rows=[result(self.path, "unused", "WARNING", "warning")])

    def test_only_utf16_columns_are_comparable_to_ide_offsets(self):
        native = report("JVM", ["unused"], [self.located()])
        native["runs"][0]["columnKind"] = "utf16CodeUnits"
        self.assertEqual(1, self.compare(native=native))
        for kind in ("unicodeCodePoints", "", None, 1):
            native["runs"][0]["columnKind"] = kind
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.compare(native=native)

    def test_require_the_original_sarif_and_all_normalized_fields(self):
        failed = report("JVM", ["unused"], [self.located()])
        failed["runs"][0]["invocations"][0]["exitCode"] = 1
        for native in (None, {}, failed, report("JVM", ["unused"], [])):
            with self.subTest(native=native), self.assertRaises(ValueError):
                self.compare(native=native)
        finding = qodana.occurrence(self.located())
        with self.assertRaises(ValueError):
            self.compare(findings=[dict(finding, context=digest(b"other"))])
        with self.assertRaises(ValueError):
            self.compare(findings=[finding, finding])

    def test_combine_native_files_without_using_filenames_as_rule_ids(self):
        xml = b"<problems>" + self.problem + b"</problems>"
        exports = {"unused.xml": xml, "Other.xml": xml.replace(b"unused", b"Other")}
        rows = [self.located(rule="Other"), self.located()]
        self.assertEqual(2, self.compare(exports=exports, rows=rows))
        exports["Other.xml"] = xml
        with self.assertRaises(ValueError):
            self.compare(exports=exports, rows=rows)

    def test_incomplete_or_failed_inspection(self):
        for code in (1, False, "0"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                self.compare(exit_code=code)
        for log in ("Done.", self.log.replace("Project Default", "Other"), self.log.replace("Done.", ""),
                    self.log + "unfinished", "temurin-25 not found\n" + self.log, "Invalid JDK\n" + self.log,
                    "SDK is not configured\n" + self.log, "Inspection failed\n" + self.log,
                    "IllegalStateException\n" + self.log, self.log * 2):
            with self.subTest(log=log), self.assertRaises(ValueError):
                self.compare(log=log)

    def test_completion_cannot_override_a_previous_failure(self):
        for message in ("Inspection timed out", "Inspection canceled", "Inspection cancelled",
                        "Inspection interrupted", "Inspection stopped", "Inspection terminated",
                        "Inspection skipped", "Inspection has errors",
                        "JDK is not valid", "Inspection incomplete", "Inspection timeout",
                        "INSPECTION TIMED OUT", "Inspection did not complete", "SDK is not a valid SDK"):
            with self.subTest(message=message), self.assertRaises(ValueError):
                self.compare(log=message + "\n" + self.log)

    def test_malformed_or_divergent_diagnostics(self):
        for problem in (b"", b"<problem>", b"<unexpected/>", self.problem * 2,
                        self.problem.replace(b"</file>", b"<other/></file>"),
                        self.problem.replace(b"src/", b"other/"), self.problem.replace(b"unused", b"other"),
                        self.problem.replace(b"WARNING", b"ERROR"), self.problem.replace(b"WARNING", b"unknown"),
                        self.problem.replace(b' id="unused"', b"")):
            with self.subTest(problem=problem), self.assertRaises(ValueError):
                self.compare(problem)
        with self.assertRaises(ValueError):
            self.compare(b"", rows=[])
        with self.assertRaises(ValueError):
            self.compare(findings=[dict(path="other/Example.java", rule="unused", severity="warning")])


class LocalEvidence(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.manifest = Path(private.name) / "inventory.json"
        self.files = {"A.java": "abc", "test.py": "def", "app.ts": "ghi"}
        self.expected = dict(revision="a" * 40, fingerprint=diagnostics.fingerprint(self.files))
        self.profile = digest(Path(qodana.PROFILE).read_bytes().replace(b"\r\n", b"\n"))
        self.plan = dict(self.expected, profile=self.profile, complete=True, sources=[],
                         required={"A.java": ["Unused", "JvmTaintAnalysis"], "test.py": ["PyUnusedLocal"],
                                   "app.ts": ["JSUnusedLocalSymbols"]},
                         ideRequired={"A.java": ["JvmTaintAnalysis"], "app.ts": ["JSUnusedLocalSymbols"]})
        self.java = self.linter("JVM", "A.java", "Unused")
        self.python = self.linter("Python", "test.py", "PyUnusedLocal")
        self.ide = dict(self.expected, tool="jetbrains", version="263", profile=self.profile,
                        scope="all-project-sources", command="inspect jetbrains", durationMs=10,
                        complete=True, covered=["A.java", "app.ts"], findings=[])
        self.add_source("ide", "jetbrains", deepcopy(self.plan["ideRequired"]), self.ide)

    def add_source(self, kind, engine, covered, data):
        name = engine + ".json"
        source = dict(kind=kind, engine=engine, version="263", file=name, complete=True,
                      exitCode=0, durationMs=10, command=f"inspect {engine}", covered=covered)
        self.plan["sources"].append(source)
        self.store(source, data)

    def store(self, source, data):
        raw = encode(data)
        source["sha256"] = digest(raw)
        self.manifest.with_name(source["file"]).write_bytes(raw)

    def linter(self, engine, path, rule):
        data = report(engine, [rule], [])
        self.add_source("qodana", engine, {path: [rule]}, data)
        return data

    def approve(self):
        raw = encode(self.plan)
        self.manifest.write_bytes(raw)
        return digest(raw)

    def convert(self):
        return qodana.normalize(self.manifest, self.approve(), self.files, self.expected)

    def test_clean_and_defective_reports_preserve_multiplicity_and_weak_findings(self):
        clean = self.convert()
        self.assertEqual([], clean["findings"])
        self.assertEqual(sorted(self.files), clean["covered"])
        self.assertEqual(30, clean["durationMs"])
        spec = review.requirements({"incompleteAxe": 0}, {"candidate": (self.expected["revision"], self.files)})
        review.normalized(clean, spec["reports"]["candidate"]["jetbrains"], {})
        self.assertEqual(["inspect JVM", "inspect Python", "inspect jetbrains"], json.loads(clean["command"]))
        self.java["runs"][0]["results"] = [result("A.java", "Unused", "WEAK WARNING", "note")] * 2
        self.java["runs"][0]["properties"]["qodanaNewResultSummary"] = dict(total=2, moderate=2)
        self.python["runs"][0]["results"] = [result("test.py", "PyUnusedLocal", "WARNING", "warning")]
        self.python["runs"][0]["properties"]["qodanaNewResultSummary"] = dict(total=1, high=1)
        self.ide["findings"] = [dict(path="app.ts", rule="JSUnusedLocalSymbols", symbol="main",
                                    context=digest(b"main"), severity="error")]
        for source, data in zip(self.plan["sources"], (self.java, self.python, self.ide), strict=True):
            self.store(source, data)
        defective = self.convert()
        self.assertNotIn(b"private", encode(defective))
        before, after = [diagnostics.group_findings(data, self.expected, self.files, {})[1]
                         for data in (clean, defective)]
        new = diagnostics.classify(before, after)["new"]
        self.assertCountEqual([row["severity"] for row in new], ["weak", "weak", "warning", "error"])

    def test_incompatible_ide_scope_or_execution_metadata(self):
        for changes in (dict(scope="single-file"), dict(command=" "), dict(command="other"), dict(durationMs=0)):
            with self.subTest(changes=changes), self.assertRaises((ValueError, KeyError)):
                self.store(self.plan["sources"][2], dict(self.ide, **changes))
                self.convert()

    def test_missing_coverage_and_invalid_ide_substitution(self):
        sources = self.plan["sources"]
        with self.assertRaises(ValueError):
            self.plan["sources"] = sources[:2]
            self.convert()
        self.plan["sources"] = sources
        self.java["runs"][0]["tool"]["driver"]["rules"].append(dict(id="JvmTaintAnalysis"))
        self.store(sources[0], self.java)
        sources[0]["covered"]["A.java"].append("JvmTaintAnalysis")
        del sources[2]["covered"]["A.java"]
        self.ide["covered"] = ["app.ts"]
        self.store(sources[2], self.ide)
        with self.assertRaises(ValueError):
            self.convert()

    def test_missing_rule_unknown_severity_and_partial_execution(self):
        for changes in (dict(tool=dict(driver=dict(name="JVM", version="263", rules=[]))),
                        dict(results=[result("A.java", "Unused", "unknown", "note")]),
                        dict(results=[result("A.java", "Unused", "ERROR", "note")]),
                        dict(properties={**self.java["runs"][0]["properties"], "qodana.sanity.results": [{}]}),
                        dict(properties=dict(self.java["runs"][0]["properties"], configProfile="starter")),
                        dict(invocations=[]),
                        dict(invocations=[dict(executionSuccessful=True, exitCode=137)]),
                        dict(invocations=[dict(executionSuccessful=False, exitCode=0)]),
                        dict(invocations=[dict(executionSuccessful=True, exitCode=0, toolExecutionNotifications=[{}])])):
            with self.subTest(changes=changes), self.assertRaises((ValueError, KeyError)):
                data = deepcopy(self.java)
                data["runs"][0].update(changes)
                if changes.get("results"):
                    data["runs"][0]["properties"]["qodanaNewResultSummary"] = dict(total=1, moderate=1)
                self.store(self.plan["sources"][0], data)
                self.convert()

    def test_partial_or_filtered_sarif_cannot_certify_clean_results(self):
        source = self.plan["sources"][0]
        for changes in (dict(qodanaNewResultSummary=dict(total=1, high=1)),
                        dict(qodanaNewResultSummary=dict(total=False)),
                        dict(qodanaNewResultSummary=None), dict(baselineSource="FILE")):
            with self.subTest(changes=changes), self.assertRaises((ValueError, KeyError)):
                data = deepcopy(self.java)
                data["runs"][0]["properties"].update(changes)
                self.store(source, data)
                self.convert()

    def test_mismatched_counters_external_results_and_disabled_rules(self):
        source = self.plan["sources"][0]
        run = self.java["runs"][0]
        run["artifacts"] = [dict(roles=["analysisTarget"], location=dict(uri="A.java"))]
        run["results"] = [result("A.java", "Unused", "WARNING", "warning")]
        run["properties"]["qodanaNewResultSummary"] = dict(total=1, high=1)
        self.store(source, self.java)
        self.assertEqual(1, len(self.convert()["findings"]))
        descriptor = run["tool"]["extensions"][0]["rules"][0]
        for target, changes in (
                (run["properties"], dict(qodanaNewResultSummary=dict(total=1, moderate=1))),
                (run, dict(externalPropertyFileReferences=dict(results=[dict(itemCount=1)]))),
                (run, dict(artifacts=[dict(roles=["analysisTarget"], location=dict(uri="Other.java"))])),
                (descriptor, dict(defaultConfiguration=dict(enabled=False))),
                (run["results"][0], dict(baselineState="absent")),
                (run["results"][0], dict(suppressions=[dict(kind="external")]))):
            with self.subTest(changes=changes), patch.dict(target, changes), self.assertRaises(ValueError):
                self.store(source, self.java)
                self.convert()

    def test_incomplete_or_stale_inventory(self):
        for changes in (dict(complete=False), dict(fingerprint="stale"), dict(profile="other"),
                        dict(required={"A.java": ["Unused"]})):
            with self.subTest(changes=changes), patch.dict(self.plan, changes), self.assertRaises(ValueError):
                self.convert()
        for changes in (dict(exitCode=137), dict(complete=False), dict(sha256="wrong")):
            with patch.dict(self.plan["sources"][2], changes), self.assertRaises(ValueError):
                self.convert()
        self.ide["complete"] = False
        self.store(self.plan["sources"][2], self.ide)
        with self.assertRaises(ValueError):
            self.convert()

    def run_conversion(self, output):
        args = ["qodana_report", "--target", "master", "--side", "candidate", "--manifest",
                str(self.manifest), "--output", str(output), "--approved", self.approve()]
        snapshot = ({"candidate": self.expected}, {}, self.files)
        with patch("sys.argv", args), patch.object(diagnostics, "snapshot", return_value=snapshot), \
                redirect_stdout(io.StringIO()) as log:
            return qodana.main(), json.loads(log.getvalue())

    def test_disabled_rule_override_leaves_conversion_pending(self):
        output = self.manifest.with_name("normalized.json")
        invocation = self.java["runs"][0]["invocations"][0]
        invocation["ruleConfigurationOverrides"] = [
            dict(descriptor=dict(id="Unused"), configuration=dict(enabled=False))]
        self.store(self.plan["sources"][0], self.java)
        code, message = self.run_conversion(output)
        self.assertEqual((2, "pending"), (code, message["status"]))
        self.assertFalse(output.exists())

    def test_cleanup_failure_reports_publication_and_preserves_output(self):
        output = self.manifest.with_name("normalized.json")
        with patch.object(Path, "unlink", side_effect=PermissionError("private path")):
            code, message = self.run_conversion(output)
        self.assertEqual((0, "converted"), (code, message["status"]))
        self.assertEqual("temporary-cleanup-failed", message["warning"])
        self.assertEqual(encode(self.convert()), output.read_bytes())
        self.assertEqual(2, self.run_conversion(output)[0])
        self.assertEqual(encode(self.convert()), output.read_bytes())

    def test_concurrent_publications_keep_one_complete_report(self):
        output = self.manifest.with_name("normalized.json")
        initial = set(output.parent.iterdir())
        barrier = Barrier(2, timeout=10)

        def publish(report):
            barrier.wait()
            try:
                qodana.write_report(output, report)
                return report
            except FileExistsError:
                return None

        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(publish, [{"id": 1}, {"id": 2}]))
        winner, = [report for report in results if report is not None]
        self.assertEqual(encode(winner), output.read_bytes())
        self.assertEqual(initial | {output}, set(output.parent.iterdir()))

    def test_cli_fails_closed_and_can_resume_without_overwriting(self):
        output = self.manifest.with_name("normalized.json")
        args = ["qodana_report", "--target", "master", "--side", "candidate", "--manifest",
                str(self.manifest), "--output", str(output), "--approved", self.approve()]
        snapshot = ({"candidate": self.expected}, {}, self.files)
        raw = self.manifest.with_name("JVM.json")
        with patch("sys.argv", args), patch.object(diagnostics, "snapshot", return_value=snapshot), \
                redirect_stdout(io.StringIO()) as log:
            raw.write_bytes(raw.read_bytes()[:-1])
            self.assertEqual(2, qodana.main())
            self.assertFalse(output.exists())
            self.store(self.plan["sources"][0], self.java)
            self.assertEqual(0, qodana.main())
            self.assertEqual(self.convert(), diagnostics.read_report(output))
            self.assertEqual(2, qodana.main())
            self.assertNotIn(str(output), log.getvalue())

    def test_failed_conversion_leaves_no_partial_file_and_allows_retry(self):
        output = self.manifest.with_name("normalized.json")
        args = ["qodana_report", "--target", "master", "--side", "candidate", "--manifest",
                str(self.manifest), "--output", str(output), "--approved", self.approve()]
        initial = set(output.parent.iterdir())

        def disk_full(_report, stream, **_kwargs):
            stream.write("{")
            raise OSError("disk full")

        with patch("sys.argv", args), patch.object(diagnostics, "snapshot") as snapshot, \
                redirect_stdout(io.StringIO()):
            snapshot.side_effect = subprocess.TimeoutExpired("snapshot", 1)
            self.assertEqual(2, qodana.main())
            self.assertEqual(initial, set(output.parent.iterdir()))
            snapshot.side_effect = None
            snapshot.return_value = ({"candidate": self.expected}, {}, self.files)
            with patch.object(json, "dump", side_effect=disk_full):
                self.assertEqual(2, qodana.main())
            self.assertEqual(initial, set(output.parent.iterdir()))
            self.assertEqual(0, qodana.main())
            output.write_bytes(b"existing")
            self.assertEqual(2, qodana.main())
            self.assertEqual(b"existing", output.read_bytes())
            self.assertEqual(initial | {output}, set(output.parent.iterdir()))

    def test_shared_contract_accepts_only_the_same_complete_evidence(self):
        example = Path("docs/stories/contrat-preuves.md").read_text(encoding="utf-8").split("```json")[1]
        proof = json.loads(example.split("```")[0])
        report = encode(self.convert())
        proof.update(reference=self.expected["revision"], inputs=self.expected["fingerprint"],
                     profile=self.profile, report=digest(report))
        sources = self.plan["sources"]
        proof["command"] = digest(encode(sorted(source["command"] for source in sources)))
        proof["tools"] = digest(qodana.tool_versions(sources).encode())
        for field in ("dependencies", "environment", "scope"):
            proof[field] = digest(encode([field, self.plan["sources"]]))
        identity = {key: proof[key] for key in qodana.IDENTITY}
        reusable = partial(qodana.reusable, files=self.files, sources=sources)
        self.assertTrue(reusable(proof, identity, report))
        self.assertFalse(qodana.reusable(proof, identity, report, files=self.files))
        self.assertFalse(qodana.reusable(proof, identity, report, sources=sources))
        self.assertFalse(reusable(proof, identity, report, files={**self.files, "A.java": "changed"}))
        self.assertFalse(reusable(proof, identity, report, sources=[]))
        self.assertFalse(reusable(proof, identity, report, sources=[dict(sources[0], version=" ")]))
        changed_sources = [dict(source, version="264") for source in sources]
        changed = encode(dict(self.convert(), version=qodana.tool_versions(changed_sources)))
        self.assertFalse(reusable(dict(proof, report=digest(changed)), identity, changed, sources=changed_sources))
        for changes in (dict(covered=["A.java"]), dict(covered=sorted([*self.files, "B.java"])),
                        dict(version="other"), dict(profile=digest(b"stale"))):
            with self.subTest(changes=changes):
                raw = encode(dict(self.convert(), **changes))
                self.assertFalse(reusable(dict(proof, report=digest(raw)), identity, raw))
        self.assertFalse(reusable(proof, identity, report[:-1]))
        self.assertFalse(reusable(dict(proof, report=digest(report[:-1])), identity, report[:-1]))
        for invalid in (dict(complete=True), dict(self.convert(), fingerprint="other"),
                        dict(self.convert(), complete=False), dict(self.convert(), scope="single-file"),
                        dict(self.convert(), command="other"), dict(self.convert(), command=" ")):
            raw = encode(invalid)
            self.assertFalse(reusable(dict(proof, report=digest(raw)), identity, raw))
        self.assertFalse(reusable(proof, dict(identity, profile="changed"), report))
        self.assertFalse(reusable(proof, dict(identity, origin="worktree"), report))
        self.assertFalse(reusable(dict(proof, status="pending"), identity, report))
        self.assertFalse(reusable(dict(proof, complete=False), identity, report))
        del proof["report"]
        self.assertFalse(reusable(proof, identity, report))
