"""Check the local release against the remote master after a Jenkins build."""
import json
import re
import subprocess
import sys

import deploy_local as deploy


def running_app():
    db, app = deploy.local_state()
    deploy.require(app and app["State"]["Running"], "Application absent or stopped")
    bindings = app["NetworkSettings"]["Ports"].get("8080/tcp")
    deploy.require(bindings == [{"HostIp": "127.0.0.1", "HostPort": "8080"}],
                   "Unexpected local port binding")
    return (db, app["Id"], app["State"]["StartedAt"], app["Image"]), app


def check():
    deploy.deployment_plan()
    identity, app = running_app()
    deploy.check_app(app, app["Image"], deploy.URL)
    deploy.require(running_app()[0] == identity, "Local instance changed during checks")
    print("Local database, readiness and homepage checks passed")
    labels = app["Config"]["Labels"]
    revision = labels.get("org.opencontainers.image.revision", "")
    package = labels.get("io.iacockpit.package", "")
    deploy.require(re.fullmatch("[0-9a-f]{40}", revision)
                   and re.fullmatch("[0-9a-f]{64}", package), "Missing release identity")
    print("Running revision:", revision)
    target = deploy.tip()
    deploy.require(re.fullmatch("[0-9a-f]{40}", target), "Invalid remote master")
    print("Remote master:", target)
    receipts = sorted(deploy.STATE.glob("*/receipt.json"))
    deploy.require(receipts, "Missing deployment receipt")
    receipt = json.loads(receipts[-1].read_bytes())
    deploy.require(receipt["status"] == "healthy" and receipt["environment"] == "local"
                   and receipt["revision"] == revision and receipt["package"] == package,
                   "Deployment receipt mismatch")
    deploy.require(app["Image"] == receipt["image"], "Deployment image mismatch")
    print("Deployment receipt and image checks passed")
    deploy.require(deploy.tip() == target, "Remote master changed during checks")
    deploy.require(running_app()[0] == identity, "Local instance changed during checks")
    deploy.require(revision == target, "Revision differs from master, review deployment")


if __name__ == "__main__":
    try:
        check()
    except (ValueError, IndexError, AttributeError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
        print("Local release unverified:", error, file=sys.stderr)
        sys.exit(1)
