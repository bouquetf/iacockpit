"""Run a trusted Playwright suite on the exact package in a fresh disposable network."""

from collections import Counter
import hashlib
import json
import re
import time
import uuid

from .prepare import DATABASE, ROOT
from .probe import BROWSER, NETWORK, POSTGRES, RELEASE, docker

SUITES = dict(accessibility=3, ui=26, workflow=10, release=6)
COMMAND = ("/tests/node_modules/.bin/playwright", "test", "--config=browser.config.cjs")
VERSIONS = dict(playwright="1.66.1", axe="4.14.1", adapter="4.14.1")
CRITERION = "Playwright workflows and axe audits on the verified package"
PROFILE = ("browser.config.cjs", "reporter.cjs", "release.test.ts")
# Pin the trusted test inventory independently of the reporter and its totals.
SHARED_ACTION = "one shared action keeps its revision and schedule after a keyboard edit and replay"


def inventory(mobile, widths, displays):
    titles = {
        "accessibility": (
            "keyboard navigation and visible focus",
            f"mobile responsiveness and horizontal overflow at {mobile}px",
            "desktop UI review",
        ),
        "ui": (
            "packaged icons load on first visit and reload",
            *(f"project list at {width}px" for width in widths),
            "two sessions resolve an action conflict explicitly",
            "create and select a project with the keyboard",
            f"Edit Project stays readable on hover and restores keyboard focus at {mobile}px",
            SHARED_ACTION,
            *(f"rename a {state} action with the keyboard without reopening it via {path}"
              for state in ("COMPLETED", "CANCELLED") for path in ("direct", "Tab")),
            "retrying project reads with Tab and Enter preserves drafts without writes",
            "retrying an action read with the keyboard preserves the draft without writes",
            "protect a link-only draft while project choices are unavailable",
            "cancel or discard an action draft with the keyboard without saving it",
            f"link an action at {mobile}px with the keyboard",
            "retry a lost action patch response without overwriting a newer revision",
            "save an action only after confirming the selected link can be discarded",
            f"retry a lost project link response by keyboard at {mobile}px",
            f"link from a secondary project at {mobile}px without offering either context",
            f"choose a new link after a concurrent transfer at {mobile}px by keyboard",
            "linked action and long identifiers reflow without horizontal scrolling",
            "a delayed 403 preserves the project name and blocks repeated Enter",
            *(f"retrying a lost POST response creates one record in {resource}" for resource in ("projects", "actions")),
        ),
        "workflow": (
            "rejects project creation locally with NBSP",
            "rejects project creation locally with ASCII space",
            "identifies a blank project by UUID and requires a rename before saving its draft",
            "project creation and description edit with ordinary",
            "project creation and description edit with internal NBSP",
            "keyboard project edits persist under the original UUID",
            "Unicode project names survive description edits and use code point limits",
            "switching projects isolates action drafts by keyboard",
            "switching projects isolates action drafts by pointer",
            "projects and actions persist, retain UUIDs, and share secondary links",
        ),
        "release": tuple(f"packaged workflow {device} at {width} CSS pixels scale {scale}"
                         for width, scale in displays
                         for device in ("keyboard", "pointer")),
    }
    audits = {
        f"project list at {mobile}px": ("empty",),
        "project list at 1440px": ("empty",),
        "create and select a project with the keyboard": ("details",),
        SHARED_ACTION: ("shared-action",),
        f"link an action at {mobile}px with the keyboard": ("link", "refused", "linked"),
        **dict.fromkeys(titles["release"], ("release",)),
    }
    return titles, audits


TITLES, AUDITS = inventory(412, (1280, 1440, 412), ((1280, 1), (1440, 1), (412, 1)))
EXPECTED = {hashlib.sha256(title.encode()).hexdigest(): (suite, AUDITS.get(title, ()))
            for suite, titles in TITLES.items() for title in titles}


def scripts():
    return {path: (ROOT / path).read_bytes().replace(b"\r\n", b"\n") for path in PROFILE}


def profile_hash(assets):
    return hashlib.sha256(b"\0".join(assets[path] for path in PROFILE)).hexdigest()


def counter(value):
    return type(value) is int and 0 <= value < 2 ** 32


