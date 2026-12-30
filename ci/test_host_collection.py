"""Offline tests. No production monitors, Jenkins service or credentials."""

from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from . import host_collection, observations, promotion, review
from .source import MASTER
from .test_observations import simulate_observations, synthetic_context


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.context = dict(synthetic_context(), durationMs=120, targetRef=MASTER, targetSha="f" * 40,
                            packageSha256="a" * 64, manifestSha256="b" * 64, pipeline="027", testedSha="b" * 40)
        document = {"context": self.context}
        simulate_observations(document)
        self.expected = document["observations"]
        left, right = self.expected["attempts"]
        self.peer = dict(self.context, **{k: right[k] for k in observations.IDENTITY})
        self.peer["testedSha"] = right["requestedSha"]
        self.pair = [(item["ref"], item["requestedSha"]) for item in (left, right)]
        self.events = []
        self.rows = []
        for item in (left, right):
            self.rows.append(dict(id=item["attempt"], ref=item["ref"], sha=item["requestedSha"],
                                  job=item["job"], detected=0.09,
                                  target_ref=MASTER, target_sha=self.context["targetSha"],
                                  status="finished", result="SUCCESS"))
            self.events.append(dict(kind="interval", **{k: v for k, v in item.items() if k != "containers"}))
            for container in item["containers"]:
                for sample in container["samples"]:
                    self.events.append(dict(kind="sample", attempt=item["attempt"],
                                            role=container["role"], id=container["id"], **sample))
        for pair in self.expected["isolation"]:
            self.events.append(dict(kind="isolation", **pair))
        for source, window in self.expected["monitoring"].items():
            self.events.extend([dict(window, kind="monitor", source=source, endMs=155),
                                dict(window, kind="monitor", source=source, startMs=155)])
        self.registry = Mock()
        self.tips = self.enterContext(patch.object(promotion, "local_tips"))
        self.registry.history.side_effect = [[], self.rows, self.rows]
        self.clock = self.enterContext(patch.object(host_collection.time, "time_ns", return_value=80_000_000))
        self.enterContext(patch.object(promotion, "installation", return_value=self.context["installationSha256"]))
        self.verified = self.enterContext(patch.object(promotion, "_verified_inputs",
                                                       side_effect=[(self.context, {}), (self.peer, {})]))

    def stream(self):
        self.clock.return_value = 240_000_000
        yield from self.events

    def collector(self):
        self.clock.return_value = 80_000_000
        return host_collection.Collector(self.context["installationSha256"], self.context["targetSha"], *self.pair)

    def collect(self):
        return host_collection.collect(self.registry, self.context["targetSha"], *self.pair, self.stream)

    def test_extract_only_bound_markers_and_reject_duplicates_or_reversed_order(self):
        row = self.rows[0]
        start = f"Started {row['id']} on agent1 at 100\r\n"
        end = f"Completed {row['id']} at 200\n"
        event = host_collection.agent_interval(row, 7, start + "private console data\n" + end)
        self.assertEqual(event, self.events[0])
        for console in (start, end + start, start + end + end, start.replace(row["id"], "f" * 32) + end):
            with self.assertRaises(observations.Incomplete):
                host_collection.agent_interval(row, 7, console)

    def test_monitoring_must_cover_both_jenkins_finishes_after_agent_completion(self):
        for context in (self.context, self.peer):
            with self.subTest(attempt=context["attempt"]):
                with patch.dict(context, durationMs=121):
                    collector = self.collector()
                    for event in self.stream():
                        collector.observe(event)
                    with self.assertRaises(observations.Incomplete):
                        collector.finish(self.context, self.peer)

    def test_batch_matches_v1_and_can_be_verified_after_independent_deposit(self):
        original = deepcopy(self.events)
        block = self.collect()
        self.assertEqual(self.events, original)
        self.assertEqual(block, self.expected)
        self.assertEqual(self.verified.call_count, 2)
        with (patch.object(review, "archive_file", return_value=BytesIO(json.dumps(block).encode())),
              patch.object(Path, "is_symlink", return_value=False),
              patch.object(Path, "is_junction", return_value=False)):
            review.verify_collection(Path("synthetic"), self.context["attempt"], block)

    def test_saturation_cross_access_and_bad_readings_stop_collection_immediately(self):
        sample = next(event for event in self.events if event["kind"] == "sample")
        pair = next(event for event in self.events if event["kind"] == "isolation")
        for event in (dict(sample, memoryBytes=8 * 2 ** 30), dict(sample, tmpKiB=10 * 2 ** 20),
                      dict(sample, atMs=12), dict(sample, atMs=250), dict(sample, tmpKiB=False),
                      dict(pair, peerReadsCandidate=True), dict(pair, candidateReadsOwn=False),
                      dict(self.events[-1], saturationsMs=[180]), dict(self.events[-1], complete=False),
                      dict(sample, unexpected="private"), {"kind": "absent"}):
            with self.subTest(kind=event["kind"]):
                reader = self.collector()
                self.clock.return_value = 240_000_000
                with self.assertRaises(observations.Incomplete):
                    reader.observe(event)
                with self.assertRaises(observations.Incomplete):
                    reader.observe(sample)

    def test_missing_role_unexpected_attempt_or_partial_monitoring_block_the_batch(self):
        for change in ("role", "attempt", "gap", "end", "missing", "isolation", "duplicate"):
            events = deepcopy(self.events)
            if change == "role":
                events = [event for event in events if event.get("role") != "browser"]
            if change == "attempt":
                events[1]["attempt"] = "9" * 32
            if change == "gap":
                events[-1]["startMs"] += 1
            if change == "end":
                events[-1]["endMs"] = 199
            if change == "missing":
                events = [event for event in events if event.get("source") != "host"]
            if change == "isolation":
                events = [event for event in events if event["kind"] != "isolation"]
            if change == "duplicate":
                events.append(events[0])
            with self.subTest(change=change), self.assertRaises(observations.Incomplete):
                reader = self.collector()
                self.clock.return_value = 240_000_000
                for event in events:
                    reader.observe(event)
                reader.finish(self.context, self.peer)

    def test_stale_context_replaced_witness_and_missing_identity_are_rejected(self):
        for change in (dict(attempt="3" * 32), dict(targetSha="b" * 40), dict(agent="agent1"),
                       dict(installationSha256="a" * 63), dict(timestampMs=50), dict(timestampMs=120),
                       dict(manifestSha256=""), dict(packageSha256=""), dict(durationMs=90)):
            with self.subTest(change=change), self.assertRaises(observations.Incomplete):
                reader = self.collector()
                for event in self.stream():
                    reader.observe(event)
                reader.finish(self.context, dict(self.peer, **change))
        del self.context["installationSha256"]
        with self.assertRaises(observations.Incomplete):
            self.collect()

    def test_changed_witness_tip_without_new_admission_blocks_export(self):
        self.tips.side_effect = [None, ValueError("Changed witness")]
        with self.assertRaisesRegex(ValueError, "Changed witness"):
            self.collect()
        self.tips.assert_called_with(self.registry.config, self.rows[1])

    def test_registry_must_begin_empty_and_end_with_only_the_two_bound_tips(self):
        for history in ([self.rows], [[], self.rows[:1]], [[], self.rows + [self.rows[1]]],
                        [[], [dict(self.rows[0], detected=0.085), self.rows[1]]],
                        [[], [self.rows[0], dict(self.rows[1], detected=0.25)]],
                        [[], [dict(self.rows[0], id="3" * 32), self.rows[1]]],
                        [[], [self.rows[0], dict(self.rows[1], sha="d" * 40)]],
                        [[], [dict(self.rows[0], result="FAILURE"), self.rows[1]]], [[], self.rows, []]):
            self.registry.history.side_effect = history
            self.verified.side_effect = [(self.context, {}), (self.peer, {})]
            self.clock.return_value = 80_000_000
            with self.subTest(reads=len(history)), self.assertRaises(observations.Incomplete):
                self.collect()
