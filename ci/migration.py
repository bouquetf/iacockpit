"""Inspect a trusted local Jenkins migration. No stop, admission, deletion or promotion commands."""

import argparse
import http.client
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tarfile
import xml.etree.ElementTree as ET

from .migration_backup import bundle, capture, check_managed_runs, copy_bundle, history, ledger
from .migration_inventory import (Blocked, Controller, LEGACY, PERMANENT, TARGETS, digest, docker_resources,
                                  observers, require, topology)
from .migration_receipt import acceptance, check_restart, permanent, quiet
from .source import Config


def resources():
    items = docker_resources()
    groups = {}
    for project in sorted({item["project"] for item in items.values()}):
        selected = {key: item for key, item in items.items() if item["project"] == project}
        decision = "keep" if project in ("foreign", PERMANENT) else "review"
        states = [item["status"] for item in selected.values() if item.get("kind") == "container"]
        activity = "running" if "running" in states else "stopped" if states else "residue"
        groups[project] = dict(decision=decision, fingerprint=digest(selected), items=selected,
                               activity="unrelated" if project == "foreign" else activity)
    return groups


def inspect(config, project, approved, *, legacy=True):
    home = config.state.parent
    groups = resources()
    group = groups[project]
    require(group["fingerprint"] == approved, "Review the exact Docker inventory before authentication")
    stack = topology(group["items"], project, home, config.port, legacy=legacy)
    require(stack["container"]["controller"]["status"] == "running", "Controller not running")
    data = ledger(home, config)
    controller = Controller(home, config.port)
    observed = controller.inventory(stack["container"]["controller"]["id"])
    jobs = observed["jobs"]
    modes = {job["mode"] for job in jobs.values() if job["mode"] != "unknown" and not job["disabled"]}
    report = dict(project=project, stack=stack, fingerprint=approved, observers=observers(home), url=controller.url,
                  registry=history(home, data), controller=observed,
                  metadataOnly=bool(modes) and all(mode.endswith("metadata") for mode in modes),
                  projects={key: item["fingerprint"] for key, item in groups.items()})
    require(resources()[project]["fingerprint"] == approved and ledger(home, config) == data,
            "Installation changed during inspection")
    return report, controller, data


def compare(before, after):
    """Report changed projects and preserve unassigned jobs including legacy names with a foreign script."""
    require(before["project"] == after["project"], "Different projects")
    jobs = after["controller"]["jobs"]
    for name, old in before["controller"]["jobs"].items():
        new = jobs[name]
        if name in LEGACY and old["mode"].startswith("legacy-"):
            require(new["disabled"] and new["script"] == old["script"] and new["builds"] == old["builds"],
                    "Legacy history not archived")
        elif name not in TARGETS.values() or old["mode"] == "unknown":
            require(new == old, "Unassigned job changed")
        else:
            require(all(item in new["builds"] for item in old["builds"]), "Missing build")
    previous, current = (sample["registry"]["attempts"] for sample in (before, after))
    require(previous == current[:len(previous)], "Missing previous admission or evidence")
    require(before["stack"]["volume"]["state"] == after["stack"]["volume"]["state"],
            "Unexpected controller volume")
    for key in ("deployments", "approvals"):
        require(before["registry"][key].items() <= after["registry"][key].items(), "Missing or changed TEST evidence")
    changed = {"registry": [key for key, value in before["registry"].items() if after["registry"][key] != value]}
    for key in ("volume", "network", "container"):
        old, new = before["stack"][key], after["stack"][key]
        changed[key] = sorted(role for role in old.keys() | new.keys() if old.get(role) != new.get(role))
    projects = before["projects"].keys() | after["projects"].keys()
    changed["projects"] = sorted(key for key in projects if before["projects"].get(key) != after["projects"].get(key))
    return changed


def simulate(backup, fingerprint, report, data):
    actual, original = bundle(backup)
    require(actual == fingerprint, "Incomplete backup")
    require(report["project"] not in (PERMANENT, "foreign") and report["observers"] == 0,
            "Protected installation or active observer")
    quiet(report)
    require(all(item["status"] in ("RETIRED", "FAILED") and not item["cleanup"] for item in data["tests"]),
            "TEST resources still active")
    require(all(job["mode"] != "unknown" for job in report["controller"]["jobs"].values())
            and report["controller"]["jobs"], "Unattributed job")
    check_managed_runs(report, data)
    for key in ("project", "fingerprint", "stack", "registry", "controller", "observers"):
        require(report[key] == original[key], "Inventory changed since backup")
    return dict(decision="simulation-only", project=report["project"], fingerprint=report["fingerprint"],
                resources={kind: sorted(item["id"] for item in rows.values()) for kind, rows in report["stack"].items()})


def run(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action")
    commands.add_parser("resources")
    command = commands.add_parser("capture")
    command.add_argument("home", type=Path)
    command.add_argument("inventory", type=Path)
    command.add_argument("destination", type=Path)
    for name in ("inspect", "simulate", "verify", "rest"):
        command = commands.add_parser(name)
        command.add_argument("home", type=Path)
        command.add_argument("project")
        command.add_argument("resource_digest")
        if name == "simulate":
            command.add_argument("backup", type=Path)
            command.add_argument("backup_digest")
        if name == "verify":
            command.add_argument("before_restart", type=Path)
            command.add_argument("sha", nargs=3, metavar="SHA")
    for name in ("backup", "restore"):
        command = commands.add_parser(name)
        command.add_argument("source", type=Path)
        command.add_argument("destination", type=Path)
        if name == "restore":
            command.add_argument("backup_digest")
    command = commands.add_parser("compare")
    command.add_argument("before", type=Path)
    command.add_argument("after", type=Path)
    args = parser.parse_args(argv)
    if args.action in (None, "resources"):
        return resources()
    if args.action in ("backup", "restore"):
        return dict(sha256=copy_bundle(args.source, args.destination, getattr(args, "backup_digest", None)))
    if args.action == "compare":
        return compare(load(args.before), load(args.after))
    config = Config.read(args.home / "monitor.json", offline=True)
    if args.action == "capture":
        return dict(sha256=capture(config, load(args.inventory), args.destination))
    report, controller, data = inspect(config, args.project, args.resource_digest,
                                       legacy=args.action in ("inspect", "simulate"))
    if args.action == "inspect":
        return report
    if args.action == "rest":
        permanent(report)
        require(report["projects"].keys() <= {PERMANENT, "foreign"}, "Qualification or residue still present")
        return report
    if args.action == "simulate":
        result = simulate(args.backup, args.backup_digest, report, data)
        latest, _, _ = inspect(config, args.project, args.resource_digest)
        require(latest == report, "Activity resumed during simulation")
        return result
    check_restart(load(args.before_restart), report)
    builds = acceptance(config, controller, data, args.sha)
    require(inspect(config, args.project, args.resource_digest, legacy=False)[0] == report,
            "Installation changed during acceptance")
    return dict(builds=builds, inventory=report)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    try:
        result = run(sys.argv[1:])
    except Blocked as error:
        print(f"Migration check blocked. {error}. Preserve all resources.", file=sys.stderr)
        return 2
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, AttributeError, IndexError, sqlite3.Error,
            ET.ParseError, http.client.HTTPException, tarfile.TarError, subprocess.SubprocessError) as error:
        # Never echo controller responses, SQL errors, local paths or candidate content.
        print("Migration check blocked (" + type(error).__name__ + "). Preserve all resources.", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
