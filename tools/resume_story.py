"""Check and reserve authorized story waits on the trusted coordinator host."""

import argparse
import ast
from contextlib import closing
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import subprocess

NUMBER = re.compile(r"[0-9]{3}")
TOKEN = re.compile(r"[0-9a-f]{32}")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}")
SHA = re.compile(r"[0-9a-f]{40}")
FIELDS = {"run", "story", "cycle", "revision", "wait", "dependency"}
UNAVAILABLE = (ValueError, KeyError, TypeError, RecursionError, SyntaxError,
               OSError, subprocess.SubprocessError, sqlite3.Error)


class Refusal(Exception):
    """Only fixed reason codes may cross the command boundary."""

    def __init__(self, reason, status="blocked"):
        self.reason = reason
        self.status = status


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate field")
    return obj


def policy(home):
    path = home / "rules.json"
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 1_000_000:
        raise ValueError("Invalid policy")
    entries = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(entries, list):
        raise ValueError("Expected a rule list")
    rules = {}
    for entry in entries:
        story = entry.get("story") if isinstance(entry, dict) else None
        if not matches(NUMBER, story):
            rules[None] = None
            continue
        valid = (story not in rules and entry.keys() == FIELDS
                 and matches(NUMBER, entry["cycle"]) and matches(SHA, entry["revision"])
                 and matches(IDENTIFIER, entry["run"]) and matches(IDENTIFIER, entry["wait"])
                 and (entry["dependency"] is None or
                      (matches(NUMBER, entry["dependency"]) and entry["dependency"] != story)))
        rules[story] = entry if valid else None
    return rules


def read_command(*args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never",
               GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1")
    output = subprocess.run(args, check=True, timeout=30, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env).stdout
    if len(output) > 16_000_000:
        raise ValueError("Unexpected output size")
    return output.decode("utf-8").rstrip("\r\n")


def dashboard():
    data = json.loads(read_command("iaflow", "dashboard", "status", "--json"),
                      object_pairs_hook=unique_object)
    if not isinstance(data, dict) or data.get("Disabled") or not isinstance(data["Stories"], list):
        raise ValueError("Invalid dashboard")
    return data["Stories"]


def operator_supported(source):
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef) and node.name == "observe_batch":
            return any(arg.arg == "operator" for arg in node.args.args + node.args.kwonlyargs)
    return False


def dependency_tip(dependency):
    remote = read_command("git", "ls-remote", "origin", "refs/heads/master")
    sha = read_command("git", "rev-parse", "--verify", "refs/remotes/origin/master")
    if not matches(SHA, sha) or remote != f"{sha}\trefs/heads/master":
        raise Refusal("master_mismatch")
    paths = [f"docs/stories/{dependency}-done/story.md"]
    if dependency == "075":
        paths.extend(["ci/independent/pair_operator.py", "ci/pair_authority.py", "ci/observation_host.py"])
    tree = read_command("git", "ls-tree", "-l", sha, "--", *paths)
    for path in paths:
        if not re.search(rf"^100(?:644|755) blob [0-9a-f]{{40}} +[1-9][0-9]*\t{re.escape(path)}$",
                         tree, re.MULTILINE):
            raise Refusal("dependency_missing", "waiting")
    if dependency == "075":
        if not operator_supported(read_command("git", "cat-file", "blob", f"{sha}:ci/observation_host.py")):
            raise Refusal("operator_missing", "waiting")
    return sha


def event_scope(event):
    return event["runId"], event["story"], event["cycle"], event["revision"]


def same_scope(event, rule):
    return event_scope(event) == (rule["run"], rule["story"], rule["cycle"], rule["revision"])


def decision_pending(row):
    if row["Decision"] is not None:
        return True
    pending = set()
    for event in row["History"]:
        if event["type"] not in ("decision.requested", "decision.recorded"):
            continue
        if event_scope(event) != (row["RunID"], row["Story"], row["Cycle"], row["Revision"]):
            continue
        if event["type"] == "decision.requested":
            pending.add(event["eventId"])
        else:
            pending.discard(event.get("causationId"))
    return bool(pending)


