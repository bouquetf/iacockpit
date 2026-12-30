"""Plan or explicitly apply a promoted Jenkins package to the local Compose app."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parents[1]
# Direct execution and isolated discovery start with tools/ alone on the search path.
sys.path.insert(0, str(ROOT))
try:
    from ci import observations, review
    from ci.evidence import report_context
    from tools.diagnostics import unique_object
finally:
    sys.path.pop(0)

STATE = Path.home() / ".iacockpit" / "local"
URL = "http://127.0.0.1:8080"
RUNTIME = "eclipse-temurin@sha256:daac5882d913911e9e6a8636545b89fa774963a97a2f18f57825d288246ff15a"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def run(*args, timeout=60):
    return subprocess.check_output(args, cwd=ROOT, timeout=timeout).decode().strip()


def tip():
    return run("git", "ls-remote", "--exit-code", "origin", "refs/heads/master").split()[0]


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def deployment_plan():
    executable = os.getenv("IAFLOW_CLI") or shutil.which("iaflow")
    require(executable and Path(executable).is_absolute(), "Expected an absolute IAFlow CLI path")
    plan = json.loads(run(executable, "plan", "deploy", "--json"))
    expected = dict(project="iacockpit", default_branch="master", capability="deploy",
                    environment="local", skill="project-deploy", approval="required")
    require(all(plan.get(key) == value for key, value in expected.items()), "Unexpected deployment binding")
    require(plan["trigger"] in ("manual", "after-merge"), "Unknown deployment trigger")
    require(set(plan["checks"]) == {"promotion", "database", "image", "readiness", "homepage", "functional"},
            "Deployment checks do not match the local adapter")
    return plan


def verify_observations(folder, draft, proof, manifest):
    try:
        require(len(draft) <= review.REVIEW_LIMIT, "Oversized review")
        document = json.loads(draft.decode("utf-8-sig"), object_pairs_hook=unique_object)
        context = document["context"]
        expected = dict(report_context(manifest), packageSha256=proof["package"], manifestSha256=proof["manifest"],
                        durationMs=proof["durationMs"], timestampMs=proof["timestampMs"], policy=proof["policy"],
                        referenceExemption=proof["exemption"])
        for key in ("build", "phase", "parents", "pipeline", "requestedSha"):
            require(observations.digest(proof[key]) == observations.digest(expected[key]), "Identity mismatch")
        require(all(observations.digest(context[key]) == observations.digest(value)
                    for key, value in expected.items()), "Review mismatch")
        block = document["observations"]
        require(observations.passed(document, context)
                and proof["observationsSha256"] == observations.digest(block)
                and observations.digest(proof["measurements"]) == observations.digest(document["measurements"]),
                "Observation mismatch")
        review.verify_collection(folder, proof["attempt"], block)
    except (OSError, KeyError, TypeError, ValueError, AttributeError, RecursionError):
        raise ValueError("Missing or inconsistent promotion observations") from None


def verify(folder, revision):
    require(re.fullmatch("[0-9a-f]{40}", revision) and tip() == revision, "Stale master")
    def git(*args):
        return run("git", "--no-replace-objects", *args)

    result = json.loads((folder / "result.json").read_bytes(), object_pairs_hook=unique_object)
    lines = (folder / "promotion.txt").read_text(encoding="utf-8").splitlines()
    require(lines and lines[-1] == "Promotion PASS", "Missing promotion")
    proof = json.loads(" ".join(lines[:-1]), object_pairs_hook=unique_object)
    draft = (folder / "draft.json").read_bytes()
    source, base, attempt = result["sha"], result["target"], result["id"]
    require(re.fullmatch("[0-9a-f]{32}", attempt) and re.fullmatch("[0-9a-f]{40}", source),
            "Invalid attempt or source")
    require(result["result"] == "SUCCESS" and result["manifest"] == "PASS"
            and result["status"] == "finished" and result["job"] == proof["job"]
            and proof["attempt"] == attempt and proof["pipeline"] == "027"
            and source == result["testedSha"] == proof["tested"] == proof["requestedSha"]
            and base == proof["reference"] and proof["review"] == sha256(draft),
            "Inconsistent promotion")
    require(git("show", "-s", "--format=%P", revision) == base
            and git("rev-parse", revision + "^{tree}") == git("rev-parse", source + "^{tree}"),
            "Integrated tree or parent differs")
    directory = folder / attempt
    raw = (directory / "manifest.json").read_bytes()
    manifest = json.loads(raw, object_pairs_hook=unique_object)
    require(proof["manifest"] == sha256(raw) and manifest["attempt"] == attempt
            and manifest["job"] == proof["job"] and manifest["build"] == proof["build"]
            and manifest["testedSha"] == source and manifest["targetSha"] == base
            and manifest["targetRef"] == "refs/heads/master", "Manifest mismatch")
    package = directory / "package.tar"
    digest = proof["package"]
    require(sha256(package.read_bytes()) == digest and
            {"name": "quarkus-app", "path": "package.tar", "sha256": digest} in manifest["components"],
            "Package mismatch")
    verify_observations(folder, draft, proof, manifest)
    return digest, package


def prepare(directory, revision, digest, package):
    archive = directory / "package.tar"
    archive.write_bytes(package.read_bytes())
    require(sha256(archive.read_bytes()) == digest, "Changed package")
    with tarfile.open(archive) as tar:
        for member in tar:
            parts = member.name.split("/")
            require(parts[0] == "quarkus-app" and ".." not in parts and "\\" not in member.name
                    and (member.isfile() or member.isdir()), "Unexpected archive member")
        require(tar.getmember("quarkus-app/quarkus-run.jar").isfile(), "Missing application")
    dockerfile = f"""FROM {RUNTIME}
