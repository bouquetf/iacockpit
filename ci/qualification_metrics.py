"""Sample disposable qualification resources and measure the two-branch Jenkins workload."""

from contextlib import contextmanager
import json
import re
import secrets
import time

from . import promotion
from .client import build_result, matches, parameters, positive_id
from .evidence import manifest_hash, public_reason, verified_passes
from .isolation import owned
from .measure import git, peak
from .registry import Registry
from .runner import browser
from .runner.probe import docker
from .service import background_watch
from .source import MASTER
from .test_build import report_peaks, sample_runner

# GiB per container, with app and browser sharing the retired build runner's budget.
LIMITS = {"runner": (8, 10), "app": (5, 8), "browser": (3, 2)}


def sample_resources(owner, samples):
    listing = docker("ps", "--no-trunc", "--filter", "label=" + owned(owner), "--format",
                     '{{.ID}} {{.Names}} {{.Label "iacockpit.ci.attempt"}}', timeout=5)
    active = set()
    for line in listing.splitlines():
        identifier, name, attempt = line.split()
        role = name.rsplit("-", 1)[-1]
        if role not in LIMITS:
            continue
        if not re.fullmatch("[a-f0-9]{64}", identifier) or not re.fullmatch("[a-f0-9]{32}", attempt):
            raise ValueError("Invalid resource identity")
        reading = sample_runner(identifier)
        if reading is None:
            continue
        memory, temporary = LIMITS[role]
        if reading[2] >= memory * 2 ** 30 or reading[3] >= temporary * 2 ** 20:
            print("Resource saturation on", attempt, role, flush=True)
            raise ValueError(f"Resource saturation on {attempt} {role}")
        samples.setdefault((attempt, role, identifier), []).append(reading)
        active.add((attempt, role))
    return active


def check_release_pair(apps, browsers, checks):
    """Each browser shares only its own application's internal network namespace."""
    checks.assertEqual(len(set(apps.values())), 2)
    if browsers:
        checks.assertEqual(set(browsers), set(apps))
        checks.assertEqual(len(set(browsers.values())), 2)
    identifiers = [*apps.values(), *browsers.values()]
    nodes = {node["Id"]: node for node in json.loads(docker("inspect", *identifiers, timeout=5))}
    checks.assertEqual(set(nodes), set(identifiers))
    networks = set()
    for role, containers in (("app", apps), ("browser", browsers)):
        for attempt, identifier in containers.items():
            node = nodes[identifier]
            checks.assertTrue(node["State"]["Running"])
            checks.assertEqual(node["Config"]["Labels"]["iacockpit.ci.attempt"], attempt)
            host = node["HostConfig"]
            checks.assertFalse(host["Privileged"] or host["PortBindings"] or host["Binds"])
            checks.assertTrue(host["ReadonlyRootfs"])
            checks.assertEqual(host["CapDrop"], ["ALL"])
            checks.assertTrue(all(m["Type"] == "tmpfs" for m in node["Mounts"]))
            memory, temporary = LIMITS[role]
            checks.assertEqual(host["Memory"], memory * 2 ** 30)
            checks.assertEqual(host["NanoCpus"], 2_000_000_000)
            checks.assertIn(f"size={temporary}g", host["Tmpfs"]["/tmp"].split(","))
            if role == "browser":
                checks.assertEqual(host["NetworkMode"], "container:" + apps[attempt])
                continue
            endpoint, = node["NetworkSettings"]["Networks"].values()
            network = endpoint["NetworkID"]
            net, = json.loads(docker("network", "inspect", network, timeout=5))
            checks.assertTrue(net["Internal"])
            checks.assertEqual(net["Options"]["com.docker.network.bridge.gateway_mode_ipv4"], "isolated")
            checks.assertEqual(net["Labels"]["iacockpit.ci.attempt"], attempt)
            checks.assertIn(identifier, net["Containers"])
            checks.assertEqual(len(net["Containers"]), 2)
            networks.add(network)
    checks.assertEqual(len(networks), 2)


def observe_separation(owner, samples, active, observed, checks, markers):
    current = {role: {} for role in LIMITS}
    for attempt, role, identifier in samples:
        if (attempt, role) in active:
            current[role][attempt] = identifier
    for role, containers in current.items():
        checks.assertLessEqual(len(containers), 2)
        if role in observed or len(containers) != 2:
            continue
        if role == "runner":
            checks.assertEqual(checks.inspect_sandboxes(owner), containers)
        else:
            check_release_pair(current["app"], containers if role == "browser" else {}, checks)
        checks.check_separation(list(containers.values()), markers)
        observed.add(role)
        print("Simultaneous isolation verified", role, *containers, flush=True)


