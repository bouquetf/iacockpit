"""Observe Git and reconcile Jenkins admissions without running candidate code."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import sqlite3
import sys
from threading import Event

from .source import report_rejection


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


def deploy_pending(registry, runtime=None):
    from . import deployment

    try:
        if not deployment.configured(registry.config) or registry.stopping():
            return 0
        if runtime is None:
            from .deployment_runtime import Runtime

            runtime = Runtime(registry.config)
        reviewed = deployment.reconcile_reviews(registry)
        if not reviewed:
            print("TEST review rejected or blocked. Check the independent review and build evidence.", file=sys.stderr)
        if deployment.process(registry, runtime):
            return int(not reviewed)
    except (ImportError, sqlite3.Error, *deployment.ERRORS):
        pass
    print("TEST deployment unavailable or rejected. Check local deployment history.", file=sys.stderr)
    return 1


def scan(registry, runtime=None):
    rejected = []
    code = reconcile(registry)
    try:
        for attempt in registry.observe(rejected.append):
            code |= report(attempt)
    except ValueError:
        print("Cannot synchronize authorized Git refs", file=sys.stderr, flush=True)
        return 1
    for ref in rejected:
        report_rejection(ref)
    code |= deploy_pending(registry, runtime)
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