def validate_report(data):
    if (not isinstance(data, dict) or set(data) != {*VERSIONS, "expected", "status", "cases"}
            or any(data[key] != value for key, value in VERSIONS.items())
            or not counter(data["expected"]) or data["status"] not in ("passed", "failed", "timedout", "interrupted")
            or not isinstance(data["cases"], list) or len(data["cases"]) > 64):
        raise ValueError("Invalid browser report")
    for item in data["cases"]:
        if (not isinstance(item, dict)
                or ("saveFocus" in item and (item.get("suite") != "release" or item.get("status") != "failed"
                                             or item["saveFocus"] not in ("lost", "body", "other")))
                or set(item) - {"saveFocus"} != {"suite", "index", "line", "durationMs", "status", "assertion",
                                 "traceBytes", "trace", "traceSha256", "steps", "id", "audits"}
                or not re.fullmatch("[EHPTAFX]{0,256}", item["trace"])
                or item["traceSha256"] is not None and not re.fullmatch("[a-f0-9]{64}", item["traceSha256"])
                or item["assertion"] not in (None, "toBe", "toEqual", "toBeVisible", "toBeFocused", "toHaveText",
                                             "toHaveValue", "toHaveLength", "toHaveScreenshot", "toContainText",
                                             "toMatchObject", "toBeDisabled")
                or item["suite"] not in SUITES or not re.fullmatch("[a-f0-9]{64}", item["id"])
                or item["status"] not in ("passed", "failed", "skipped", "timedOut", "interrupted")
                or not all(counter(item[key]) for key in ("index", "line", "durationMs", "traceBytes", "steps"))
                or not isinstance(item["audits"], list)):
            raise ValueError("Invalid browser case")
        for audit in item["audits"]:
            if (not isinstance(audit, dict) or set(audit) != {"state", "violations", "incomplete", "rules"}
                    or audit["state"] not in ("empty", "details", "shared-action", "link", "refused", "linked", "release")
                    or not counter(audit["violations"]) or not counter(audit["incomplete"])
                    or not isinstance(audit["rules"], list) or len(audit["rules"]) != audit["incomplete"]
                    or not all(isinstance(rule, str) and re.fullmatch("[a-z][a-z0-9-]{0,63}", rule)
                               for rule in audit["rules"])
                    or len(set(audit["rules"])) != len(audit["rules"])):
                raise ValueError("Invalid axe report")


def complete(report, digest, image):
    return matches_inventory(report, digest, image, SUITES, EXPECTED)


def matches_inventory(report, digest, image, suites, expected):
    data = report["results"]
    validate_report(data)
    cases = data["cases"]
    return (report["packageSha256"] == digest and report["image"] == image
            and report["command"] == " ".join(COMMAND) and report["criterion"] == CRITERION
            and re.fullmatch("[a-f0-9]{64}", report["profileSha256"])
            and counter(report["durationMs"]) and report["durationMs"] > 0
            and counter(report["exitCode"]) and report["exitCode"] == 0
            and data["status"] == "passed" and data["expected"] == sum(suites.values())
            and Counter(case["suite"] for case in cases) == suites
            and sorted(case["index"] for case in cases) == list(range(data["expected"]))
            and len({case["id"] for case in cases}) == len(cases)
            and all(case["status"] == "passed" and case["traceBytes"] > 0 and case["steps"] > 0
                    and case["traceSha256"] and len(case["trace"]) == min(256, case["steps"])
                    and case["durationMs"] > 0 and case["line"] > 0 for case in cases)
            and {case["id"]: (case["suite"], tuple(a["state"] for a in case["audits"]))
                 for case in cases} == expected
            and not any(a["violations"] for case in cases for a in case["audits"]))


def qualify(package, runner_image, browser_image, labels, guard, bounded):
    start = time.monotonic()
    name = "iacockpit027-" + uuid.uuid4().hex
    network = docker("network", "create", *NETWORK, *labels, name)

    def launch(suffix, net, options, image):
        guard()
        container = docker("create", "--pull=never", "--network", net, *labels, "--name", name + suffix,
                           *options, image, "sleep", "1800")
        docker("start", container)
        return container

    db = docker("create", "--pull=never", "--network", network, *labels, "--name", name + "-db", *POSTGRES, DATABASE)
    docker("start", db)
    app = launch("-app", network, RELEASE, runner_image)
    digest = hashlib.sha256(package).hexdigest()
    docker("exec", "-i", app, "sh", "-ec",
           'cat >/tmp/package.tar; echo "$1  /tmp/package.tar" | sha256sum -c -; '
           'mkdir /tmp/home; tar -xf /tmp/package.tar -C /tmp', "release", digest, data=package)
    docker("exec", db, "sh", "-ec", "until pg_isready -h 127.0.0.1 -U iacockpit; do sleep 1; done")
    docker("exec", "-d", app, "java", "-jar", "/tmp/quarkus-app/quarkus-run.jar")
    code, _ = bounded(app, ["sh", "-ec", "for i in $(seq 1 60); do "
                           "node /opt/contract.mjs ready 2>/dev/null && exit 0; sleep 1; done; exit 1"], 1024, guard)
    if code:
        raise ValueError("Release unavailable")
    browser = launch("-browser", "container:" + app, BROWSER, browser_image)
    try:
        docker("exec", browser, "sh", "-ec",
               "ln -s /tests/node_modules node_modules; cp -R /tests/tests/e2e tests")
        assets = scripts()
        for path, content in assets.items():
            target = "tests/" + path if path.endswith(".ts") else path
            docker("exec", "-i", browser, "sh", "-ec", 'cat > "$1"', "write", target, data=content)
        code, _ = bounded(browser, COMMAND, 1024 * 1024, guard)
        read, raw = bounded(browser, ["cat", "/tmp/ui.json"], 64 * 1024, guard, binary=True)
        if read:
            raise ValueError("Missing browser result")
        data = json.loads(raw)
        validate_report(data)
        return dict(image=browser_image, packageSha256=digest, command=" ".join(COMMAND), results=data,
                    criterion=CRITERION, profileSha256=profile_hash(assets),
                    exitCode=code, durationMs=int(1000 * (time.monotonic() - start)))
    finally:
        docker("rm", "-fv", browser)
