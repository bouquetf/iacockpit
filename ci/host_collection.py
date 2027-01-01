"""Read a dedicated two-branch batch from independent, host-owned probes.

Start collect() before admission. Only a trusted host may supply the read-only
registry and the live event stream. The stream covers ALL attempts on the
installation. Supply agent markers, owner-checked samples, verified isolation
readings and gap-free host/engine monitoring intervals in Unix milliseconds.
Keep originals separately. Neither the candidate nor a review document is a
source for events. The caller retains the returned block in private storage.
This module never submits a job, writes a marker or approves a review.
"""

import json
import re
import time

from . import observations, promotion, review
from .observations import fields, number, require
from .source import MASTER, valid_ref, valid_sha


def agent_interval(row, build, console):
    """Extract unique Jenkinsfile markers from a trusted console without retaining it."""
    attempt = row["id"]
    require(re.fullmatch("[a-f0-9]{32}", attempt))
    starts = list(re.finditer(rf"(?m)^Started {attempt} on (agent[12]) at ([0-9]+)\r?$", console))
    ends = list(re.finditer(rf"(?m)^Completed {attempt} at ([0-9]+)\r?$", console))
    require(len(starts) == len(ends) == 1 and starts[0].end() < ends[0].start())
    return dict(kind="interval", attempt=attempt, ref=row["ref"], requestedSha=row["sha"],
                job=row["job"], build=build, agent=starts[0][1],
                startMs=int(starts[0][2]), endMs=int(ends[0][1]))


class Collector:
    """Consume one batch only. Any invalid or unsafe reading ends collection."""

    def __init__(self, installation, target, candidate, witness):
        require(re.fullmatch("[a-f0-9]{64}", installation) and valid_sha(target))
        self.started = time.time_ns() // 1_000_000
        self.installation = installation
        self.target = target
        self.pair = (tuple(candidate), tuple(witness))
        for ref, sha in self.pair:
            require(valid_ref(ref) and ref != MASTER and valid_sha(sha) and len(sha) == len(target))
        require(self.pair[0][0] != self.pair[1][0])
        self.intervals = {}
        self.containers = {}
        self.isolation = []
        self.monitoring = {}
        self.closed = False

    def observe(self, event):
        """Receive a single original reading. Never resume after a rejected event."""
        require(not self.closed)
        self.closed = True
        now = time.time_ns() // 1_000_000
        try:
            require(isinstance(event, dict))
            kind = event["kind"]
            if kind == "monitor":
                fields(event, "kind", "source", "startMs", "endMs", "complete", "saturationsMs")
                source = event["source"]
                require(source in ("host", "engine") and event["complete"] is True)
                require(event["saturationsMs"] == [])
                start, end = number(event["startMs"]), number(event["endMs"])
                require(start < end <= now)
                window = self.monitoring.setdefault(source, dict(startMs=start, endMs=start,
                                                                 complete=True, saturationsMs=[]))
                require(window["endMs"] == start)
                window["endMs"] = end
            elif kind == "interval":
                fields(event, "kind", *observations.IDENTITY, "startMs", "endMs")
                key = event["ref"], event["requestedSha"]
                require(key in self.pair and key not in self.intervals)
                require(self.started <= number(event["startMs"]) < number(event["endMs"]) <= now)
                self.intervals[key] = {k: v for k, v in event.items() if k != "kind"}
            elif kind == "sample":
                fields(event, "kind", "attempt", "role", "id", "atMs", "memoryBytes", "tmpKiB")
                attempt, role, identifier = event["attempt"], event["role"], event["id"]
                require(role in observations.LIMITS and re.fullmatch("[a-f0-9]{64}", identifier))
                require(re.fullmatch("[a-f0-9]{32}", attempt))
                require(self.started <= number(event["atMs"]) <= now)
                require(not observations.saturated(role, number(event["memoryBytes"]), number(event["tmpKiB"])))
                samples = self.containers.setdefault((attempt, role, identifier), [])
                require(not samples or samples[-1]["atMs"] < event["atMs"])
                samples.append({k: event[k] for k in ("atMs", "memoryBytes", "tmpKiB")})
            elif kind == "isolation":
                fields(event, "kind", "candidate", "peer", "atMs", "candidateReadsOwn", "peerReadsOwn",
                       "candidateReadsPeer", "peerReadsCandidate")
                require(self.started <= number(event["atMs"]) <= now)
                require(event["candidateReadsOwn"] is True and event["peerReadsOwn"] is True)
                require(event["candidateReadsPeer"] is False and event["peerReadsCandidate"] is False)
                self.isolation.append({k: v for k, v in event.items() if k != "kind"})
            else:
                raise observations.Incomplete("Unknown host event")
        except (KeyError, TypeError, AttributeError):
            raise observations.Incomplete("Malformed host event") from None
        self.closed = False

    def finish(self, context, peer_context):
        """Bind original events to both verified Jenkins contexts and replay v1."""
        require(not self.closed)
        self.closed = True
        try:
            block = observations.template(context)
            for key, current in zip(self.pair, (context, peer_context), strict=True):
                item = self.intervals[key]
                require(current["installationSha256"] == self.installation)
                require(current["targetRef"] == MASTER and current["targetSha"] == self.target)
                require(current["pipeline"] == "027" and valid_sha(current["testedSha"]))
                require(number(current["build"]) > 0)
                for name in ("packageSha256", "manifestSha256"):
                    require(re.fullmatch("[a-f0-9]{64}", current[name]))
                require(all(current[k] == item[k] for k in observations.IDENTITY))
                begin = number(current["timestampMs"])
                require(self.started <= begin <= item["startMs"])
                require(all(window["startMs"] <= begin for window in self.monitoring.values()))
                finish = begin + number(current["durationMs"])
                require(item["endMs"] <= finish)
                require(all(window["endMs"] >= finish for window in self.monitoring.values()))
                block["attempts"].append(dict(item, containers=[]))
            for (attempt, role, identifier), samples in self.containers.items():
                require(attempt in (context["attempt"], peer_context["attempt"]))
                index = 0 if attempt == context["attempt"] else 1
                block["attempts"][index]["containers"].append(dict(id=identifier, role=role, samples=samples))
            block.update(isolation=self.isolation, monitoring=self.monitoring)
            require(len(json.dumps(block).encode()) <= review.REVIEW_LIMIT)
            measured = observations.replay(block, context)
            require(measured == dict(maxPerBranch=1, maxTotal=2, saturationEvents=0, crossAccess=0))
            return block
        except (KeyError, TypeError, AttributeError):
            raise observations.Incomplete("Incomplete or inconsistent host batch") from None


