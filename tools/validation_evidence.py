"""Local validation hints only. A trusted build must run all controls without this store."""

import json
import platform
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

if __package__:
    from tools import validation_metrics as metrics
else:
    import validation_metrics as metrics


def encode(value):
    return json.dumps(value, sort_keys=True, allow_nan=False).encode()


def manifest(files):
    """Fingerprint logical names and immutable file contents without storing source or paths."""
    if not isinstance(files, dict) or any(
        not isinstance(name, str) or not name.strip() or not isinstance(data, bytes)
        for name, data in files.items()
    ):
        raise ValueError("Unknown file set")
    return sorted((metrics.digest(name.encode()), metrics.digest(data)) for name, data in files.items())


@dataclass(frozen=True)
class Request:
    key: dict
    entries: dict

    @classmethod
    def snapshot(cls, *, control, origin, reference, inputs, dependencies, command,
                 tools, profile, environment, scope):
        """Use complete snapshots from the producer. Unknown scope or dependencies require a run."""
        if origin not in ("index", "worktree") or not inputs or any(
            not isinstance(value, str) or not value.strip() for value in (control, reference)
        ):
            raise ValueError("Unknown provenance or inputs")
        metadata = dict(command=command, tools=tools, profile=profile, environment=environment, scope=scope)
        if any(not isinstance(value, bytes) or not value.strip() for value in metadata.values()):
            raise ValueError("Unknown control metadata")
        entries = dict(inputs=manifest(inputs), dependencies=manifest(dependencies))
        key = dict(version=1, control=control, origin=origin, reference=reference)
        key.update({name: metrics.digest(encode(value)) for name, value in entries.items()})
        key.update({name: metrics.digest(value) for name, value in metadata.items()})
        return cls(key, entries)

    def proof(self, report):
        return dict(self.key, complete=True, status="pass", report=metrics.digest(report))

    def accepts(self, proof, report):
        """Check the shared v1 contract against a fresh snapshot and the original report bytes."""
        return isinstance(report, bytes) and bool(report.strip()) and encode(proof) == encode(self.proof(report))


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(data)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


class EvidenceStore:
    """Private local cache. Never authorize promotion, including on an exact hit."""

    def __init__(self, root, *, reference):
        self.root = Path(root)
        self.reference = reference

    def _index(self, request):
        return self.root / (metrics.digest(encode(request.key)) + ".json")

    def save(self, request, proof, report):
        """Publish the index last so interruption cannot promote a partial report."""
        if request.key["reference"] != self.reference or not request.accepts(proof, report):
            raise ValueError("Invalid evidence")
        atomic_write(self.root / (proof["report"] + ".report"), report)
        atomic_write(self._index(request), encode(dict(proof=proof, manifest=request.entries)))

    def lookup(self, request, *, for_promotion=False):
        """Return verified bytes for control-specific validation, or None for a mandatory run."""
        if for_promotion or request.key["reference"] != self.reference:
            return None
        try:
            data = self._index(request).read_bytes()
            proof = json.loads(data)["proof"]
            fingerprint = proof["report"]
            if not isinstance(fingerprint, str) or not re.fullmatch("[0-9a-f]{64}", fingerprint):
                return None
            report = (self.root / (fingerprint + ".report")).read_bytes()
            if request.accepts(proof, report) and data == encode(dict(proof=proof, manifest=request.entries)):
                return report
        except (OSError, ValueError, TypeError, KeyError, RecursionError):
            return None
        return None

    def check(self, control, source, run, *, full=False):
        """Benchmark adapter for immutable stdin. Bypass all local state for a full replay."""
        if full or not metrics.__file__:
            return run()
        try:
            request = Request.snapshot(
                control=control, origin="worktree", reference=self.reference,
                inputs={control: source},
                dependencies={"compiler": Path(metrics.__file__).read_bytes(),
                              "adapter": Path(__file__).read_bytes()},
                command=encode(metrics.COMMAND), tools=encode([sys.version, sys.executable]),
                profile=b"local-syntax-v1", environment=encode([platform.platform(), platform.machine()]),
                scope=b"stdin",
            )
        except (OSError, ValueError):
            return run()
        report = encode(dict(key=request.key, exit=0))
        if self.lookup(request) == report:
            return True
        result = run()
        if result is True:
            try:
                self.save(request, request.proof(report), report)
            except OSError:
                pass  # Cache availability never overrides a completed control.
        return result
