"""Synthetic, offline promotion evidence. Never use these records for delivery."""

from contextlib import nullcontext
from copy import deepcopy
import hashlib
from io import BytesIO
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from . import observations, promotion, review


def synthetic_context():
    return dict(attempt="1" * 32, ref="refs/heads/main", requestedSha="b" * 40, agent="agent1",
                job="review", build=7, timestampMs=90, durationMs=10000,
                installationSha256="a" * 64, incompleteAxe=0)


def simulate_observations(document, home=None):
    context = document["context"]
    block = observations.template(context)
    candidate = {key: context[key] for key in observations.IDENTITY}
    start = context["timestampMs"]
    peer = dict(attempt="2" * 32, ref="refs/heads/witness", requestedSha="c" * 40,
                job="iacockpit-branches", build=99999, agent="agent2" if candidate["agent"] == "agent1" else "agent1")
    for index, item in enumerate((candidate, peer)):
        item.update(startMs=start + 10, endMs=start + 110, containers=[])
        for offset, role in enumerate(observations.LIMITS):
            samples = [dict(atMs=start + at, memoryBytes=1, tmpKiB=2) for at in (20, 100)]
            item["containers"].append(dict(id=str(3 * index + offset) * 64, role=role, samples=samples))
        block["attempts"].append(item)
    for left, right in zip(candidate["containers"], peer["containers"], strict=True):
        block["isolation"].append(dict(candidate=left["id"], peer=right["id"], atMs=start + 60,
                                       candidateReadsOwn=True, peerReadsOwn=True,
                                       candidateReadsPeer=False, peerReadsCandidate=False))
    for key in block["monitoring"]:
        block["monitoring"][key] = dict(startMs=start, endMs=start + 120, complete=True, saturationsMs=[])
    document["observations"] = block
    document["measurements"] = dict(detectionMs=20, maxPerBranch=1, maxTotal=2, residualResources=0,
                                    leakedMarkers=0, crossAccess=0, saturationEvents=0)
    if home:
        folder = home / "observations"
        folder.mkdir(exist_ok=True)
        (folder / (candidate["attempt"] + ".json")).write_text(json.dumps(block), encoding="utf-8")


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.context = dict(synthetic_context(), job="review", build=7, pipeline="027", phase="source",
                            targetSha="", testedSha="b" * 40, parents=[], policy="errors-v1",
                            packageSha256="d" * 64, manifestSha256="e" * 64, referenceExemption=review.NO_TARGET)
        self.snapshots = {"candidate": ("b" * 40, {"src/java/Test.java": "a" * 40, "web/src/a.ts": "b" * 40})}
        self.document = review.requirements(self.context, self.snapshots)
        reports = self.document["reports"]["candidate"]
        del reports["jetbrains"]
        for report in reports.values():
            report.update(command="synthetic", durationMs=8, complete=True, findings=[], profile="a" * 64)
        self.document["manual"].update(dict.fromkeys(review.OPTIONAL_CHECKS, "PASS"))
        simulate_observations(self.document)
        self.block = self.document["observations"]
        self.left, self.right = self.block["attempts"]
        self.measures = self.document["measurements"]
        self.row = dict(id=self.context["attempt"])
        self.db = Mock()
        self.db.execute.return_value.fetchone.return_value = self.row
        self.registry = Mock(config=SimpleNamespace(state=Path("synthetic/state"), origin=None))
        self.registry.transaction.return_value = nullcontext(self.db)
        for name, result in (("_verified_inputs", (self.context, self.snapshots)), ("tips", None)):
            self.enterContext(patch.object(promotion, name, return_value=result))

    def decision(self, host=None, approved=None):
        raw = json.dumps(self.document).encode()
        collected = json.dumps(self.document.get("observations")).encode() if host is None else host
        with (patch.object(review, "archive_file", side_effect=[BytesIO(raw), BytesIO(collected)]),
              patch.object(promotion, "installation", return_value=self.context["installationSha256"]),
              patch.object(Path, "is_symlink", return_value=False), patch.object(Path, "is_junction", return_value=False)):
            return promotion.decision(self.registry, self.row, approved or hashlib.sha256(raw).hexdigest())

    def test_decision_and_missing_observations(self):
        result, details = self.decision()
        self.assertEqual(result, "PASS")
        self.assertEqual(json.loads(details)["observationsSha256"], observations.digest(self.block))
        self.assertNotIn(self.right["attempt"], details)
        self.assertNotIn("installationSha256", details)
        self.assertEqual(self.decision(approved="0" * 64)[0], "BLOCKED")
        for build, ref in ((7, "refs/heads/pr-78"), (11, "refs/heads/master")):
            with (self.subTest(build=build), patch.dict(self.document), patch.dict(self.measures, maxTotal=1),
                  patch.dict(self.context, build=build, ref=ref), patch.dict(self.document, context=self.context)):
                self.document.pop("observations")
                self.assertEqual(self.decision(), ("BLOCKED", "Missing observations"))
                simulate_observations(self.document)
                del self.document["observations"]["attempts"][0]["containers"][0]["samples"][0]["tmpKiB"]
                self.assertEqual(self.decision()[0], "BLOCKED")
        self.block["isolation"].pop()
        self.assertEqual(self.decision(), ("BLOCKED", "Incomplete or inconsistent observations"))

    def test_substitutions_and_diagnostics(self):
        for key in self.context:
            with self.subTest(key=key), patch.dict(self.document["context"], {key: "PRIVATE_MARKER"}):
                self.assertEqual(self.decision()[0], "BLOCKED")
        for key in observations.IDENTITY:
            with self.subTest(key=key), patch.dict(self.left, {key: "PRIVATE_MARKER"}):
                result, details = self.decision()
                self.assertEqual(result, "BLOCKED")
                self.assertNotIn("PRIVATE_MARKER", details)
        with patch.dict(self.context, packageSha256="f" * 64), patch.dict(self.document, context=self.context):
            self.assertEqual(self.decision()[0], "BLOCKED")
        for raw in (b"{}", b'{"a":0,"a":0}', b"PRIVATE_MARKER"):
            self.assertEqual(self.decision(host=raw)[0], "BLOCKED")
        self.db.execute.return_value.fetchone.return_value = dict(id="3" * 32)
        self.assertEqual(self.decision()[0], "BLOCKED")

    def test_identity_types_coverage_and_time(self):
        pair = self.block["isolation"][0]
        container = self.left["containers"][0]
        samples = container["samples"]
        for target, change in (
                (self.block, dict(version=True)), (self.block, dict(version=2)), (self.block, dict(extra=0)),
                (self.right, dict(attempt=self.left["attempt"])), (self.right, dict(ref=self.left["ref"])),
                (self.right, dict(job=self.left["job"], build=self.left["build"])),
                (self.right, dict(agent=self.left["agent"])), (self.right, dict(startMs=200, endMs=300)),
                (self.right, dict(containers=self.right["containers"][1:])),
                (self.left, dict(startMs=True)), (self.left, dict(endMs=190)),
                (pair, dict(peer=pair["candidate"])), (pair, dict(atMs=191)),
                (pair, dict(candidateReadsPeer=0)), (pair, dict(peerReadsCandidate=None)),
                (pair, dict(candidateReadsOwn=False)), (pair, dict(peerReadsOwn=None)),
                (container, dict(samples=samples[:1])), (container, dict(id=pair["peer"])),
                (samples[0], dict(atMs=190)), (samples[0], dict(tmpKiB=False)),
                (samples[0], dict(memoryBytes=-1)), (samples[0], dict(memoryBytes=1.5)),
                (self.measures, dict(crossAccess=False)), (self.measures, dict(maxTotal=1)),
                (self.block["monitoring"]["host"], dict(startMs=101)),
                (self.block["monitoring"]["engine"], dict(complete=False))):
            with self.subTest(change=change), patch.dict(target, change):
                self.assertEqual(self.decision()[0], "BLOCKED")

    def test_successive_witnesses_cannot_split_isolation_roles(self):
        second = deepcopy(self.right)
        second.update(attempt="3" * 32, build=100000, startMs=150)
        self.right["endMs"] = 150
        self.block["attempts"].append(second)
        for index, container in enumerate(second["containers"]):
            container["id"] = str(6 + index) * 64
            container["samples"][0]["atMs"] = 160
            self.right["containers"][index]["samples"][1]["atMs"] = 140
        checks = self.block["isolation"]
        for check in checks:
            check["atMs"] = 130
        browser = checks.pop()
        checks.append(dict(browser, peer=second["containers"][2]["id"], atMs=170))
        self.assertEqual(self.decision()[0], "BLOCKED")

        checks.insert(2, browser)
        self.assertEqual(self.decision()[0], "PASS")
        checks[-1]["peerReadsCandidate"] = True
        self.assertEqual(self.decision()[0], "BLOCKED")
        self.measures["crossAccess"] = 1
        self.assertEqual(self.decision()[0], "FAIL")

    def test_shifted_collection(self):
        with patch.dict(self.document["context"], timestampMs=20000):
            simulate_observations(self.document)
        self.document["observations"]["contextSha256"] = observations.digest(self.context)
        self.assertEqual(self.decision()[0], "BLOCKED")

    def test_host_binding(self):
        config = SimpleNamespace(state=Path("synthetic/state"), key="repo", alias="iacockpit", port=8081)
        with (patch.object(Path, "is_symlink", return_value=False), patch.object(Path, "is_junction", return_value=False),
              patch.object(promotion, "archive_file", side_effect=[BytesIO(marker * 32)
                                                                   for marker in (b"a", b"b", b"a", b"x")])):
            initial = promotion.installation(config)
            self.assertNotEqual(initial, promotion.installation(config))
            config.port += 1
            self.assertNotEqual(initial, promotion.installation(config))
            with self.assertRaises(ValueError):
                promotion.installation(config)

    def test_terminal_window_and_historical_duration(self):
        row = dict(id=self.row["id"], repo="fixture", ref=self.left["ref"], sha=self.left["requestedSha"],
                   pipeline="027", target_ref="", target_sha="", parent=None, job="review",
                   url="synthetic/job/review/7/", status="finished", result="SUCCESS")
        parameters = [dict(name=k, value=v) for k, v in promotion.parameters(row).items()]
        build = dict(number=7, result="SUCCESS", building=False, duration=10000, timestamp=90,
                     description=f"027 qualified {row['id']} digest", actions=[dict(parameters=parameters)])
        self.registry.client.url = "synthetic"
        self.registry.client.query.return_value = build
        args = (self.registry, row, self.context, "digest")
        self.assertEqual(promotion.terminal(*args, include_window=True), (90, 10000))
        self.assertIn("timestamp", self.registry.client.query.call_args.args[0])
        build["timestamp"] = True
        with self.assertRaises(ValueError):
            promotion.terminal(*args, include_window=True)
        del build["timestamp"]
        self.assertEqual(promotion.terminal(*args), 10000)

    def test_measured_failures_and_hidden_incidents(self):
        for key in ("candidateReadsPeer", "peerReadsCandidate"):
            with patch.dict(self.block["isolation"][1], {key: True}):
                self.assertEqual(self.decision()[0], "BLOCKED")
                with patch.dict(self.measures, crossAccess=1):
                    self.assertEqual(self.decision()[0], "FAIL")
        for window in self.block["monitoring"].values():
            with patch.dict(window, saturationsMs=[115]), patch.dict(self.measures, saturationEvents=1):
                self.assertEqual(self.decision()[0], "FAIL")
        for attempt in (self.left, self.right):
            for container in attempt["containers"]:
                role = container["role"]
                memory, tmp = observations.LIMITS[role]
                for key, threshold in (("memoryBytes", memory << 30), ("tmpKiB", tmp << 20)):
                    for sample in container["samples"]:
                        with self.subTest(role=role, key=key), patch.dict(sample, {key: threshold - 1}):
                            self.assertEqual(self.decision()[0], "PASS")
                            sample[key] += 1
                            self.assertEqual(self.decision()[0], "BLOCKED")
                            with patch.dict(self.measures, saturationEvents=1):
                                self.assertEqual(self.decision()[0], "FAIL")

    def test_half_open_intervals_and_branch_limit(self):
        extra = deepcopy(self.left)
        extra.update(attempt="4" * 32, build=8, startMs=200, endMs=300)
        for index, container in enumerate(extra["containers"]):
            container["id"] = str(6 + index) * 64
            for sample in container["samples"]:
                sample["atMs"] += 100
        self.block["attempts"].append(extra)
        for window in self.block["monitoring"].values():
            window["endMs"] = 300
        self.assertEqual(self.decision()[0], "PASS")
        extra["startMs"] -= 1
        self.measures.update(maxTotal=3, maxPerBranch=2)
        self.assertEqual(self.decision()[0], "FAIL")
