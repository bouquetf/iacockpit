"""Observe Git and reconcile Jenkins admissions without running candidate code."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import sys
from threading import Event

from .source import report_rejection, revisions


def report(attempt):
    if not attempt:
        return 0
    identifier, status = attempt
    print(status, identifier, flush=True)
    return int(status != "queued")


def reconcile(registry):
    try:
        registry.reconcile()
        return 0
    except (OSError, KeyError, TypeError, ValueError):
        print("Cannot refresh Jenkins history. Showing last known state.", file=sys.stderr)
        return 1


def scan(registry):
    rejected = []
    code = reconcile(registry)
    for ref, sha in revisions(registry.config, rejected.append):
        code |= report(registry.admit(ref, sha))
    for ref in rejected:
        report_rejection(ref)
    return code or int(bool(rejected))


def watch(registry, cancelled):
    while not cancelled.is_set() and not registry.stopping():
        try:
            scan(registry)
        except (ValueError, OSError):
            print("Cannot read local refs", file=sys.stderr, flush=True)
        cancelled.wait(registry.config.poll_seconds)


@contextmanager
def background_watch(registry):
    with registry.exclusive(), ThreadPoolExecutor(max_workers=1) as pool:
        cancelled = Event()
        service = pool.submit(watch, registry, cancelled)
        try:
            yield service
        finally:
            cancelled.set()
            service.result()