def measured_batch(broker, starts, checks, markers):
    registry = broker.registry
    samples = {}
    observed = set()
    while time.time() - min(starts.values()) < 1800:
        registry.reconcile()
        rows = registry.history()
        checks.assertCountEqual([(row["ref"], row["sha"]) for row in rows], starts.keys())
        active = sample_resources(broker.owner, samples)
        observe_separation(broker.owner, samples, active, observed, checks, markers)
        if all(row["result"] for row in rows):
            break
        time.sleep(2)
    else:
        raise TimeoutError("Qualification batch exceeded 30 minutes")
    errors = []
    with observation(errors, "Owned resources remain or cleanup cannot be verified"):
        checks.assert_clean(broker.owner)
    for (attempt, role, identifier), readings in samples.items():
        with observation(errors, f"Insufficient samples for {attempt} {role}"):
            report_peaks(f"{attempt} {role} {identifier[:12]}", readings)
    for row in rows:
        seen = {role for attempt, role, _ in samples if attempt == row["id"]}
        for role in sorted(set(LIMITS) - seen):
            errors.append("Missing samples for " + role)
            print("Missing samples for", role, row["id"], flush=True)
    if errors:
        print("crossAccess unavailable, incomplete resource evidence", flush=True)
    elif observed == set(LIMITS):
        print("Sampled simultaneous pairs crossAccess 0", flush=True)
    else:
        print("crossAccess unavailable, no simultaneous observation for", *sorted(set(LIMITS) - observed),
              flush=True)
    checks.assertEqual(observed, set(LIMITS), "Missing simultaneous isolation observation")
    checks.assertFalse(errors)
    return rows


def archive(folder, row, errors, markers):
    """Report only validated fields, including rejected phases with no retained package."""
    from .qualify_probe import print_reports

    started = time.monotonic()
    try:
        initial, combined = verified_passes(folder, row)
        manifest = combined or initial
        cumulative = sum(s["durationMs"] for m in (initial, combined) if m for s in m["stages"])
        print("cumulativeMs", cumulative, flush=True)
        for current in (initial, combined):
            if current is None:
                continue
            path = folder / "combined" if current is combined else folder
            digest = manifest_hash(path)
            print("phase", current["phase"], "testedSha", current["testedSha"] or "unavailable (not executed)",
                  "status", current["status"], "manifestSha256", digest, flush=True)
            failed = next((stage for stage in current["stages"] if stage["status"] != "PASS"), None)
            if failed:
                reason = public_reason(failed)
                print("stage", failed["id"], failed["status"], reason, flush=True)
                errors.append(reason)
            package = current["stages"][-1]
            if package["sha256"]:
                print("packageReportSha256", package["sha256"], flush=True)
            report = print_reports(path, current, markers)
        if not report:
            print("Browser cases and traces unavailable (no browser report)", flush=True)
        else:
            print("browserMs", report["durationMs"], browser.VERSIONS, flush=True)
        return manifest, digest, report, cumulative
    finally:
        print("collectionMs", round((time.monotonic() - started) * 1000), flush=True)


def check_package(broker, row, source, target, receipt, elapsed, checks):
    manifest, digest, report, cumulative = receipt
    checks.assertEqual(row["target_sha"], target)
    checks.assertEqual(row["result"], "SUCCESS")
    checks.assertEqual(manifest["status"], "PASS")
    if row["ref"] == MASTER:
        checks.assertEqual((row["sha"], row["target_ref"], target), (source, "", ""))
        checks.assertEqual((manifest["phase"], manifest["mode"], manifest["testedSha"]),
                           ("source", "source", source))
    elif row["sha"] == source:
        checks.assertEqual(manifest["phase"], "combined")
        checks.assertEqual(manifest["mode"], "merge")
        checks.assertEqual(manifest["parents"], [target, source])
    else:
        checks.assertEqual(manifest["phase"], "source")
        checks.assertEqual(manifest["mode"], "fast-forward")
    checks.assertTrue(browser.complete(report, manifest["components"][0]["sha256"], broker.browser))
    checks.assertEqual(report["profileSha256"], browser.profile_hash(browser.scripts()))
    checks.assertEqual(promotion.terminal(broker.registry, row, manifest, digest), elapsed)
    checks.assertLessEqual(cumulative, elapsed)


