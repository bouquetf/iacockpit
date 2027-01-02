"""Consult the operator's independent attestation service from the trusted host."""

from contextlib import closing
import http.client
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import ssl
import subprocess
import tarfile
import tempfile
import time

from tools.diagnostics import unique_object

from . import observations, promotion, review
from .evidence import archive_file, check_archive_file

PROTOCOL = "iacockpit-attestation-v1"
LIMIT = 8192
SHA256 = re.compile("[0-9a-f]{64}")
FIELDS = ("installationSha256", "attempt", "job", "build", "requestedSha", "targetSha",
          "testedSha", "manifestSha256", "packageSha256")
ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError,
          http.client.HTTPException, sqlite3.Error, subprocess.SubprocessError, tarfile.TarError)
UNAVAILABLE = "Attestation unavailable. Ask the operator to restore the qualified service and retry."
INVALID = "Invalid attestation. Ask the operator to verify the service and its installation before retrying."
EVIDENCE = "Unverified evidence. Recheck the attempt, Jenkins result, Git tips and private proofs before retrying."
EXPORT = "Private promotion report unavailable or inconsistent. Ask the operator to check the review directory."
STATES = {
    "PENDING": "Attestation PENDING. Resume the same request when the service has finished.",
    "DENIED": "Attestation DENIED. Ask the operator to resolve the refusal before retrying.",
    "REVOKED": "Attestation REVOKED. Ask the operator to restore authorization before retrying.",
}


class Blocked(Exception):
    """Only fixed local diagnostics may cross the command boundary."""


def require(condition):
    if not condition:
        raise Blocked(INVALID)


