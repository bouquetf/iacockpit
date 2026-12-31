"""Offline checks for the optional Docker observation path."""

from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

from . import docker_observation as bridge, observations
from .test_observations import simulate_observations, synthetic_context


class DockerObservationTests(unittest.TestCase):
    def setUp(self):
        self.image = "sha256:" + "a" * 64
        first = synthetic_context()
        document = {"context": first}
        simulate_observations(document)
        self.block = document["observations"]
        peer = self.block["attempts"][1]
        self.contexts = (first, dict(first, **{k: peer[k] for k in observations.IDENTITY}))
        self.counters = {ctx["attempt"]: dict(detectionMs=20, residualResources=0, leakedMarkers=0)
                         for ctx in self.contexts}

    def test_explicit_opt_in_and_preflight_before_events(self):
        events, counters = Mock(), Mock()
        config = Mock(port=12345)
        args = config, "target", "left", "right", {}, events, counters
        with patch.object(bridge.observation_host, "ReadRegistry") as registry:
            self.assertIsNone(bridge.observe_pair(*args))
            registry.assert_not_called()
            with patch.object(bridge.observation_host, "check_batch"):
                with self.assertRaises(ValueError):
                    bridge.observe_pair(*args, image="latest")
                with patch.object(bridge, "_replay", side_effect=OSError), self.assertRaises(OSError):
                    bridge.observe_pair(*args, image=self.image)
        events.assert_not_called()
        counters.assert_not_called()

    def test_terminal_get_only(self):
        reader = bridge._BuildReader(Mock(port=12345))
        with patch.object(reader._client, "request", return_value={}) as get:
            for path in ("/job/iacockpit-branches/1/build", "/job/other/1/api/json", "/queue/api/json"):
                with self.assertRaises(ValueError):
                    reader.query(path)
            get.assert_not_called()
            path = ("/job/iacockpit-branches/12/api/json?tree=number,building,result,"
                    "duration,timestamp,description,actions[parameters[name,value]]")
            row = dict(job="iacockpit-branches", url=reader.url + "/job/iacockpit-branches/12/",
                       repo="iacockpit", ref="refs/heads/topic", sha="a" * 40, target_ref="refs/heads/master",
                       target_sha="b" * 40, id="c" * 32, pipeline="027", parent=None, status="finished", result="SUCCESS")
            params = [dict(name=k, value=v) for k, v in bridge.promotion.parameters(row).items()]
            get.return_value = dict(number=12, duration=100, timestamp=20, result="SUCCESS", building=False,
                                    description=f"027 qualified {row['id']} digest", actions=[dict(parameters=params)])
            timing = bridge.promotion.terminal(Mock(client=reader), row, {"build": 12}, "digest", include_window=True)
            self.assertEqual(timing, (20, 100))
            get.assert_called_once_with(path)

    def test_replay_both_directions_without_mutating_originals(self):
        original = deepcopy(self.block)
        with patch.object(bridge, "_replay") as replay:
            documents = bridge.replay_pair(self.image, self.block, self.contexts, self.counters)
        replay.assert_called_once()
        self.assertEqual(self.block, original)
        for ctx in self.contexts:
            self.assertTrue(observations.passed(documents[ctx["attempt"]], ctx))
        with self.assertRaises(ValueError):
            bridge.replay_pair(self.image, self.block, self.contexts[::-1], self.counters)

    def test_missing_or_untrusted_counters_stop_before_docker(self):
        with patch.object(bridge, "_replay") as replay:
            for replacement in ({}, {"crossAccess": 0}, {"leakedMarkers": 1},
                                {"detectionMs": False}, {"residualResources": 1}):
                counters = deepcopy(self.counters)
                second = self.contexts[1]["attempt"]
                if replacement:
                    counters[second].update(replacement)
                else:
                    del counters[second]
                with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                    bridge.replay_pair(self.image, self.block, self.contexts, counters)
            replay.assert_not_called()

    def test_disposable_worker_is_restricted_and_must_answer(self):
        with patch.object(subprocess, "run") as run:
            run.return_value.stdout = b"READY\n"
            bridge._replay(self.image, None)
            args = run.call_args.args[0]
            self.assertTrue({"--read-only", "--pull=never", "--network=none", "--cap-drop=ALL"} <= set(args))
            self.assertTrue(args[args.index("--mount") + 1].endswith("target=/reader,readonly"))
            self.assertIsNone(json.loads(run.call_args.kwargs["input"]))
            with self.assertRaises(ValueError):
                bridge._replay(self.image, [])

    def test_only_reader_sources_are_mounted_and_readable_by_a_different_uid(self):
        def inspect(args, **kwargs):
            mount = Path(args[args.index("--mount") + 1].split("source=")[1].split(",target=")[0])
            self.assertEqual(mount.name, "reader")
            paths = list(mount.rglob("*"))
            self.assertEqual({p.relative_to(mount).as_posix() for p in paths if p.is_file()},
                             {"ci/__init__.py", "ci/observations.py", "ci/source.py", "ci/jenkins/jobs.json"})
            if os.name == "posix":
                self.assertEqual(mount.parent.stat().st_mode & 0o077, 0)
                for path in [mount, *paths]:
                    self.assertEqual(path.stat().st_mode & 0o007, 5 if path.is_dir() else 4)
            return Mock(stdout=b"READY")

        with patch.object(subprocess, "run", side_effect=inspect):
            bridge._replay(self.image, None)

    def test_pair_is_checked_again_after_replay(self):
        rows = [dict(id=ctx["attempt"]) for ctx in self.contexts]
        config, events = Mock(port=12345), Mock()
        counters = Mock(return_value=self.counters)
        with (patch.object(bridge.observation_host, "ReadRegistry") as reader,
              patch.object(bridge.observation_host, "check_batch", return_value="installation"),
              patch.object(bridge.host_collection, "collect_pair", return_value=(self.block, self.contexts, rows)),
              patch.object(bridge.promotion, "local_tips") as tips,
              patch.object(bridge.promotion, "installation", return_value="installation") as installation,
              patch.object(bridge, "_replay") as replay):
            reader.return_value.history.return_value = rows
            args = config, "base", "candidate", "witness", {}, events, counters
            documents = bridge.observe_pair(*args, image=self.image)
            self.assertEqual(set(documents), set(self.counters))
            self.assertEqual(replay.call_count, 2)
            self.assertEqual(tips.call_count, 2)
            counters.assert_called_once_with()
            reader.return_value.history.return_value = rows + [dict(id="unexpected")]
            with self.assertRaises(ValueError):
                bridge.observe_pair(*args, image=self.image)
            reader.return_value.history.return_value = rows
            installation.return_value = "other"
            with self.assertRaises(ValueError):
                bridge.observe_pair(*args, image=self.image)