def queue_wait(row, start_ms, event):
    """A delayed POST response or reconciliation can follow either Jenkins start marker."""
    delay = start_ms - round(row["admitted"] * 1000)
    if delay < 0:
        return f"unavailable ({event} before admission acknowledgement)"
    return delay


def build_timing(registry, row, path, number, checks):
    """Failure builds have a duration but no successful qualification receipt."""
    build = registry.client.query(path + "api/json?tree=number,building,result,timestamp,duration,"
                                         "actions[parameters[name,value]]")
    checks.assertEqual(positive_id(build["number"]), number)
    checks.assertEqual(row["status"], "finished")
    checks.assertEqual(build_result(build), row["result"])
    fields = parameters(row)
    action, = [item for item in build["actions"] if "parameters" in item]
    checks.assertEqual(len(action["parameters"]), len(fields))
    checks.assertTrue(matches(build, fields))
    duration = positive_id(build["duration"])
    print("jenkinsMs", duration, flush=True)
    timestamp = positive_id(build["timestamp"])
    print("jenkinsTimestampMs", timestamp, "queueMs", queue_wait(row, timestamp, "build started"), flush=True)
    return duration


def agent_interval(cluster, row, path, checks):
    status, _, console = cluster.request(path + "consoleText")
    checks.assertEqual(status, 200)
    attempt = row["id"]
    (agent, start), = re.findall(rf"Started {attempt} on (agent[12]) at (\d+)", console)
    begin = int(start)
    # This includes scheduling overhead from admission acknowledgement to node entry.
    queue = queue_wait(row, begin, "agent started")
    print("agent", agent, "startMs", begin, "queueToAgentMs", queue, flush=True)
    end, = re.findall(rf"Completed {attempt} at (\d+)", console)
    print("endMs", int(end), flush=True)
    return dict(job=row["job"], ref=row["ref"], agent=agent, start_ms=begin, end_ms=int(end))


@contextmanager
def observation(errors, message):
    """Continue independent observations without disclosing exception text or raw payloads."""
    try:
        yield
    except Exception:
        errors.append(message)
        print(message, flush=True)


def interval(cluster, broker, row, target, source, start, checks, markers):
    attempt = row["id"]
    checks.assertRegex(attempt, r"\A[a-f0-9]{32}\Z")
    checks.assertEqual(row["job"], broker.registry.config.job(row["ref"]))
    folder = broker.root / attempt
    result = row["result"] if row["result"] in ("SUCCESS", "FAILURE", "ABORTED", "UNSTABLE") else "unavailable"
    print("Qualification attempt", attempt, row["job"], "requestedSha", row["sha"], "Jenkins", result, flush=True)
    errors = []
    with observation(errors, "Missing or inconsistent detection or admission"):
        delay = row["detected"] - start
        admission = row["admitted"] - start
        print("detectionMs", round(delay * 1000), "admissionMs", round(admission * 1000),
              "detectionToAdmissionMs", round((admission - delay) * 1000), flush=True)
        checks.assertTrue(0 <= delay <= admission)
    receipt = elapsed = sample = None
    with observation(errors, "Archive details unavailable (missing or invalid verified evidence)"):
        receipt = archive(folder, row, errors, markers)
    with observation(errors, "Build and timing unavailable (missing or invalid Jenkins identity)"):
        path = row["url"].removeprefix(cluster.url)
        checks.assertEqual(row["url"], broker.registry.client.url + path)
        number = int(re.fullmatch(rf"/job/{row['job']}/([1-9]\d*)/", path)[1])
        print("build", number, flush=True)
        with observation(errors, "jenkinsMs unavailable (missing or mismatched terminal build)"):
            elapsed = build_timing(broker.registry, row, path, number, checks)
        with observation(errors, "endMs unavailable (missing or invalid Started/Completed markers)"):
            sample = agent_interval(cluster, row, path, checks)
            sample["duration_ms"] = elapsed
            if receipt:
                checks.assertEqual(sample["agent"], receipt[0]["agent"])
        if receipt:
            with observation(errors, "Disclosure check failed or outputs unavailable"):
                checks.check_outputs(cluster, folder, row, markers)
        else:
            print("Disclosure check unavailable (unverified archive)", flush=True)
    if result != "SUCCESS":
        errors.append("Jenkins " + result)
    elif receipt:
        with observation(errors, "Invalid package, receipt or cumulative budget"):
            check_package(broker, row, source, target, receipt, elapsed, checks)
    print("Attempt", "REJECTED" if errors else "PASS", attempt, flush=True)
    return sample, errors


