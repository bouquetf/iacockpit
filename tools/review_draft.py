"""Reconcile a CI proposal and its observations for review, without approving it."""

import argparse
import json
from pathlib import Path
import re
import subprocess

from ci import review
from tools.diagnostics import unique_object


def inventory(revision):
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Expected a full Git revision")
    raw = subprocess.check_output(["git", "ls-tree", "-r", "-z", revision], cwd=Path(__file__).resolve().parents[1])
    files = {}
    for row in raw.rstrip(b"\0").split(b"\0"):
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("Unsupported Git entry")
        files[name.decode()] = oid.decode("ascii")
    return revision, files


def same_json(left, right):
    """Keep JSON types distinct, including booleans nested in numeric data."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_json(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def reconcile(proposal, replay, candidate, target, attempt):
    context = replay["context"]
    original = proposal["context"]
    if (context["attempt"], context["requestedSha"], context["testedSha"], context["targetSha"]) != (
        attempt, candidate, candidate, target
    ):
        raise ValueError("Unexpected attempt, candidate or target")
    if set(context) - set(original) - {"timestampMs", "installationSha256"} or any(
        key not in context or not same_json(context[key], value) for key, value in original.items()
    ):
        raise ValueError("Conflicting CI contexts")
    if "observations" in proposal and not same_json(proposal["observations"], replay["observations"]):
        raise ValueError("Conflicting observations")
    document = dict(proposal, context=context, observations=replay["observations"])
    snapshots = {"candidate": inventory(candidate), "reference": inventory(target)}
    status, counts = review.compare(document, context, snapshots)
    if status != "PASS":
        raise ValueError("Comparison failed. Review diagnostics and measurements")
    return document, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("proposal", "replay", "output"):
        parser.add_argument(name, type=Path)
    for name in ("candidate", "target", "attempt"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    proposal, replay = (json.loads(p.read_bytes(), object_pairs_hook=unique_object) for p in (args.proposal, args.replay))
    document, counts = reconcile(proposal, replay, args.candidate, args.target, args.attempt)
    data = json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if len(data) > review.REVIEW_LIMIT:
        raise ValueError("Draft exceeds review size limit")
    with args.output.open("xb") as stream:
        stream.write(data)
    print(json.dumps(dict(comparison="PASS", approval="not granted", diagnostics=counts)))


if __name__ == "__main__":
    main()