ADD package.tar /opt/
WORKDIR /opt/quarkus-app
LABEL org.opencontainers.image.revision="{revision}" io.iacockpit.package="{digest}"
ENTRYPOINT ["java","-Dquarkus.http.host=0.0.0.0","-Djava.util.logging.manager=org.jboss.logmanager.LogManager","-jar","quarkus-run.jar"]
"""
    (directory / "Dockerfile").write_text(dockerfile, encoding="utf-8")
    tag = f"iacockpit-local:{revision}-{digest}"
    run("docker", "build", "--network=none", "--pull=false", "-t", tag, str(directory), timeout=300)
    image = json.loads(run("docker", "image", "inspect", tag))[0]
    labels = image["Config"]["Labels"]
    require(labels["org.opencontainers.image.revision"] == revision and labels["io.iacockpit.package"] == digest,
            "Image identity mismatch")
    compose = run("git", "--no-replace-objects", "show", revision + ":compose.yaml")
    (directory / "compose.yaml").write_text(compose + "\n", encoding="utf-8")
    probe = "exec 3<>/dev/tcp/127.0.0.1/8080 && printf 'GET /q/health/ready HTTP/1.0\\r\\n\\r\\n' >&3 && read -r line <&3 && [[ $$line == *' 200 '* ]]"
    override = {"image": image["Id"], "healthcheck": {"test": ["CMD", "bash", "-ec", probe]}}
    (directory / "release.json").write_text(json.dumps({"services": {"app": override}}), encoding="utf-8")
    (directory / "empty.env").touch()
    return image["Id"]


def compose(directory, project="iacockpit"):
    return ("docker", "compose", "--env-file", str(directory / "empty.env"),
            "--project-name", project, "-f", str(directory / "compose.yaml"),
            "-f", str(directory / "release.json"))


def inspect(name):
    return json.loads(run("docker", "container", "inspect", name))[0]


def check_app(app, image, url):
    require(app["Image"] == image and app["State"]["Health"]["Status"] == "healthy", "Wrong or unhealthy app")
    client = build_opener(ProxyHandler({}))
    for path in ("/q/health/ready", "/"):
        with client.open(url + path, timeout=8) as response:
            body = response.read()
            require(response.url == url + path and response.status == 200, "Unexpected response")
            require(b"<html" in body if path == "/" else json.loads(body)["status"] == "UP",
                    "Smoke test failed")


def local_state():
    require(not any(os.getenv(key) for key in ("DOCKER_HOST", "DOCKER_CONTEXT", "COMPOSE_REMOVE_ORPHANS"))
            and os.getenv("IACOCKPIT_PORT", "8080") == "8080", "Unexpected environment override")
    endpoint = json.loads(run("docker", "context", "inspect"))[0]["Endpoints"]["docker"]["Host"]
    require(endpoint.startswith(("npipe:////./pipe/", "unix:///")), "Expected local Docker")
    db = inspect("iacockpit-db-1")
    require(db["State"]["Health"]["Status"] == "healthy" and any(
        m.get("Name") == "iacockpit_db-data" and m["Destination"] == "/var/lib/postgresql/data"
        for m in db["Mounts"]), "Existing healthy database required")
    ids = run("docker", "ps", "-aq", "--filter", "name=^/iacockpit-app-1$")
    app = inspect("iacockpit-app-1") if ids else None
    if app:
        labels = app["Config"]["Labels"]
        require(labels.get("com.docker.compose.project") == "iacockpit"
                and labels.get("com.docker.compose.service") == "app", "Unexpected app owner")
    return db["Id"], app


def backup(db, directory):
    path = directory / "postgres.dump"
    with path.open("xb") as output:
        subprocess.run(["docker", "exec", db, "pg_dump", "-Fc", "-U", "iacockpit", "iacockpit"],
                       stdout=output, check=True, timeout=180)
    with path.open("rb") as source:
        subprocess.run(["docker", "exec", "-i", db, "pg_restore", "--list"],
                       stdin=source, stdout=subprocess.DEVNULL, check=True, timeout=90)


def deploy(folder, revision, approval):
    plan = deployment_plan()
    digest, package = verify(folder, revision)
    db, previous = local_state()
    record = dict(revision=revision, package=digest, previous=previous and previous["Image"], url=URL,
                  environment=plan["environment"], trigger=plan["trigger"], functional="pending")
    print(json.dumps(record))
    if approval is None:
        print("Plan only")
        return
    require(approval == digest, "Package not approved")
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = STATE / "deploy.lock"
    lock.mkdir()
    try:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        dest = STATE / stamp
        dest.mkdir(mode=0o700)
        record.update(time=stamp, status="failed")
        try:
            require(deployment_plan() == plan, "Deployment plan changed")
            with tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                image = prepare(directory, revision, digest, package)
                record.update(image=image)
                backup(db, dest)
                current_db, current = local_state()
                require(current_db == db and (current and current["Id"]) == (previous and previous["Id"]),
                        "Deployment target changed")
                require(deployment_plan() == plan and verify(folder, revision)[0] == digest
                        and tip() == revision, "Stale approval")
                run(*compose(directory), *ROLLOUT, timeout=150)
                check_app(inspect("iacockpit-app-1"), image, URL)
                require(local_state()[0] == db and tip() == revision, "Target changed during deployment")
                record.update(status="healthy")
        finally:
            (dest / "receipt.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
            print(dest / "receipt.json", record["status"])
    finally:
        lock.rmdir()


ROLLOUT = ("up", "-d", "--no-deps", "--no-build", "--pull", "never",
           "--wait", "--wait-timeout", "120", "app")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("revision")
    parser.add_argument("--apply-local", metavar="APPROVED_PACKAGE_SHA256")
    args = parser.parse_args()
    deploy(args.folder, args.revision, args.apply_local)
