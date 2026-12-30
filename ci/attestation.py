"""Read-only checks for an independently operated PR evidence service."""

from dataclasses import dataclass
import re
import time
from typing import Protocol

from tools.inspection_inputs import decode

from . import promotion, review
from .evidence import archive_file
from .promotion import check
from .source import JOBS, MASTER, valid_sha


@dataclass(frozen=True)
class Request:
    repository: str
    pr: int
    attempt: str
    job: str
    build: int
    source: str
    target: str
    installationSha256: str

    def validate(self):
        check(self.repository == "iacockpit" and self.job == JOBS[self.repository]["branches"])
        check(type(self.pr) is int and self.pr > 0 and type(self.build) is int and self.build > 0)
        check(re.fullmatch("[a-f0-9]{32}", self.attempt))
        check(valid_sha(self.source) and valid_sha(self.target) and len(self.source) == len(self.target))
        check(re.fullmatch("[a-f0-9]{64}", self.installationSha256))


@dataclass(frozen=True)
class Mandate:
    scope: Request
    reference: str
    kind: str
    producer: str
    verifier: str
    consumer: str
    channel: str
    starts: int
    expires: int
    read_only: bool


class Authority(Protocol):
    """Trusted host adapter. Never construct from a candidate request."""

    def current(self) -> Mandate | None:
        """Resolve the authenticated reader, active mandate, channel and live PR tips."""

    def original(self, mandate: Mandate) -> bytes:
        """Read the exact independent export backed by original reports and manual records."""


def authorized(scope, authority):
    scope.validate()
    check(callable(authority.original))
    mandate = authority.current()
    check(isinstance(mandate, Mandate) and mandate.read_only is True)
    mandate.scope.validate()
    check(mandate.scope == scope and mandate.kind in ("operator", "service"))
    actors = (mandate.producer, mandate.verifier, mandate.consumer)
    for name in (*actors, mandate.reference, mandate.channel):
        check(re.fullmatch("[a-z0-9][a-z0-9._-]{0,127}", name))
    check(len(set(actors)) == 3)
    check(type(mandate.starts) is int and type(mandate.expires) is int)
    check(0 <= mandate.starts <= time.time() < mandate.expires)
    return mandate


def preflight(request, authority: Authority):
    """Check availability only. No CI evidence or approval is read or produced."""
    try:
        authorized(Request(**request), authority)
    except Exception:
        # Adapter exceptions can include private details.
        return dict(status="BLOCKED", reason="mandate-unavailable")
    return dict(status="READY", reason="reader-available")


def attempt(registry, scope):
    with registry.transaction(False) as db:
        row, = db.execute("SELECT * FROM attempts WHERE id=?", (scope.attempt,))
        check(row["repo"] == scope.repository and row["job"] == scope.job)
        check(row["sha"] == scope.source and row["target_sha"] == scope.target and row["target_ref"] == MASTER)
        check(row["status"] == "finished" and row["result"] == "SUCCESS")
        check(row["url"] == f"{registry.client.url}/job/{scope.job}/{scope.build}/")
        promotion.check_observation(db, row)
        return dict(row)


def original_review(root, scope, original):
    check(type(original) is bytes and 0 < len(original) <= review.REVIEW_LIMIT)
    directory = root / "reviews"
    check(not directory.is_symlink() and not directory.is_junction())
    with archive_file(directory / (scope.attempt + ".json"), review.REVIEW_LIMIT) as stream:
        check(stream.read(review.REVIEW_LIMIT + 1) == original)
    return decode(original)


def verify(request, authority: Authority, registry):
    """Observe a single attempt. Never issue, deposit or consume a receipt."""
    reason = "mandate-unavailable"
    try:
        scope = Request(**request)
        mandate = authorized(scope, authority)
        reason = "attempt-mismatch"
        check(promotion.installation(registry.config) == scope.installationSha256)
        row = attempt(registry, scope)
        reason = "evidence-unavailable"
        # Avoid promotion.inputs(), which can synchronize and write to the host clone.
        context, snapshots = promotion._verified_inputs(registry, row)
        check(context["installationSha256"] == scope.installationSha256)
        check(context["attempt"] == scope.attempt and context["build"] == scope.build)
        check(context["requestedSha"] == scope.source and context["targetSha"] == scope.target)
        root = registry.config.state.parent
        document = original_review(root, scope, authority.original(mandate))
        result, _ = review.compare(document, context, snapshots)
        review.verify_collection(root, scope.attempt, document["observations"])
        reason = "scope-changed"
        promotion.local_tips(registry.config, row)
        check(attempt(registry, scope) == row)
        check(promotion.installation(registry.config) == scope.installationSha256)
        check(authorized(scope, authority) == mandate)
        if result == "PASS":
            return dict(status="MATCH", reason="evidence-consistent")
        check(result == "FAIL")
        return dict(status="FAIL", reason="checks-failed")
    except Exception:
        return dict(status="BLOCKED", reason=reason)