def wait_event(row, rule, phase):
    events = row["History"]
    if not isinstance(events, list):
        raise Refusal("invalid_history")
    previous = 0
    seen = set()
    wait = None
    for event in events:
        if (not isinstance(event, dict) or type(event["sequence"]) is not int
                or event["sequence"] <= previous or not isinstance(event["eventId"], str)
                or event["eventId"] in seen):
            raise Refusal("invalid_history")
        previous = event["sequence"]
        seen.add(event["eventId"])
        if event["eventId"] == rule["wait"]:
            wait = event
        elif wait:
            if event["type"] in ("cycle.started", "revision.changed", "session.stopped", "session.completed"):
                raise Refusal("superseded_wait")
            if event["type"] == "phase.changed" and event is not events[-1]:
                raise Refusal("superseded_wait")
    if not wait or not same_scope(wait, rule) or wait["type"] != "phase.changed" or wait["phase"] != phase:
        raise Refusal("wait_mismatch")
    return wait


def session_evidence(rows, rule):
    """Validate the IAFlow snapshot without consulting Git."""
    sessions = [row for row in rows if isinstance(row, dict) and row.get("Story") == rule["story"]]
    candidates = [row for row in sessions if row["RunID"] == rule["run"]]
    if len(candidates) != 1 or sum(row["Session"] == "running" for row in sessions) != 1:
        raise Refusal("session_mismatch")
    row = candidates[0]
    if row["Session"] != "running" or row["Cycle"] != rule["cycle"] or row["Revision"] != rule["revision"]:
        raise Refusal("session_mismatch")
    if any(decision_pending(session) for session in sessions):
        raise Refusal("decision_pending")
    phase = "wait.dependency" if rule["dependency"] else "wait.external"
    wait = wait_event(row, rule, phase)
    last = row["History"][-1]
    if row.get("Wait") is not None:
        if row["Wait"] != wait or row["Phase"] != phase or (last != wait and last["type"] == "phase.changed"):
            raise Refusal("wait_mismatch")
        if rule["dependency"]:
            return (wait["sequence"],)
        raise Refusal("external_pending", "waiting")
    if (rule["dependency"] or row["Phase"] != "resume.ready" or last["type"] != "phase.changed"
            or last["phase"] != "resume.ready" or last["causationId"] != rule["wait"]
            or not matches(IDENTIFIER, last["eventId"]) or not same_scope(last, rule)):
        raise Refusal("signal_mismatch")
    return wait["sequence"], last["sequence"], last["eventId"]


def evidence(rows, rule):
    proof = session_evidence(rows, rule)
    if rule["dependency"]:
        return (*proof, dependency_tip(rule["dependency"]))
    return proof


def result(story, status, reason, **extra):
    return dict(story=story, status=status, reason=reason, **extra)


def ledger(path, rules):
    """Read outstanding reservations even if the corresponding rule was revoked."""
    if path.is_symlink():
        raise ValueError("Invalid ledger")
    # SQLite can leave a zero-byte file if the first transaction never committed.
    if not path.exists() or path.stat().st_size == 0:
        return {}
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        records = db.execute("SELECT story, run, wait, status FROM reservations").fetchall()
    states = {}
    for story, run, wait, status in records:
        rule = rules.get(story)
        if not matches(NUMBER, story) or status not in ("reserved", "completed", "blocked"):
            raise ValueError("Invalid ledger")
        if status == "reserved":
            states[story] = result(story, status, "reconciliation_required")
        elif rule and (rule["run"], rule["wait"]) == (run, wait):
            states.setdefault(story, result(story, status, "recorded"))
    return states


def outstanding_reservations(path, selected=None):
    """Report open reservations without relying on any rule after a failed check."""
    try:
        states = ledger(path, {})
    except UNAVAILABLE:
        return []
    return [item for story, item in states.items() if selected is None or story == selected]


def reserve(path, rule, proof):
    token = secrets.token_hex(16)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE IF NOT EXISTS reservations (
            story TEXT, run TEXT, wait TEXT, policy TEXT, proof TEXT, token TEXT UNIQUE,
            status TEXT DEFAULT 'reserved', created TEXT DEFAULT CURRENT_TIMESTAMP, finished TEXT,
            PRIMARY KEY (story, run, wait))""")
        db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS pending
                      ON reservations(story) WHERE status = 'reserved'""")
        db.execute("""INSERT INTO reservations (story, run, wait, policy, proof, token)
                      VALUES (?, ?, ?, ?, ?, ?)""",
                   (rule["story"], rule["run"], rule["wait"], json.dumps(rule), json.dumps(proof), token))
    return token


