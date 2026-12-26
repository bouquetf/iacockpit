"""Plan local validation from trusted, explicit snapshots. Never execute controls."""

import argparse
import json
import sys
from pathlib import Path

if __package__:
    from tools.validation_evidence import Request, encode
    from tools.validation_metrics import digest
    from tools.validation_reservations import coordinate, status
else:
    from validation_evidence import Request, encode
    from validation_metrics import digest
    from validation_reservations import coordinate, status


# Each risk requires a fast check, a targeted integration and external evidence.
RISKS = {
    "application": ("unit", "integration", "runtime"),
    "quality": ("lint", "workflow", "inspection"),
    "tracking": ("links", "documentation", "publication"),
}
SCOPES = {
    "application": ("application", "quality"),
    "quality": ("quality",),
    "tracking": ("tracking", "quality"),
}
CONTROLS = {name for controls in RISKS.values() for name in controls}
METADATA = ("reference", "command", "tools", "profile", "environment")
STATE = Path(__file__).resolve().parents[1] / "build/validation-plan/state.json"


def require(condition):
    if not condition:
        raise ValueError("Invalid input")


def fields(value, names):
    require(isinstance(value, dict) and value.keys() == set(names))


def text(value):
    return isinstance(value, str) and bool(value.strip())


def labels(values):
    require(isinstance(values, list) and all(map(text, values)))
    return set(values)


def snapshot(data, groups, control):
    """Use namespaced files so even identical names across groups stay distinct."""
    inputs = {}
    for group in groups:
        files = data["inputs"][group]
        if files is None:
            return None
        inputs.update({group + "/" + name: content.encode() for name, content in files.items()})
    dependencies = data["dependencies"]
    if dependencies is None or any(data[key] is None for key in METADATA):
        return None
    scope = sorted(groups)
    if scope == sorted(RISKS):
        scope = dict(groups=scope, risks=sorted(labels(data["risks"])))
    return Request.snapshot(
        control=control, origin="worktree", reference=data["reference"],
        inputs=inputs or {"empty": b""},
        dependencies={name: content.encode() for name, content in dependencies.items()},
        command=data["command"].encode(), tools=data["tools"].encode(),
        profile=data["profile"].encode(), environment=data["environment"].encode(),
        scope=encode(scope),
    )


def verified(request, item):
    if not request or not isinstance(item, dict) or item.keys() != {"proof", "report"}:
        return False
    report = item["report"]
    if not text(report) or not request.accepts(item["proof"], report.encode()):
        return False
    expected = dict(control=request.key["control"], complete=True, exit=0)
    try:
        return encode(parse(report)) == encode(expected)
    except ValueError:
        return False


def progress(history, current):
    """Compare stable facts across all attempts, independent of cycle numbers."""
    require(isinstance(history, list))
    known = {}
    for attempt in [*history, current]:
        require(isinstance(attempt, dict))
        changes = set()
        for cause, facts in attempt.items():
            require(text(cause))
            fields(facts, ("evidence", "actions"))
            if cause not in known:
                changes.add("cause")
                known[cause] = {"evidence": set(), "actions": set()}
            for kind, seen in known[cause].items():
                items = labels(facts[kind])
                if items - seen:
                    changes.add(kind)
                seen.update(items)
    return sorted(changes)


def merged_intervals(intervals):
    if intervals is None:
        return None
    require(isinstance(intervals, list))
    for interval in intervals:
        require(isinstance(interval, list) and len(interval) == 2
                and all(type(t) is int and t >= 0 for t in interval)
                and interval[0] <= interval[1])
    merged = []
    for start, stop in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], stop)
        else:
            merged.append([start, stop])
    return merged


def duration(intervals):
    return None if intervals is None else sum(stop - start for start, stop in intervals)


