"""Replay approved host observations without consulting a live system."""

from collections import Counter, defaultdict
import hashlib
import json
import re

from .source import valid_ref, valid_sha

# Memory and temporary storage budgets in GiB per container.
LIMITS = {"runner": (8, 10), "app": (5, 8), "browser": (3, 2)}
MEASURES = ("detectionMs", "maxPerBranch", "maxTotal", "residualResources",
            "leakedMarkers", "crossAccess", "saturationEvents")
IDENTITY = ("attempt", "ref", "requestedSha", "agent", "job", "build")


class Missing(ValueError):
    """No observation was supplied."""


class Incomplete(ValueError):
    """Observations are partial or inconsistent."""


def require(condition):
    if not condition:
        raise Incomplete("Incomplete or inconsistent observations")


def fields(item, *keys):
    require(isinstance(item, dict) and item.keys() == set(keys))


def number(value):
    require(type(value) is int and value >= 0)
    return value


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def template(context):
    return dict(version=1, contextSha256=digest(context), attempts=[], isolation=[],
                monitoring=dict(host=None, engine=None))


def saturated(role, memory_bytes, tmp_kib):
    memory, temporary = LIMITS[role]
    return memory_bytes >= memory * 2 ** 30 or tmp_kib >= temporary * 2 ** 20


def occupancy(attempts):
    events = []
    for item in attempts:
        start, end = number(item["startMs"]), number(item["endMs"])
        require(start < end)
        for at, delta in ((start, 1), (end, -1)):
            events.append((at, delta, item["ref"], item["agent"]))
    branches, agents = Counter(), Counter()
    total = peak = per_branch = per_agent = 0
    for _, delta, ref, agent in sorted(events):  # Releases precede admissions at equal timestamps.
        branches[ref] += delta
        agents[agent] += delta
        total += delta
        peak = max(peak, total)
        per_branch = max(per_branch, branches[ref])
        per_agent = max(per_agent, agents[agent])
    # An over-capacity batch already fails on its measured peaks.
    require(per_agent <= 1 or peak > 2)
    return per_branch, peak


def resources(item, containers):
    roles = set()
    incidents = 0
    require(isinstance(item["containers"], list))
    for container in item["containers"]:
        fields(container, "id", "role", "samples")
        key, role, samples = container["id"], container["role"], container["samples"]
        require(re.fullmatch("[a-f0-9]{64}", key) and key not in containers and role in LIMITS)
        require(isinstance(samples, list) and len(samples) >= 2)
        previous = item["startMs"] - 1
        for sample in samples:
            fields(sample, "atMs", "memoryBytes", "tmpKiB")
            at = number(sample["atMs"])
            require(previous < at < item["endMs"])
            previous = at
            incidents += saturated(role, number(sample["memoryBytes"]), number(sample["tmpKiB"]))
        containers[key] = (item["attempt"], role, samples[0]["atMs"], previous)
        roles.add(role)
    require(roles == LIMITS.keys())
    return incidents


def isolation(pairs, containers, by_id, candidate):
    require(isinstance(pairs, list))
    roles_by_witness = defaultdict(set)
    incidents = 0
    for pair in pairs:
        fields(pair, "atMs", "candidate", "peer", "candidateReadsPeer", "peerReadsCandidate",
               "candidateReadsOwn", "peerReadsOwn")
        require(pair["candidateReadsOwn"] is True and pair["peerReadsOwn"] is True)
        at = number(pair["atMs"])
        left, role, start, end = containers[pair["candidate"]]
        right, other, begin, finish = containers[pair["peer"]]
        require(left == candidate and role == other and by_id[left]["ref"] != by_id[right]["ref"])
        require(by_id[left]["agent"] != by_id[right]["agent"])
        require(max(start, begin) <= at <= min(end, finish))
        for key in ("candidateReadsPeer", "peerReadsCandidate"):
            require(type(pair[key]) is bool)
            incidents += pair[key]
        roles_by_witness[right].add(role)
    require(any(roles == LIMITS.keys() for roles in roles_by_witness.values()))
    return incidents


def monitoring(windows, attempts):
    fields(windows, "host", "engine")
    start = min(item["startMs"] for item in attempts)
    end = max(item["endMs"] for item in attempts)
    incidents = 0
    for window in windows.values():
        fields(window, "startMs", "endMs", "complete", "saturationsMs")
        begin, finish = number(window["startMs"]), number(window["endMs"])
        require(begin <= start and finish >= end and window["complete"] is True)
        events = window["saturationsMs"]
        require(isinstance(events, list) and all(begin <= number(at) < finish for at in events))
        incidents += len(events)
    return incidents


def replay(block, context):
    expected = template(context)
    if block is None or block == expected:
        raise Missing("Missing observations")
    fields(block, *expected)
    require(number(block["version"]) == 1 and block["contextSha256"] == expected["contextSha256"])
    require(re.fullmatch("[a-f0-9]{64}", context["installationSha256"]))
    attempts = block["attempts"]
    require(isinstance(attempts, list) and len(attempts) >= 2)
    by_id, containers, builds = {}, {}, set()
    incidents = 0
    for item in attempts:
        fields(item, *IDENTITY, "startMs", "endMs", "containers")
        key = item["attempt"]
        require(re.fullmatch("[a-f0-9]{32}", key) and key not in by_id)
        require(valid_ref(item["ref"]) and valid_sha(item["requestedSha"]) and item["agent"] in ("agent1", "agent2"))
        build = (item["job"], number(item["build"]))
        require(re.fullmatch("[A-Za-z0-9_-]{1,64}", item["job"]) and item["build"] > 0 and build not in builds)
        builds.add(build)
        by_id[key] = item
    candidate = context["attempt"]
    require(candidate in by_id and number(context["build"]) > 0)
    require(all(by_id[candidate][key] == context[key] for key in IDENTITY))
    per_branch, peak = occupancy(attempts)
    begin = number(context["timestampMs"])
    require(0 < begin <= by_id[candidate]["startMs"])
    require(by_id[candidate]["endMs"] <= begin + number(context["durationMs"]))
    for item in attempts:
        incidents += resources(item, containers)
    incidents += monitoring(block["monitoring"], attempts)
    return dict(maxPerBranch=per_branch, maxTotal=peak, saturationEvents=incidents,
                crossAccess=isolation(block["isolation"], containers, by_id, candidate))


def passed(document, context):
    try:
        observed = replay(document.get("observations"), context)
        measures = document["measurements"]
        fields(measures, *MEASURES)
        for value in measures.values():
            number(value)
        require(all(measures[key] == value for key, value in observed.items()))
        return (measures["maxPerBranch"] <= 1 and measures["maxTotal"] <= 2
                and not any(measures[key] for key in ("residualResources", "leakedMarkers",
                                                      "crossAccess", "saturationEvents")))
    except (KeyError, TypeError, AttributeError):
        raise Incomplete("Incomplete or inconsistent observations") from None