class Service:
    def __init__(self, repository=None):
        root = Path.home() / ".iacockpit-ci" / "attestation-service"
        require(root.is_absolute() and root.resolve(strict=True) == root
                and not root.is_relative_to(promotion.CONTROL_ROOT)
                and (repository is None or not root.is_relative_to(repository)))
        for name in ("ca.pem", "client.pem", "client.key", "installation.sha256"):
            check_archive_file(root / name, 65536)
        self.installation = (root / "installation.sha256").read_text(encoding="ascii").removesuffix("\n")
        require(SHA256.fullmatch(self.installation))
        # Trust only the dedicated operator CA. Never prompt for a key or use a proxy.
        self.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.tls.load_verify_locations(cafile=root / "ca.pem")
        self.tls.load_cert_chain(root / "client.pem", root / "client.key", password=b"")
        self.exchange("GET", "/v1/status")

    def exchange(self, method, path, binding=None):
        nonce = secrets.token_hex(32)
        headers = {"X-Attestation-Nonce": nonce, "Cache-Control": "no-store"}
        body = None
        if method == "PUT":
            headers["Content-Type"] = "application/json"
            body = json.dumps(binding, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        # Both issuance and confirmation can run synchronous promotion checks.
        timeout = 5 if binding is None else 120
        with closing(http.client.HTTPSConnection("127.0.0.1", 9443, timeout=timeout, context=self.tls)) as connection:
            connection.request(method, path, body=body, headers=headers)
            response = connection.getresponse()
            if response.status != 200:
                raise Blocked(UNAVAILABLE)
            require(len(response.headers.get_all("Content-Type", [])) == 1
                    and response.headers.get_content_type() == "application/json")
            raw = response.read(LIMIT + 1)
            require(len(raw) <= LIMIT)
            if "Content-Length" in response.headers:
                require(response.headers.get_all("Content-Length") == [str(len(raw))]
                        and "Transfer-Encoding" not in response.headers)
        try:
            reply = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        except (ValueError, RecursionError):
            raise Blocked(INVALID) from None
        return self.validate(reply, nonce, binding)

    def validate(self, reply, nonce, binding):
        fields = {"protocol", "installationSha256", "nonce", "qualified", "state", "issuedAtMs", "expiresAtMs"}
        require(isinstance(reply, dict) and fields <= reply.keys())
        require(reply["protocol"] == PROTOCOL and reply["nonce"] == nonce
                and reply["installationSha256"] == self.installation and reply["qualified"] is True)
        start, end = reply["issuedAtMs"], reply["expiresAtMs"]
        require(type(start) is int and type(end) is int and start <= time.time_ns() // 1_000_000 < end
                and end - start <= 300_000)
        state = reply["state"]
        require(isinstance(state, str))
        if binding is not None:
            fields.add("binding")
            # JSON distinguishes integers from booleans and floating-point lookalikes.
            require(observations.digest(reply.get("binding")) == observations.digest(binding))
        if state in STATES:
            require(reply.keys() == fields)
            raise Blocked(STATES[state])
        if binding is None:
            require(reply.keys() == fields and state == "READY")
            return None
        require(state == "ACTIVE" and reply.keys() == fields | {"reviewSha256"})
        approved = reply["reviewSha256"]
        require(isinstance(approved, str) and SHA256.fullmatch(approved))
        self.active_until = end
        return approved


def preserve_report(config, attempt, details):
    """Publish a complete private report once, never replacing an existing entry."""
    directory = config.state.parent / "reviews"
    if (directory.resolve(strict=True) != directory or directory.is_relative_to(config.repository)
            or directory.is_relative_to(promotion.CONTROL_ROOT) or not re.fullmatch("[a-f0-9]{32}", attempt)):
        raise Blocked(EXPORT)
    path = directory / (attempt + ".promotion.txt")
    data = (details + "\nPromotion PASS\n").encode("utf-8")
    if not path.exists(follow_symlinks=False):
        # A same-directory hard link publishes the complete file without an overwrite window.
        with tempfile.NamedTemporaryFile(dir=directory, delete_on_close=False) as pending:
            if pending.write(data) != len(data):
                raise Blocked(EXPORT)
            pending.close()
            try:
                os.link(pending.name, path)
            except FileExistsError:
                pass
    with archive_file(path, len(data)) as report:
        if ((os.name == "posix" and os.fstat(report.fileno()).st_mode & 0o077)
                or report.read(len(data) + 1) != data):
            raise Blocked(EXPORT)


def decision(registry, row, pr):
    reason = UNAVAILABLE
    try:
        service = Service(registry.config.repository)
        reason = EVIDENCE
        context, _ = promotion.inputs(registry, row)
        promotion.check(type(pr) is int and pr > 0 and context["targetSha"])
        with registry.transaction(False) as db:
            promotion.check_observation(db, row, synchronized=registry.config.origin is not None)
        require(context["installationSha256"] == service.installation)
        binding = dict(pr=pr, contextSha256=observations.digest(context), **{key: context[key] for key in FIELDS})
        # The service owns persistent deduplication, including after a lost PUT response.
        path = "/v1/attestations/" + observations.digest(binding)
        reason = UNAVAILABLE
        approved = service.exchange("PUT", path, binding)
        reason = EVIDENCE
        result, details = promotion.decision(registry, row, approved)
        if result == "BLOCKED":
            return result, EVIDENCE
        if result == "FAIL":
            return result, "Required check failed."
        # Bind the actual verified review to the original request even if inputs changed during issuance.
        document = review.read_review(registry.config.state.parent, row["id"], approved)
        require(result == "PASS" and observations.digest(document["context"]) == binding["contextSha256"])
        reason = UNAVAILABLE
        require(service.exchange("GET", path, binding) == approved)
        reason = EVIDENCE
        # The confirmation round trip may race a new attempt, a changed Git tip or a replaced proof.
        if promotion.decision(registry, row, approved) != (result, details):
            return "BLOCKED", EVIDENCE
        require(time.time_ns() // 1_000_000 < service.active_until)
        reason = EXPORT
        preserve_report(registry.config, row["id"], details)
        return "PASS", "Independent attestation confirmed."
    except Blocked as error:
        return "BLOCKED", str(error)
    except promotion.Failure:
        return "FAIL", "Required check failed."
    except ERRORS:
        return "BLOCKED", reason


def main():
    try:
        Service()
    except Blocked as error:
        print("Attestation BLOCKED.", error)
        return 2
    except ERRORS:
        print("Attestation BLOCKED.", UNAVAILABLE)
        return 2
    print("Attestation READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
