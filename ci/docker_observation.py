"""Optional Docker replay for a trusted two-branch observation host. No promotion API."""

from copy import deepcopy
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import tempfile

from . import host_collection, observation_host, observations, promotion, review
from .client import Jenkins
from .observations import require

_WORKER = """
import json, sys
sys.path.insert(0, '/reader')
from ci import observations
batch = json.load(sys.stdin)
if batch is None:
    print('READY')
elif len(batch) == 2 and all(observations.passed(document, context) for context, document in batch):
    print('CONSISTENT')
"""


class _BuildReader:
    """Expose just the terminal build query used by promotion._verified_inputs."""

    def __init__(self, config):
        self._client = Jenkins(config, None)
        self.url = self._client.url

    def query(self, path):
        require(re.fullmatch(r"/job/iacockpit-branches/[1-9][0-9]*/api/json\?tree=number,building,result,"
                             r"duration,timestamp,description,actions\[parameters\[name,value\]\]", path))
        return self._client.query(path)


def _replay(image, batch):
    require(isinstance(image, str) and re.fullmatch("sha256:[0-9a-f]{64}", image))
    payload = json.dumps(batch, allow_nan=False, separators=(",", ":")).encode()
    require(len(payload) <= 3 * review.REVIEW_LIMIT)
    name = "iacockpit-observe-" + secrets.token_hex(16)
    with tempfile.TemporaryDirectory() as directory:
        # Keep the temporary parent private. The container runs under a different UID.
        mount = Path(directory) / "reader"
        target = mount / "ci"
        for folder in (mount, target, target / "jenkins"):
            folder.mkdir()
            folder.chmod(0o755)
        for file in ("__init__.py", "observations.py", "source.py", "jenkins/jobs.json"):
            shutil.copyfile(Path(__file__).parent / file, target / file)
            (target / file).chmod(0o644)
        args = ["docker", "run", "--rm", "--name", name, "--pull=never", "--network=none",
                "--read-only", "--user=31073:31073", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                "--pids-limit=24", "--memory=96m", "--cpus=0.25",
                "--mount", f"type=bind,source={mount},target=/reader,readonly",
                "-i", "--entrypoint", "python", image, "-I", "-B", "-c", _WORKER]
        try:
            result = subprocess.run(args, input=payload, capture_output=True, timeout=30, check=True)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=15, check=True)
            raise
        require(result.stdout.strip() == (b"READY" if batch is None else b"CONSISTENT"))


def _reverse(block, peer):
    """Use the same readings from the witness's perspective."""
    other = deepcopy(block)
    other["contextSha256"] = observations.digest(peer)
    other["attempts"].reverse()
    for pair in other["isolation"]:
        for left, right in (("candidate", "peer"), ("candidateReadsOwn", "peerReadsOwn"),
                            ("candidateReadsPeer", "peerReadsCandidate")):
            pair[left], pair[right] = pair[right], pair[left]
    return other


def replay_pair(image, block, contexts, counters):
    """Check all seven measurements for each attempt. Never infer missing host counters."""
    first, peer = contexts
    require(set(counters) == {first["attempt"], peer["attempt"]})
    batch = []
    for context, evidence in zip(contexts, (block, _reverse(block, peer)), strict=True):
        extra = counters[context["attempt"]]
        observations.fields(extra, "detectionMs", "residualResources", "leakedMarkers")
        measures = observations.replay(evidence, context)
        document = dict(observations=evidence, measurements={**measures, **extra})
        require(observations.passed(document, context))
        batch.append((context, document))
    _replay(image, batch)
    return {context["attempt"]: document for context, document in batch}


def observe_pair(config, target, candidate, witness, baseline, events, counters, *, image=None):
    """Opt in on the trusted host only. Return private observations or raise on any failure.

    The host opens events before admission and supplies counters() after cleanup.
    Neither callback nor the immutable local image ID may come from a candidate.
    """
    if image is None:
        return None
    require(callable(events) and callable(counters))
    registry = observation_host.ReadRegistry(config, _BuildReader(config))
    installation = observation_host.check_batch(registry, target, candidate, witness, baseline)
    _replay(image, None)
    block, contexts, rows = host_collection.collect_pair(registry, target, candidate, witness, events)
    documents = replay_pair(image, block, contexts, counters())
    for row in rows:
        promotion.local_tips(config, row)
    require(registry.history() == rows and promotion.installation(config) == installation)
    return documents
