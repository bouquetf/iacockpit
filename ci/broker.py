"""Serve two fixed Jenkins mailboxes. Jenkins alone schedules stages."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import tarfile
import time
from threading import Event
import uuid

from . import report
from .client import build_result, matches, parameters, positive_id
from .evidence import Evidence, check_archive_file, manifest_hash, public_reason, recover_evidence, success_issue
from .isolation import Sandbox, bounded, cleanup
from .registry import Registry
from .runner import browser
from .runner.probe import STAGES, docker
from .snapshot import MergeConflict
from .source import Config

INBOX = "/home/jenkins/mail/inbox"
ERRORS = (OSError, ValueError, TypeError, KeyError, sqlite3.Error, subprocess.SubprocessError, tarfile.TarError)


@dataclass(frozen=True)
class Request:
    agent: str
    job: str
    build: int
    attempt: str
    stage: str
    sent: int
    combined: bool = False

    @property
    def step(self):
        return ("combined-" if self.combined else "") + self.stage

    @classmethod
    def parse(cls, agent, message) -> "Request":
        match = re.fullmatch(r"027 (agent[12]) ([a-zA-Z0-9_-]{1,64}) ([1-9]\d{0,9}) "
                             r"([a-f0-9]{32}) (combined-)?([a-z]+) (\d{10})", message)
        if not match or match[1] != agent or match[6] not in STAGES:
            raise ValueError("Invalid request")
        return cls(agent, match[2], int(match[3]), match[4], match[6], int(match[7]), bool(match[5]))

    def active(self, registry):
        with registry.transaction(False) as db:
            row = db.execute("SELECT * FROM attempts WHERE id=?", (self.attempt,)).fetchone()
        client = registry.client
        path = f"/job/{self.job}/{self.build}/"
        if (not row or row["status"] != "running" or row["url"] != client.url + path
                or row["pipeline"] != "027" or (self.combined and not row["target_sha"])
                or row["job"] != self.job or row["repo"] != registry.config.alias
                or registry.config.job(row["ref"]) != self.job):
            raise ValueError("No matching admission")
        build = client.query(path + "api/json?tree=building,number,result,timestamp,description,"
                                    "actions[parameters[name,value]]")
        key = f"027 {self.agent} {self.job} {self.build} {self.attempt} {self.step}"
        elapsed = time.time() - build["timestamp"] / 1000
        if (build["building"] is not True or build["result"] is not None or build["number"] != self.build
                or build["description"] != key + " " + row["sha"] or not 0 <= elapsed < 1800 or not matches(build, parameters(row))):
            raise ValueError("Inactive Jenkins stage")
        return row


class Mailbox:
    def __init__(self, project, agent):
        self.project = project
        self.agent = agent
        self.container = None

    def connect(self):
        container = docker("ps", "--no-trunc", "-q", "--filter", "label=com.docker.compose.project=" + self.project,
                           "--filter", "label=com.docker.compose.service=" + self.agent)
        if not re.fullmatch("[0-9a-f]{64}", container):
            raise ValueError("Agent unavailable")
        mounts = json.loads(docker("inspect", "--format", "{{json .Mounts}}", container))
        if not any(m["Type"] == "volume" and m["Name"] == self.project + "_mail" + self.agent[-1]
                   and m["Destination"] == "/home/jenkins/mail" for m in mounts):
            raise ValueError("Unexpected mailbox")
        docker("exec", "-u", "0", container, "install", "-d", "-m", "700", "-o", "jenkins", INBOX)
        self.container = container

    def read(self):
        if not self.container:
            self.connect()
        return docker("exec", "-w", INBOX, self.container, "sh", "-ec",
                      "if test -f request && test ! -L request; then head -c 257 request; fi", timeout=5)

    def publish_receipt(self, request: Request, status, receipt):
        # One executor per agent. Only the broker can replace this reference outside the writable inbox.
        data = f"{request.attempt}-{request.build}-{request.step} {status} {receipt}\n".encode()
        docker("exec", "-i", "-u", "0", self.container, "sh", "-ec",
               "umask 022; cat > /run/iacockpit-receipt.tmp; "
               "mv -f /run/iacockpit-receipt.tmp /run/iacockpit-receipt", data=data, timeout=5)

    def reply(self, request: Request, status, duration, digest=None, *, reason=None):
        if type(duration) is not int or duration < 0:
            raise ValueError("Invalid stage duration")
        if status in ("PASS", "REUSED"):
            if reason is not None or (status == "REUSED" and request.step != "package"):
                raise ValueError("Invalid stage reply")
            if digest is not None and (request.stage != "package"
                                       or not re.fullmatch("build-only|[0-9a-f]{64}", digest)):
                raise ValueError("Invalid stage receipt")
        else:
            blocked = reason in ("runner-or-admission-unavailable", "cleanup-failed") or (
                reason == "merge-conflict" and request.step == "combined-quick")
            if digest is not None or not ((status == "FAIL" and reason == "check-failed")
                                          or (status == "BLOCKED" and blocked)):
                raise ValueError("Invalid stage reply")
        identity = f"{request.attempt}-{request.build}-{request.step}"
        data = f"{identity} {status} {duration} {digest or '-'} {reason or '-'}\n".encode()
        docker("exec", "-i", "-w", INBOX, self.container, "sh", "-ec",
               "cat > answer && mv -f answer reply", data=data, timeout=5)

    def mark_started(self, request: Request):
        # The runner entered step.sh. This does not certify that any tests ran.
        try:
            marker = dict(version=1, job=request.job, attempt=request.attempt, build=request.build, step=request.step)
            self.publish(request, json.dumps(marker).encode(), suffix=".started")
        except Exception:
            print(request.agent, request.step, "start marker unavailable", flush=True)

    def publish(self, request: Request, content, *, suffix=""):
        identity = f"{request.attempt}-{request.build}-{request.step}"
        docker("exec", "-i", "-w", INBOX, self.container, "sh", "-ec",
               'umask 077; cat > projection && mv -f projection "$1.json"', "publish", identity + suffix,
               data=content, timeout=5)


class Lane:
    def __init__(self, broker, agent):
        self.broker = broker
        self.mail = Mailbox(broker.project, agent)
        self.session = None
        self.pending_cleanup = None
        self.expired = None
        self.previous = None
        self.last = 0

    def release(self) -> str | None:
        if self.session is None:
            return None
        session = self.session
        self.session = None
        try:
            session.close()
        except ERRORS:
            # Closing is idempotent and restricted to this owner's attempt.
            try:
                session.close()
            except ERRORS:
                self.pending_cleanup = session.data["attempt"]
                outcome = "pending"
            else:
                outcome = "recovered"
            print(self.mail.agent, session.data["attempt"], "cleanup failed", outcome, flush=True)
            return outcome
        return None

    @staticmethod
    def check_age(request):
        if not -3 <= time.time() - request.sent < 60:
            raise ValueError("Expired request")

    def finish_previous(self, evidence):
        registry = self.broker.registry
        data = evidence.data
        with registry.transaction(False) as db:
            row = db.execute("SELECT * FROM attempts WHERE id=?", (data["attempt"],)).fetchone()
        path = f"/job/{data['job']}/{data['build']}/"
        if (not row or row["status"] != "finished" or row["result"] not in ("ABORTED", "FAILURE")
                or row["url"] != registry.client.url + path or row["repo"] != registry.config.alias
                or row["job"] != data["job"] or row["ref"] != data["ref"] or row["sha"] != data["requestedSha"]
                or registry.config.job(row["ref"]) != data["job"] or data["agent"] != self.mail.agent):
            raise ValueError("Previous admission not confirmed finished")
        build = registry.client.query(path + "api/json?tree=building,number,result,actions[parameters[name,value]]")
        if (positive_id(build["number"]) != data["build"] or build_result(build) != row["result"]
                or not matches(build, parameters(row))):
            raise ValueError("Previous Jenkins build not confirmed finished")
        recover_evidence(self.broker.root / row["id"], row, agent=self.mail.agent)

    def expire_session(self):
        if self.session and time.monotonic() - self.last > 60:
            self.expired = self.session.evidence
        if self.expired is None:
            return
        try:
            self.broker.registry.reconcile()
            self.finish_previous(self.expired)
            self.expired = None
        finally:
            # Release resources even when confirmation must wait for another poll.
            outcome = self.release()
        if outcome:
            raise ValueError("Expired session cleanup failed")

    def handle(self, request: Request, stop):
        registry = self.broker.registry
        start = time.monotonic()
        if request.agent != self.mail.agent:
            raise ValueError("Wrong mailbox")
        if self.expired is not None:
            raise ValueError("Expired session awaiting confirmation")
        self.check_age(request)
        registry.reconcile()
        row = request.active(registry)
        if self.session and request.attempt != self.session.data["attempt"]:
            if request.stage != STAGES[0] or (self.broker.root / request.attempt).exists():
                raise ValueError("Unexpected step")
            if stop.is_set() or Request.parse(self.mail.agent, self.mail.read()) != request:
                raise ValueError("Lost agent")
            self.finish_previous(self.session.evidence)
            if self.release():
                raise ValueError("Previous cleanup failed")
            self.check_age(request)
            row = request.active(registry)
        if self.session is None:
            if request.stage != STAGES[0]:
                raise ValueError("Missing session")
            # Never allocate a replacement runner while the previous one may still exist.
            if self.pending_cleanup is not None:
                cleanup(self.broker.owner, self.pending_cleanup)
                self.pending_cleanup = None
            evidence = Evidence(self.broker.root / request.attempt, row, request.agent,
                                request.build, self.broker.image, combined=request.combined)
            self.session = Sandbox(self.broker.owner, evidence)
            self.session.browser = self.broker.browser
        evidence = self.session.evidence
        index = STAGES.index(request.stage)
        if (request.attempt != evidence.data["attempt"] or request.build != evidence.data["build"]
                or request.combined != (evidence.data["phase"] == "combined")
                or evidence.stages[index]["status"] != "BLOCKED"
                or any(step["status"] != "PASS" for step in evidence.stages[:index])):
            raise ValueError("Unexpected step")

        def guard():
            if stop.is_set():
                raise ValueError("Interrupted")
            request.active(registry)
            if Request.parse(request.agent, self.mail.read()) != request:
                raise ValueError("Lost agent")

        terminal = False
        try:
            if not index:
                self.session.prepare(registry.config, guard)
            options = {"on_started": lambda: self.mail.mark_started(request)} if self.mail.container else {}
            reason, details, package = self.session.run(request.stage, guard, **options)
            guard()
            if reason == "verified":
                reason = success_issue(request.stage, details) or reason
            terminal = request.stage == "package" and (
                request.combined or not row["target_sha"] or evidence.data["mode"] == "fast-forward")
            if terminal and self.broker.browser and reason == "verified":
                browser_report = details.get("browser")
                if (not browser_report
                        or not browser.complete(browser_report, hashlib.sha256(package).hexdigest(), self.broker.browser)
                        or browser_report["profileSha256"] != browser.profile_hash(browser.scripts())):
                    reason, details = "package browser checks failed", {}
            status = "PASS" if reason == "verified" else "FAIL"
            if status != "PASS":
                package = None
        except MergeConflict:
            status, details, package, reason = "BLOCKED", {}, None, "merge conflict"
        except ERRORS as error:
            status, details, package = "BLOCKED", {}, None
            reason = "runner or admission unavailable: " + type(error).__name__
            # Recording the blocked stage can itself fail on the same locked manifest.
            print(request.agent, request.attempt, request.step, public_reason({"reason": reason}), flush=True)
        duration = int((time.monotonic() - start) * 1000)
        observations = {}
        if self.mail.container and self.session.runner and request.stage in ("java", "web"):
            deadline = time.monotonic() + 10

            def reporting_guard():
                if stop.is_set() or time.monotonic() > deadline:
                    raise TimeoutError("Report collection interrupted")

            try:
                observations = report.collect(request.stage, self.session.runner, reporting_guard, bounded, details)
            except Exception:
                # Optional diagnostics must never change the recorded promotion result.
                print(request.agent, request.step, "report unavailable", flush=True)
        if status != "PASS" or request.stage == STAGES[-1]:
            outcome = self.release()
            if outcome:
                details = dict(details, cleanup=outcome)
                if status == "PASS":
                    status, reason, package = "BLOCKED", "cleanup failed", None
        try:
            digest = evidence.record(request.stage, status, duration, reason, details, package=package)
            print(request.agent, request.attempt, request.step, status, duration, public_reason({"reason": reason}),
                  flush=True)
            self.last = time.monotonic()
            if status == "PASS" and request.stage == STAGES[-1] and evidence.data["mode"] == "fast-forward":
                status = "REUSED"
            if self.mail.container:
                try:
                    self.mail.publish(request, report.projection(request, evidence.data, status, duration,
                                                                reason, details, observations, self.broker.browser))
                except Exception:
                    print(request.agent, request.step, "publication unavailable", flush=True)
            if status == "BLOCKED":
                code = {"merge conflict": "merge-conflict", "cleanup failed": "cleanup-failed"}.get(
                    reason, "runner-or-admission-unavailable")
                self.mail.reply(request, status, duration, reason=code)
            elif status == "FAIL":
                self.mail.reply(request, status, duration, reason="check-failed")
            elif terminal:
                if self.broker.browser and manifest_hash(evidence.path) != digest:
                    raise ValueError("Changed qualification manifest")
                receipt = digest if self.broker.browser else "build-only"
                self.mail.publish_receipt(request, status, receipt)
                self.mail.reply(request, status, duration, receipt)
            else:
                self.mail.reply(request, status, duration)
        except ERRORS:
            self.release()
            raise

    def serve(self, stop):
        try:
            while not stop.wait(1):
                pending_reply: Request | None = None
                try:
                    self.expire_session()
                    message = self.mail.read()
                    if not message:
                        continue
                    request = Request.parse(self.mail.agent, message)
                    if request == self.previous:
                        continue
                    self.previous = pending_reply = request
                    self.handle(request, stop)
                except ERRORS:
                    print(self.mail.agent, "request unavailable", flush=True)
                    if pending_reply is not None:
                        try:
                            self.mail.reply(pending_reply, "BLOCKED", 0, reason="runner-or-admission-unavailable")
                        except ERRORS:
                            pass
                    self.mail.container = None
                    stop.wait(2)
        finally:
            self.release()


class Broker:
    def __init__(self, registry, project, image, *, browser=None):
        if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,62}", project) or not re.fullmatch("sha256:[0-9a-f]{64}", image):
            raise ValueError("Expected project and immutable image")
        if browser is not None and not re.fullmatch("sha256:[0-9a-f]{64}", browser):
            raise ValueError("Expected immutable browser image")
        self.browser = browser
        self.registry = registry
        self.project = project
        self.image = image
        self.root = registry.config.state.parent / "builds"
        self.owner = None

    def recover(self):
        if self.root.is_symlink() or self.root.is_junction():
            raise ValueError("Unexpected archive root")
        self.root.mkdir(exist_ok=True)
        marker = self.root / "owner"
        if not marker.exists(follow_symlinks=False):
            with marker.open("x") as stream:
                stream.write(uuid.uuid4().hex)
        check_archive_file(marker, 32)
        self.owner = marker.read_text()
        if not re.fullmatch("[a-f0-9]{32}", self.owner):
            raise ValueError("Invalid owner")
        cleanup(self.owner)
        rows = {row["id"]: row for row in self.registry.history()}
        for path in self.root.iterdir():
            if path.is_symlink() or path.is_junction():
                raise ValueError("Unexpected archive link")
            if path.name not in rows:
                if (re.fullmatch("[a-f0-9]{32}", path.name)
                        or path.is_dir() and (path / "manifest.json").exists(follow_symlinks=False)):
                    raise ValueError("Unknown attempt archive")
                continue
            row = rows[path.name]
            if not (path / "manifest.json").exists(follow_symlinks=False):
                # Multiple refs now share one job. Confirm the exact reservation
                # before creating the first manifest for an interrupted build.
                with self.registry.transaction(False) as db:
                    confirmed = db.execute(
                        "SELECT 1 FROM attempts WHERE id=? AND ref=? AND sha=? AND job=? AND url=?",
                        (row["id"], row["ref"], row["sha"], row["job"], row["url"]),
                    ).fetchone()
                if (not confirmed or row["repo"] != self.registry.config.alias
                        or self.registry.config.job(row["ref"]) != row["job"]
                        or not (row["url"] or "").startswith(self.registry.client.url + "/job/")):
                    raise ValueError("Unconfirmed interrupted admission")
            recover_evidence(path, row)

    def serve(self, stop):
        with closing(sqlite3.connect(self.registry.config.state.with_suffix(".broker"), timeout=0)) as lock:
            lock.execute("BEGIN EXCLUSIVE")
            self.recover()
            with ThreadPoolExecutor(max_workers=2) as pool:
                tasks = [pool.submit(Lane(self, agent).serve, stop) for agent in ("agent1", "agent2")]
                try:
                    while not stop.wait(1):
                        for task in tasks:
                            if task.done():
                                task.result()
                finally:
                    stop.set()
                for task in tasks:
                    task.result()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--browser", help="Approved browser image ID for package qualification")
    options = parser.parse_args()
    installation = Broker(Registry(Config.read(options.config)), options.project, options.image,
                          browser=options.browser)
    installation.serve(Event())