def claim(home, path, rule, proof):
    story = rule["story"]
    try:
        token = reserve(path, rule, proof)
    except sqlite3.IntegrityError:
        return ledger(path, {story: rule})[story]
    # The transaction is committed before the second observation or any handoff.
    try:
        recheck_reservation(home, path, rule, token, json.dumps(proof))
        return result(story, "claimed", "verified", token=token)
    except (Refusal, *UNAVAILABLE):
        pass
    return result(story, "reserved", "recheck_failed")


def reserved_proof(path, rule, token):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing ledger")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        record = db.execute(
            """SELECT policy, proof FROM reservations
               WHERE story = ? AND run = ? AND wait = ? AND token = ? AND status = 'reserved'""",
            (rule["story"], rule["run"], rule["wait"], token)).fetchone()
    if not record or json.loads(record[0], object_pairs_hook=unique_object) != rule:
        raise ValueError("No matching reservation")
    return record[1]


def recheck_reservation(home, path, rule, token, saved):
    proof = evidence(dashboard(), rule)
    # Git can take minutes. Refresh the session without fetching the tip again.
    if rule["dependency"] and session_evidence(dashboard(), rule) != proof[:-1]:
        raise Refusal("wait_mismatch")
    if (json.dumps(proof) != saved or policy(home).get(rule["story"]) != rule
            or reserved_proof(path, rule, token) != saved):
        raise ValueError("Reservation changed")
    return proof


def handoff_scope(home, story, token):
    """Return only the validated rule and proof for a still outstanding reservation."""
    try:
        if not matches(NUMBER, story) or not matches(TOKEN, token):
            raise ValueError("Invalid handoff")
        path = home / "state.sqlite"
        rule = policy(home).get(story)
        if not rule:
            raise ValueError("Missing rule")
        saved = reserved_proof(path, rule, token)
        proof = recheck_reservation(home, path, rule, token, saved)
        return dict(rule, proof=list(proof))
    except (Refusal, *UNAVAILABLE):
        pass
    raise ValueError("Unverified handoff")


def finish(path, story, token, outcome):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing ledger")
    with closing(sqlite3.connect(path)) as db, db:
        changed = db.execute("""UPDATE reservations SET status = ?, finished = CURRENT_TIMESTAMP
                                WHERE story = ? AND token = ? AND status = 'reserved'""",
                             (outcome, story, token)).rowcount
    if changed != 1:
        raise ValueError("No matching reservation")
    return result(story, outcome, "recorded")


def inspect(home, path, action, selected):
    rules = policy(home)
    states = ledger(path, rules)
    stories = [selected] if selected else list(dict.fromkeys([*rules, *states]))
    rows = None
    for story in stories:
        rule = rules.get(story)
        if story in states:
            yield states[story]
        elif not rule:
            yield result(story, "blocked", "invalid_rule")
        else:
            try:
                if rows is None:
                    rows = dashboard()
                proof = evidence(rows, rule)
                if action == "claim":
                    yield claim(home, path, rule, proof)
                else:
                    yield result(story, "ready", "verified")
            except Refusal as error:
                yield result(story, error.status, error.reason)
            except UNAVAILABLE:
                yield result(story, "blocked", "evidence_unavailable")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=["check", "claim", "finish"])
    parser.add_argument("--home", required=True, type=Path)
    parser.add_argument("--story")
    parser.add_argument("--token")
    parser.add_argument("--outcome", choices=["completed", "blocked"])
    args = parser.parse_args(argv)
    path = args.home / "state.sqlite"
    if args.story is not None and not matches(NUMBER, args.story):
        parser.error("Expected a three-digit story")
    try:
        if args.action == "finish":
            if not args.story or not args.outcome or not matches(TOKEN, args.token):
                parser.error("Expected story, token and outcome")
            results = [finish(path, args.story, args.token, args.outcome)]
        else:
            if args.token is not None or args.outcome is not None:
                parser.error("Only finish accepts a token and outcome")
            results = list(inspect(args.home, path, args.action, args.story))
    except UNAVAILABLE:
        pending = outstanding_reservations(path, args.story) if args.action == "check" else []
        failure = result(None if pending else args.story, "blocked", "request_failed")
        print(json.dumps({"results": [failure, *pending]}))
        return 2
    print(json.dumps({"results": results}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