def wait_agent_starts(cluster, registry, admissions, starts, checks):
    """Jenkins can report a running build before it holds the branch lock or enters a node."""
    expected = {row["id"]: (row["ref"], row["sha"]) for row in admissions}
    checks.assertEqual(len(expected), 2)
    remaining = min(starts.values()) + 1800 - time.time()
    deadline = time.monotonic() + min(90, remaining)
    while time.monotonic() < deadline:
        registry.reconcile()
        rows = registry.history()
        checks.assertEqual({row["id"]: (row["ref"], row["sha"]) for row in rows}, expected)
        agents = {}
        for row in rows:
            checks.assertNotIn(row["status"], ("finished", "rejected", "stopped"))
            if row["status"] != "running":
                continue
            path = row["url"].removeprefix(cluster.url)
            checks.assertEqual(row["url"], registry.client.url + path)
            checks.assertRegex(path, rf"^/job/{re.escape(row['job'])}/[1-9]\d*/$")
            status, _, console = cluster.request(path + "consoleText")
            checks.assertEqual(status, 200)
            attempt = row["id"]
            markers = re.findall(rf"Started {attempt} on (agent[12]) at (\d+)", console)
            if markers:
                (agent, _), = markers
                agents[attempt] = agent
        if len(agents) == 2:
            checks.assertEqual(set(agents.values()), {"agent1", "agent2"})
            if time.monotonic() < deadline:
                return
            break
        time.sleep(0.2)
    raise TimeoutError("Missing simultaneous agent starts")


def concurrency(cluster, broker, checks, target, source):
    config = broker.registry.config
    main, branch = config.refs
    repo = config.repository
    tree = target + "^{tree}"
    review = git(repo, "commit-tree", tree, "-p", target, "-m", "review")
    successor = git(repo, "commit-tree", tree, "-p", review, "-m", "successor")
    starts = {}
    markers = [secrets.token_hex().encode(), secrets.token_hex().encode()]
    markers += [(cluster.home / item).read_bytes() for item in ("admin.password", "adapter.token")]
    errors = []
    rows = None
    interrupted = False
    failure = "Initial admission or agent start verification failed"
    try:
        # Admit both fast-forwards together so their single-pass packages can overlap.
        for ref, sha in ((main, successor), (branch, review)):
            starts[ref, sha] = time.time()
            git(repo, "update-ref", ref, sha)
        with background_watch(broker.registry):
            admissions = checks.wait_admissions(broker.registry, starts)
        wait_agent_starts(cluster, broker.registry, admissions, starts, checks)
        failure = "Admission, sampling, isolation or cleanup failed"
        observer = Registry(config)
        with background_watch(observer):
            # Replace only the disposable main tip created above, never the shared target.
            starts[main, source] = time.time()
            git(repo, "update-ref", main, source, successor)
            checks.wait_admissions(observer, starts)
        rows = measured_batch(broker, starts, checks, markers[:2])
    except KeyboardInterrupt:
        interrupted = True
        errors.append("Qualification interrupted")
    except Exception:
        errors.append(failure)
    if rows is None:
        rows = broker.registry.history()
    intervals = []
    for row in rows:
        with observation(errors, "Attempt unavailable (unexpected admission)"):
            start = starts[row["ref"], row["sha"]]
            sample, issues = interval(cluster, broker, row, target, source, start, checks, markers)
            errors.extend(issues)
            if sample:
                intervals.append(sample)
    with observation(errors, "Incomplete batch, repeated attempt or invalid agent occupancy"):
        checks.assertEqual(len(starts), 3)
        checks.assertCountEqual([(row["ref"], row["sha"]) for row in rows], starts.keys())
        checks.assertEqual(len({row["id"] for row in rows}), 3)
        checks.assertEqual(peak(intervals), 2)
        checks.assertEqual(len(intervals), 3)
    if interrupted:
        raise KeyboardInterrupt("Qualification interrupted")
    if errors:
        raise AssertionError("Qualification rejected: " + ", ".join(dict.fromkeys(errors)))
    print("Jenkins intervals", intervals, "maxPerBranch 1 maxTotal 2",
          "residual resources 0, leaked markers 0", flush=True)
    return next(row for row in rows if row["sha"] == source)