def collect(registry, target, candidate, witness, events):
    """Collect just the candidate block for existing callers."""
    return collect_pair(registry, target, candidate, witness, events)[0]


def collect_pair(registry, target, candidate, witness, events):
    """Consume live probes on a fresh isolated registry, without synchronizing Git.

    events is a callable opening the approved stream before either admission.
    End the stream only after both jobs finish and all monitors have reported.
    The private host can verify its separate deposit with review.verify_collection.
    """
    collector = Collector(promotion.installation(registry.config), target, candidate, witness)
    require(not registry.history())
    for event in events():
        collector.observe(event)
    rows = registry.history()
    require(len(rows) == 2)
    contexts = {}
    for row in rows:
        key = row["ref"], row["sha"]
        require(key in collector.pair and key not in contexts)
        require(row["target_ref"] == MASTER and row["target_sha"] == target)
        require(row["status"] == "finished" and row["result"] == "SUCCESS")
        detected = int(row["detected"] * 1000)
        require(collector.started <= detected)
        require(all(window["startMs"] <= detected for window in collector.monitoring.values()))
        contexts[key], _ = promotion._verified_inputs(registry, row)
        require(contexts[key]["attempt"] == row["id"])
        require(detected <= number(contexts[key]["timestampMs"]))
    for row in rows:
        promotion.local_tips(registry.config, row)
    require(registry.history() == rows and promotion.installation(registry.config) == collector.installation)
    ordered = tuple(contexts[key] for key in collector.pair)
    return collector.finish(*ordered), ordered, rows
