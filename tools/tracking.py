"""Publish sanitized project snapshots from an explicitly authorized checkout.

Run one writer per project with --repository ROOT --project UUID --output DIR
and optionally --watch. Keep DIR outside the checkout, writable only by the
collector. Mount it read-only as TRACKING_DIRECTORY in the cockpit. The
first baseline publication pins the plan. DIR must support hard links.
Do not edit or remove the baseline.

An optional append-only JSON array DIR/UUID.events.json can be atomically
replaced by trusted CI/Git adapters. Each event contains projectId, story,
source (ci or git), id, sequence (increasing per source/story/attempt), cycle,
attempt and revision. A CI event is a complete attempt with checks, preview
and expiresAt (Unix milliseconds). Preview addresses must match
TRACKING_PREVIEW_ORIGIN/UUID/story/cycle/attempt/revision/ exactly. A Git
event records integrated (boolean) for that exact candidate. Unqualified
loopback test URLs require an HTTPS proxy with a revision-specific path.
A new attempt invalidates results of older attempts. Within an attempt,
match CI to the local result or Git revision before comparing sequences.
Conflicting CI revisions alone cannot identify a candidate. Never put credentials
in this feed. Plan git.head identifies the base only. For closed stories
we match the cycle result blob on master before and after closure. The
candidate introduced the result and the closure confirms its integration.
Evidence excerpts contain only recognized tool names, never free text.
For uncommitted retries, a result can identify its exact revision. Receipts
without their own attempt identity are omitted until verified in Git.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile


def check_path(path):
    if path.is_symlink() or path.is_junction() or path.resolve() != path:
        raise ValueError("Unexpected link")


def read(path):
    check_path(path)
    return path.read_text(encoding="utf-8-sig")


def cycle_files(current):
    """Keep the original bytes for both Git matching and evidence digests."""
    files = {}
    if current:
        for name in ("plan.json", "resultat.json"):
            path = current / name
            if path.exists():
                check_path(path)
                files[name] = path.read_bytes()
    return files


def cycle_document(files, name):
    return json.loads(files[name].decode("utf-8-sig")) if name in files else {}


TOOLS = ("Gradle", "Checkstyle", "JUnit", "Vitest", "Playwright", "Chromium",
         "axe", "lint", "OpenAPI", "Jenkins", "PostgreSQL", "Docker")


def blob_id(data):
    # Match the Git object header and the repository's LF line endings.
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data, usedforsecurity=False).hexdigest()


def evidence(name, path, data, expected=None):
    if expected is not None and blob_id(data) != expected:
        return None
    text = data.decode("utf-8-sig") if path.suffix == ".md" else ""
    mentions = [tool for tool in TOOLS if re.search(r"\b" + tool + r"\b", text, re.I)]
    return {"name": name, "digest": hashlib.sha256(data).hexdigest(), "mentions": mentions}


def optional_json(path):
    return json.loads(read(path)) if path.exists() else {}


def section(text, heading):
    match = re.search(r"^## " + heading + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match[1] if match else ""


def waves(root):
    path = root / "plan-implementation.md"
    milestones = {}
    if path.exists():
        for row in read(path).splitlines():
            if match := re.match(r"\| (\d+) \|", row):
                labels = ["Wave " + match[1]] + re.findall(r"\*\*(V\d+\.\d+)\*\*", row)
                for number in re.findall(r"#(\d{3})\b", row):
                    milestones[number] = labels
    return milestones


def numbered(root, pattern):
    for path in sorted(root.glob("*")):
        if re.fullmatch(pattern, path.name) and path.is_dir():
            if path.is_symlink() or path.is_junction() or path.resolve() != path:
                raise ValueError("Unexpected directory link")
            yield path


def events(path, project):
    latest = {}
    seen = {}
    orders = set()
    for item in optional_json(path):
        source = item["source"]
        if item["projectId"] != project or source not in ("ci", "git"):
            continue
        identity = source, item["id"]
        if identity in seen:
            if seen[identity] != item:
                raise ValueError("Conflicting event identity")
            continue
        seen[identity] = item
        key = source, item["story"], item["cycle"]
        if type(item["sequence"]) is not int or type(item["attempt"]) is not int:
            raise ValueError("Invalid event order")
        if not re.fullmatch("[a-f0-9]{40}", item["revision"]) or item["attempt"] <= 0:
            raise ValueError("Invalid candidate")
        order = item["attempt"], item["sequence"]
        if (key, order) in orders:
            raise ValueError("Ambiguous event order")
        orders.add((key, order))
        # Keep each revision until the local result and Git history are available.
        revisions = latest.setdefault((*key, item["attempt"]), {})
        prior = revisions.get(item["revision"])
        if prior is None or item["sequence"] > prior["sequence"]:
            revisions[item["revision"]] = item
        previous = latest.get(key)
        if previous is None or order > (previous["attempt"], previous["sequence"]):
            latest[key] = item
    return latest


def integration_history(repo):
    """Index matching result blobs from first-parent implementation and closure commits."""
    if not (repo / ".git").exists():
        return None
    try:
        log = subprocess.run(
            ["git", "-C", str(repo), "log", "--first-parent", "--no-renames", "--raw",
             "--no-abbrev", "--format=%H %(trailers:key=Refs,valueonly)", "refs/heads/master",
             "--", ":(glob)docs/stories/*/cycles/*/resultat.json",
             ":(glob)docs/stories/*/cycles/*/plan.json", ":(glob)docs/stories/*/cycles/*/task-*.md",
             ":(glob)docs/stories/*/validation/*/index.md"],
            capture_output=True, text=True, timeout=3, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    history = {}
    commit = None
    changes = []
    for line in log.stdout.splitlines():
        if not line:
            continue
        if not line.startswith(":"):
            index_commit(history, commit, changes)
            changes = []
            commit = re.fullmatch(r"([a-f0-9]{40}) (\d{3})", line)
            continue
        metadata, _, path = line.partition("\t")
        match = re.fullmatch(r"docs/stories/(\d{3})(-done)?/(.+)", path)
        if match:
            old, new, status = metadata.split()[2:]
            changes.append((match[1], match[3], bool(match[2]), old, new, status))
    index_commit(history, commit, changes)
    return history


def index_commit(history, commit, changes):
    """Allow a shared closure only for unchanged moves alongside the referenced story."""
    removed = {(number, path, old) for number, path, archived, old, _, status in changes
               if not archived and status == "D" and path.endswith("/resultat.json")}
    added = {(number, path, new) for number, path, archived, _, new, status in changes
             if archived and status == "A" and path.endswith("/resultat.json")}
    moved = removed & added
    grouped = commit and any(number == commit[2] for number, _, _ in moved)
    for number, path, archived, _, blob, status in changes:
        if not archived and status == "D":
            continue
        shared = grouped and archived and (number, path, blob) in moved
        sha = commit[1] if commit and (commit[2] == number or shared) else None
        history.setdefault((number, path, archived), (blob, sha))


def local_revisions(history, number, current, result_bytes):
    key = number, f"cycles/{current.name}/resultat.json"
    blob, candidate = history.get((*key, False), (None, None))
    final_blob, closure = history.get((*key, True), (None, None))
    if not candidate or not closure or blob != final_blob:
        return None, None
    actual = blob_id(result_bytes)
    return (candidate, closure) if actual == blob else (None, None)


def select_candidate(journal, number, cycle, planned, local):
    """Return a missing Git record (None) only for an unresolved conflict."""
    ci = journal.get(("ci", number, cycle), {})
    git = journal.get(("git", number, cycle), {})
    attempt = max(planned or 0, ci.get("attempt", 0), git.get("attempt", 0)) or None

    def candidates(source, latest):
        if not latest or latest["attempt"] != attempt:
            return {}
        return journal.get((source, number, cycle, attempt), {latest["revision"]: latest})

    builds = candidates("ci", ci)
    commits = candidates("git", git)
    revision = local if planned == attempt else None
    if not revision:
        choices = commits or builds
        if len(choices) > 1:
            return attempt, None, {}, None
        revision = next(iter(choices), None)
    return attempt, revision, builds.get(revision, {}), commits.get(revision, {})


def candidate_evidence(folder, current, history, candidate, result, tasks, files):
    def proof(name, path):
        blob = None
        if candidate is not None:
            key = folder.name[:3], path.relative_to(folder).as_posix(), False
            blob, commit = history.get(key, (None, None))
            if commit != candidate:
                return None
        if path.suffix == ".json":
            return evidence(name, path, files[path.name], blob) if path.name in files else None
        if not path.is_file():
            return None
        check_path(path)
        return evidence(name, path, path.read_bytes(), blob)

    proofs = [proof("plan", current / "plan.json")]
    audit = None
    if result:
        proofs.append(proof("result", current / "resultat.json"))
        name = result.get("audit")
        if re.fullmatch(r"(?:\d{4}-\d{2}-\d{2}|\d{8})-\d{4,6}-[a-f0-9]{7,40}", name or ""):
            item = proof("audit", folder / "validation" / name / "index.md")
            if item:
                proofs.append(item)
                audit = name
    receipts = []
    for task in sorted(tasks):
        item = proof(f"task-{task}", current / f"task-{task}.md")
        if item:
            proofs.append(item)
            receipts.append(task)
    return [item for item in proofs if item], audit, receipts


def collect_story(folder, milestones, journal, history, project):
    number = folder.name[:3]
    text = read(folder / "story.md")
    criteria = re.findall(r"^- \[[ xX]] (.+)", section(text, "Crit"), re.M)
    dependencies = sorted(set(re.findall(r"#(\d{3})\b", section(text, "Dépendances"))))
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", section(text, "Jalons"))
    cycles = list(numbered(folder / "cycles", r"\d{3}"))
    current = cycles[-1] if cycles else None
    cycle = current.name if current else None
    files = cycle_files(current)
    plan = cycle_document(files, "plan.json")
    result = cycle_document(files, "resultat.json")
    tasks = set(plan.get("taches", {})) | set(plan.get("ordre", [])) | set(plan.get("terminees", []))
    done = set(plan.get("terminees", []))
    for prompt in (folder / "story").glob("task-*.md"):
        if match := re.fullmatch(r"task-(\d{3})(-done)?\.md", prompt.name):
            tasks.add(match[1])
            if match[2]:
                done.add(match[1])
    planned = plan.get("attempt")
    base = plan.get("git", {}).get("head")
    if base is not None and not re.fullmatch("[a-f0-9]{40}", base):
        raise ValueError("Invalid plan revision")
    if planned is not None and (type(planned) is not int or planned < 1):
        raise ValueError("Invalid plan attempt")
    if not all(re.fullmatch("[0-9]{3}", task) for task in tasks):
        raise ValueError("Invalid task identity")
    local, closure = None, None
    if folder.name.endswith("-done") and result and history:
        local, closure = local_revisions(history, number, current, files["resultat.json"])
    explicit = result.get("revision")
    if explicit is not None and not re.fullmatch("[a-f0-9]{40}", explicit):
        raise ValueError("Invalid result revision")
    revision_conflict = (result.get("attempt") == planned and local is not None
                         and explicit is not None and explicit != local)
    mismatched_result = bool(result) and (type(result.get("attempt")) is not int
                                          or result["attempt"] != planned or revision_conflict)
    if mismatched_result:
        result = {}
        local, closure = None, None
    local_revision = local or result.get("revision")
    attempt, revision, ci, git = select_candidate(journal, number, cycle, planned, local_revision)
    if revision_conflict and attempt == planned:
        revision, ci, git = None, {}, None
    same_attempt = attempt == planned and not mismatched_result
    verdict = {"GO": "GO", "GO avec réserves": "GO_WITH_RESERVATIONS",
               "NO GO": "NO_GO"}.get(result.get("verdict")) if same_attempt else None
    # Cycle evidence can stand alone, but only a verified revision can carry it to a candidate.
    include_evidence = same_attempt and git is not None and revision == local_revision
    if not include_evidence:
        result = {}
    done.update(result.get("cloturees", []))
    proofs, audit, receipts = [], None, []
    if include_evidence and current and (result or planned == 1):
        receipt_tasks = tasks if local or planned == 1 else ()
        proofs, audit, receipts = candidate_evidence(folder, current, history, local, result, receipt_tasks, files)
    integration = closure if result else None
    integrated = bool(integration) if history is not None else None
    if git is None:
        integrated = None
    elif not integration and type(git.get("integrated")) is bool:
        integrated = git["integrated"]
        integration = revision if integrated else None
    preview = ci.get("preview", "")
    suffix = f"/{project}/{number}/{cycle}/{attempt}/{revision}/"
    allowed = re.fullmatch(r"https://[a-zA-Z0-9.-]+(:\d{1,5})?" + suffix, preview or "")
    checks = ci.get("checks")
    if checks != "PASSED" or type(ci.get("expiresAt")) is not int:
        allowed = False
    return {
        "plan": {
            "id": number,
            "criteria": [hashlib.sha256(line.strip().encode()).hexdigest() for line in criteria],
            "dependencies": dependencies,
            "milestones": milestones.get(number, []) + dates,
            "tasks": sorted(tasks) if tasks or plan else None,
            "deferred": bool(re.search(r"^\*\*Statut\s*:\*\*\s*report", text, re.M | re.I)),
        },
        "cycle": cycle, "attempt": attempt, "revision": revision,
        "baseRevision": base, "integrationRevision": integration,
        "completed": sorted(tasks & done), "receipts": receipts,
        "evidence": proofs, "audit": audit, "integrated": integrated,
        "verdict": verdict if include_evidence and local_revision else None,
        "cycleVerdict": verdict if not local_revision else None,
        "checks": checks if checks in ("PASSED", "FAILED", "PENDING") else None,
        "preview": preview if allowed else None,
        "expiresAt": ci.get("expiresAt") if allowed else None,
    }


def publish(repo, output, project):
    root = repo / "docs" / "stories"
    if root.resolve() != root or not root.is_dir():
        raise ValueError("Missing or linked story root")
    output.mkdir(parents=True, exist_ok=True)
    journal = events(output / f"{project}.events.json", project)
    history = integration_history(repo)
    milestones = waves(root)
    stories = [collect_story(folder, milestones, journal, history, project)
               for folder in numbered(root, r"[0-9]{3}(-done)?")]
    ids = {story["plan"]["id"] for story in stories}
    if len(ids) != len(stories):
        raise ValueError("Ambiguous story")
    now = time.time_ns() // 1_000_000
    reference = output / f"{project}.baseline.json"
    target = output / f"{project}.json"
    if not reference.exists():
        if target.exists():
            raise ValueError("Missing baseline")
        file = NamedTemporaryFile("w", dir=output, delete=False, encoding="utf-8")
        temporary = Path(file.name)
        try:
            with file:
                json.dump({"projectId": project, "baselineAt": now,
                           "baseline": [story["plan"] for story in stories]}, file)
            # Publish the complete file atomically without replacing an existing plan.
            reference.hardlink_to(temporary)
        finally:
            temporary.unlink(missing_ok=True)
    baseline = json.loads(read(reference))
    if baseline["projectId"] != project:
        raise ValueError("Invalid baseline")
    file = NamedTemporaryFile("w", dir=output, delete=False, encoding="utf-8")
    temporary = Path(file.name)
    try:
        with file:
            json.dump({**baseline, "collectedAt": now, "stories": stories}, file)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--project", required=True, type=uuid.UUID)
    parser.add_argument("--watch", action="store_true")
    args = parser.parse_args()
    while True:
        try:
            publish(args.repository.resolve(), args.output.resolve(), str(args.project))
        except (OSError, ValueError, TypeError, KeyError, AttributeError, subprocess.SubprocessError):
            print("Tracking collection failed. Check the authorized source and output.", file=sys.stderr)
            if not args.watch:
                return 1
        if not args.watch:
            return 0
        time.sleep(0.25)


if __name__ == "__main__":
    sys.exit(main())
