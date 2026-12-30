"""Adapters for a trusted, read-only review host. Never run from a PR checkout."""

from contextlib import closing, contextmanager
import re
import sqlite3
import time

from . import attestation, host_collection, observations, promotion, review
from .evidence import archive_file
from .isolation import owned
from .promotion import check
from .runner.probe import docker
from .sampling import sample_runner
from .source import MASTER, sync_refs, valid_sha


def sample_events(owner, attempts):
    """Poll only containers of the dedicated broker and the two admitted attempts."""
    check(re.fullmatch("[0-9a-f]{32}", owner) and len(attempts) == 2)
    check(len(set(attempts)) == 2 and all(re.fullmatch("[0-9a-f]{32}", key) for key in attempts))
    listing = docker("ps", "--no-trunc", "--filter", "label=" + owned(owner), "--format",
                     '{{.ID}} {{.Names}} {{.Label "iacockpit.ci.attempt"}}', timeout=5)
    for line in listing.splitlines():
        identifier, name, key = line.split()
        role = name.rsplit("-", 1)[-1]
        if role not in observations.LIMITS:
            continue
        check(key in attempts and re.fullmatch("[0-9a-f]{64}", identifier))
        reading = sample_runner(identifier)
        if reading is None:
            continue  # Container exited. Never invent a sample for it.
        _, _, memory, temporary = reading
        check(not observations.saturated(role, memory, temporary))
        yield dict(kind="sample", attempt=key, id=identifier, role=role,
                   atMs=time.time_ns() // 1_000_000, memoryBytes=memory, tmpKiB=temporary)


class ReadRegistry:
    """Open an existing v7 registry without migrations or an admission client."""

    def __init__(self, config, query_client):
        self.config = config
        self.client = query_client
        check(query_client.url == f"http://127.0.0.1:{config.port}")

    @contextmanager
    def transaction(self, write=False):
        path = self.config.state
        check(write is False and path.is_file() and not path.is_symlink())
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            check(db.execute("PRAGMA user_version").fetchone() == (7,))
            check(db.execute("SELECT path,alias,port FROM control").fetchall() ==
                  [(self.config.key, self.config.alias, self.config.port)])
            db.row_factory = sqlite3.Row
            yield db

    def history(self):
        with self.transaction() as db:
            return [dict(row) for row in db.execute("SELECT * FROM attempts ORDER BY rowid")]


class HostAuthority:
    """Bind the host's live mandate resolver to an independent read-only export."""

    def __init__(self, resolve_live, exports, config):
        # Both inputs belong to the independently administered host, never to the request.
        check(exports.is_absolute() and exports.resolve(strict=True) == exports and exports.is_dir())
        for root in (config.repository, config.state.parent):
            check(not exports.is_relative_to(root) and not root.is_relative_to(exports))
        self.current = resolve_live
        self.exports = exports

    def original(self, mandate):
        check(mandate == self.current())
        mandate.scope.validate()
        check(self.exports.resolve(strict=True) == self.exports)
        path = self.exports / (mandate.scope.attempt + ".json")
        with archive_file(path, review.REVIEW_LIMIT) as stream:
            return stream.read(review.REVIEW_LIMIT + 1)


def observe(request, registry, authority):
    """The host binds both adapters before accepting a request. No receipt is issued."""
    ready = attestation.preflight(request, authority)
    if ready["status"] != "READY":
        return ready
    return attestation.verify(request, authority, registry)


def check_batch(registry, target, candidate, witness, baseline):
    """Reject known-incompatible setups before starting any costly paired build.

    baseline is the trusted reader's requirements template from a previous build.
    It proves format compatibility only. Never copy its values into a new review.
    """
    context = baseline.get("context", {})
    check(type(context.get("timestampMs")) is int and context["timestampMs"] > 0)
    check(re.fullmatch("[0-9a-f]{64}", context.get("installationSha256", "")))
    check(baseline.get("observations") == observations.template(context))
    config = registry.config
    refs = sync_refs([candidate[0], witness[0], MASTER])
    check(len(set(refs)) == 3 and set(config.refs) == set(refs) and config.target == MASTER)
    check(config.origin and valid_sha(target) and not registry.history())
    for ref, sha in (candidate, witness):
        check(valid_sha(sha) and len(sha) == len(target) and config.target_tip(ref) == (MASTER, target))
        promotion.local_tips(config, dict(repo=config.alias, job=config.job(ref), ref=ref, sha=sha,
                                          target_ref=MASTER, target_sha=target))
    return promotion.installation(config)


def observe_batch(registry, target, candidate, witness, baseline, events):
    """Open the host stream only after checking the selected pair and reader."""
    installation = check_batch(registry, target, candidate, witness, baseline)
    block = host_collection.collect(registry, target, candidate, witness, events)
    check(promotion.installation(registry.config) == installation)
    return block
