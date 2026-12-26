"""Serialize final requests within one private worktree, without storing results."""

import json
import os
import re
from contextlib import contextmanager

if __package__:
    from tools.validation_evidence import atomic_write, encode
else:
    from validation_evidence import atomic_write, encode


@contextmanager
def locked(path):
    """Lock a stable companion file. The OS releases the lock on process exit."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def valid_candidate(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def status(path):
    """An atomic read may be superseded. Writers always compare under lock."""
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return dict(version=2, revision=0, candidate=None, ready=False, reserved=False,
                    stop_required=False, pending_stops=[])
    state = json.loads(raw)
    fields = {"version", "revision", "candidate", "ready", "reserved", "stop_required"}
    if not (isinstance(state, dict) and fields <= state.keys() and raw == encode(state)
            and type(state["version"]) is int
            and type(state["revision"]) is int and state["revision"] > 0
            and valid_candidate(state["candidate"])
            and all(type(state[k]) is bool for k in ("ready", "reserved", "stop_required"))
            and (not state["reserved"] or state["ready"] and not state["stop_required"])):
        raise ValueError("Invalid local state")
    if state["version"] == 1 and state.keys() == fields:
        # Later legacy revisions may already have lost a replaced reservation.
        if state["revision"] != 1 or state["stop_required"]:
            raise ValueError("Unverifiable legacy reservation history")
        state.update(version=2, pending_stops=[])
    pending = state.get("pending_stops")
    if not (state["version"] == 2 and state.keys() == fields | {"pending_stops"}
            and isinstance(pending, list) and all(map(valid_candidate, pending))
            and pending == sorted(set(pending))
            and state["stop_required"] == (state["candidate"] in pending)):
        raise ValueError("Invalid local state")
    return state


def coordinate(path, plan, operation, expected):
    """Only the coordinator publishes generations or confirms an interrupted run stopped."""
    candidate = plan["candidate"]
    ready = plan["final_ready"]
    with locked(path):
        state = status(path)
        if expected != state["revision"]:
            raise ValueError("Stale revision")
        same = candidate == state["candidate"]
        if operation == "sync":
            if not same or ready != state["ready"]:
                pending = set(state["pending_stops"])
                if state["reserved"]:
                    pending.add(state["candidate"])
                state.update(revision=expected + 1, candidate=candidate, ready=ready,
                             reserved=False, stop_required=candidate in pending, pending_stops=sorted(pending))
                atomic_write(path, encode(state))
            result = dict(revision=state["revision"], action="synced")
        elif not (same and ready and state["ready"]):
            raise ValueError("Not eligible")
        elif operation == "reserve" and state["reserved"]:
            result = dict(revision=expected, action="join")
        else:
            if operation == "retry-after-stop" and (state["reserved"] or state["stop_required"]):
                state["revision"] += 1
                if state["stop_required"]:
                    state["pending_stops"].remove(candidate)
                    state["stop_required"] = False
            elif operation != "reserve" or state["stop_required"]:
                raise ValueError("Invalid reservation")
            state["reserved"] = True
            atomic_write(path, encode(state))
            result = dict(revision=state["revision"], action="start")
    return result
