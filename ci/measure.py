"""CI-1: synthetic local Git repository and Jenkins agent intervals."""

import json
import os
import subprocess
import re
import platform
import time
from pathlib import Path

from .registry import Registry
from .test_cluster import Cluster
from .service import background_watch
from .source import Config


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    result = subprocess.run(
        ["git", "-c", "user.name=CI", "-c", "user.email=ci@example.invalid", *args],
        cwd=repo, env=env, capture_output=True, timeout=15,
    )
    if result.returncode:
        raise ValueError("Synthetic Git operation failed")
    return result.stdout.decode("ascii").strip()


def fixture(root, port=18080):
    repo = root / "candidate"
    repo.mkdir()
    git(repo, "init", "--template=", "-b", "excluded")
    config = root / "monitor.json"
    settings = json.loads(Path(__file__).with_name("example.json").read_bytes())
    settings.pop("origin")
    config.write_text(json.dumps(dict(settings, port=port, refs=["refs/heads/main", "refs/heads/review"])))
    return repo, config


def interval(cluster, row):
    build = row["url"].removeprefix(cluster.url)
    status, _, log = cluster.request(build + "consoleText")
    start = re.findall(rf"Started {row['id']} on (agent[12]) at (\d+)", log)
    end = re.findall(rf"Accepted {row['sha']} at (\d+)", log)
    if status != 200 or len(start) != 1 or len(end) != 1:
        raise ValueError("Missing or repeated agent interval")
    return dict(job=row["job"], ref=row["ref"], agent=start[0][0], start_ms=int(start[0][1]), end_ms=int(end[0]))


def peak(intervals):
    active = {}
    maximum = 0
    for item in sorted(intervals, key=lambda i: i["start_ms"]):
        start, end = item["start_ms"], item["end_ms"]
        active = {ref: data for ref, data in active.items() if data["end_ms"] > start}
        if (item["ref"] in active or any(other["agent"] == item["agent"] for other in active.values())
                or not 0 < end - start < 1800000):
            raise ValueError("Invalid agent occupancy")
        active[item["ref"]] = item
        maximum = max(maximum, len(active))
    return maximum


def series(registry, cluster, number, service):
    repo = registry.config.repository
    starts = {}
    for ref in registry.config.refs:
        git(repo, "commit", "--allow-empty", "-m", f"Sample {number} {ref}")
        sha = git(repo, "rev-parse", "HEAD")
        starts[ref, sha] = time.time()
        git(repo, "update-ref", ref, sha)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        if service.done():
            service.result()
            raise ValueError("Observer stopped")
        history = registry.history()
        rows = [r for r in history if (r["ref"], r["sha"]) in starts]
        if len(rows) == 2 and all(r["result"] == "SUCCESS" for r in rows):
            break
        time.sleep(0.2)
    else:
        raise TimeoutError("Missing successful admissions")

    delays: list[float] = [r["admitted"] - starts[r["ref"], r["sha"]] for r in rows]
    intervals = [interval(cluster, row) for row in rows]
    maximum = peak(intervals)
    print(json.dumps(dict(series=number, detection_s=delays, maximum_s=max(delays),
                          peak=maximum, intervals=intervals, attempts=[dict(r) for r in rows])), flush=True)
    if len(history) != 2 * (number + 1) or maximum != 2 or min(delays) < 0 or max(delays) >= 60:
        raise ValueError("CI-1 threshold exceeded")
    return intervals


def measure():
    started = time.monotonic()
    with Cluster(hold=5) as cluster:
        print(json.dumps(dict(project=cluster.project, startup_s=time.monotonic() - started,
                              python=platform.python_version(), images=cluster.compose("images", "-q"),
                              timeout_s=1800)), flush=True)
        _, path = fixture(cluster.home, cluster.port)
        registry = Registry(Config.read(path))
        intervals = []
        with background_watch(registry) as service:
            for index in range(4):
                intervals.extend(series(registry, cluster, index, service))
                if not index:
                    ids = cluster.compose("ps", "-q").splitlines()
                    print(subprocess.check_output(
                        ["docker", "stats", "--no-stream", "--format", "{{.Name}} {{.CPUPerc}} {{.MemUsage}}", *ids],
                        text=True, timeout=30
                    ))
        for job in {registry.config.job(ref) for ref in registry.config.refs}:
            builds = cluster.get(f"/job/{job}/api/json?tree=allBuilds[number]")["allBuilds"]
            if len(builds) != 8:
                raise ValueError("Unexpected Jenkins build count")
        print(json.dumps(dict(peak=peak(intervals), successes=len(intervals))))
        cleanup = time.monotonic()
    print(json.dumps(dict(cleanup_s=time.monotonic() - cleanup)))
    return 0