def measures(rows):
    require(isinstance(rows, list))
    result = []
    counts = ("calls", "retries", "avoided", "tokens")
    for row in rows:
        fields(row, ("phase", "source", "elapsed", "waiting", *counts))
        require(row["phase"] in ("review", "fast", "targeted", "final"))
        require(row["source"] in ("observed", "simulated"))
        require(all(row[k] is None or type(row[k]) is int and row[k] >= 0 for k in counts))
        elapsed = merged_intervals(row["elapsed"])
        waiting = merged_intervals(row["waiting"])
        if elapsed is not None and waiting is not None:
            index = 0
            for start, stop in waiting:
                while index < len(elapsed) and elapsed[index][1] < start:
                    index += 1
                require(index < len(elapsed) and elapsed[index][0] <= start and stop <= elapsed[index][1])
        result.append(dict(phase=row["phase"], source=row["source"],
                           elapsed_ms=duration(elapsed), waiting_ms=duration(waiting),
                           **{key: row[key] for key in counts}))
    for source in ("observed", "simulated"):
        phases = [row for row in rows if row["source"] == source]
        if not phases:
            continue
        require(len({row["phase"] for row in phases}) == len(phases))
        totals = dict(phase="cycle", source=source)
        for key in counts:
            values = [row[key] for row in phases]
            totals[key] = None if None in values else sum(values)
        for key in ("elapsed", "waiting"):
            spans = [row[key] for row in phases]
            totals[key + "_ms"] = None if None in spans else duration(merged_intervals(
                [interval for phase in spans for interval in phase]))
        result.append(totals)
    return result


def plan(data):
    fields(data, ("version", "risks", "inputs", "dependencies", *METADATA,
                  "proofs", "reviewed", "frozen", "agreement", "budget",
                  "history", "current", "measurements", "unavailable"))
    require(type(data["version"]) is int and data["version"] == 1)
    require(all(type(data[key]) is bool for key in ("frozen", "agreement", "budget")))
    require(data["reviewed"] is None or text(data["reviewed"]))
    require(all(data[key] is None or text(data[key]) for key in METADATA))
    fields(data["inputs"], RISKS)
    for files in [*data["inputs"].values(), data["dependencies"]]:
        require(files is None or isinstance(files, dict) and all(
            text(name) and isinstance(content, str) for name, content in files.items()))
    risks = labels(data["risks"])
    full = not risks or not risks <= RISKS.keys()
    active = sorted(RISKS if full else risks)
    require(isinstance(data["proofs"], dict))
    unavailable = labels(data["unavailable"])
    require(data["proofs"].keys() <= CONTROLS and unavailable <= CONTROLS)
    identity = {key: data[key] for key in ("inputs", "dependencies", *METADATA)}
    candidate = digest(encode(dict(identity, risks=sorted(risks))))
    reviewed = data["reviewed"] == candidate
    inventory = {}
    fast, targeted, external = [], [], []
    unknown = []
    reused = []
    blocked = []
    for risk in active:
        inventory[risk] = list(RISKS[risk])
        for control, queue in zip(RISKS[risk], (fast, targeted, external), strict=True):
            request = snapshot(data, RISKS if full else SCOPES[risk], control)
            if request is None:
                unknown.append(control)
            if control in unavailable:
                blocked.append(control)
                if queue is external:
                    external.append(control)
            elif verified(request, data["proofs"].get(control)):
                reused.append(control)
            else:
                queue.append(control)

    changes = progress(data["history"], data["current"])
    pause = [key for key in ("agreement", "budget") if not data[key]]
    if data["current"] and not changes:
        pause.append("await-new-evidence-or-action")
    parallel = fast + ([] if reviewed else ["independent-review"])
    ready = not (pause or parallel or targeted or external or blocked or unknown or data["current"])
    return dict(version=1, candidate=candidate, inventory=inventory, full=full,
                fingerprints={group: digest(encode(files)) if files is not None else None
                              for group, files in data["inputs"].items()},
                unknown=unknown, reused=reused, unavailable=blocked, missing_external=external,
                parallel=[] if pause else parallel,
                targeted=[] if pause or parallel or any(RISKS[r][0] in blocked for r in active) else targeted,
                final_ready=ready and data["frozen"], frozen=data["frozen"],
                open_causes=len(data["current"]), progress=changes, pause=pause,
                measurements=measures(data["measurements"]))


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def parse(raw):
    value = json.loads(raw, object_pairs_hook=unique)
    encode(value)  # Reject non-finite numbers.
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--status", action="store_true")
    choice.add_argument("--retry-after-stop", type=int, metavar="REVISION")
    choice.add_argument("--sync", type=int, metavar="REVISION")
    choice.add_argument("--reserve", type=int, metavar="REVISION")
    args = parser.parse_args()
    try:
        require(args.status == (args.input is None))
        if args.status:
            result = status(STATE)
        else:
            result = plan(parse(args.input.read_text(encoding="utf-8-sig")))
            for operation in ("sync", "reserve", "retry-after-stop"):
                expected = getattr(args, operation.replace("-", "_"))
                if expected is not None:
                    result.update(coordinate(STATE, result, operation, expected))
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ValueError, OSError, RecursionError):
        print("Invalid snapshot, stale request or unavailable state", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
