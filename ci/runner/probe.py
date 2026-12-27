"""Exercise the prepared image on the reviewed fixture without a checkout."""

import argparse
from contextlib import ExitStack, contextmanager
import re
import subprocess
import time
import uuid

from .prepare import DATABASE, IMAGE, source

STAGES = ("quick", "java", "web", "contract", "build", "package")
NETWORK = ("--internal", "-o", "com.docker.network.bridge.gateway_mode_ipv4=isolated")
LIMITS = ("--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
          "--dns=127.0.0.1", "--log-driver=none")
RUNNER = (*LIMITS, "--user=1000:1000", "--cpus=4", "--memory=8g", "--memory-swap=8g",
          "--pids-limit=512", "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=10g,mode=1777")
# Split the runner budget between the fresh application and the browser after the build.
RELEASE = (*LIMITS, "--user=1000:1000", "--cpus=2", "--memory=5g", "--memory-swap=5g",
           "--pids-limit=256", "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=8g,mode=1777")
# The browser joins only the application's network namespace for secure-context localhost.
# Docker disallows a separate DNS override in this mode.
BROWSER = (*[option for option in LIMITS if not option.startswith("--dns=")],
           "--user=1000:1000", "--cpus=2", "--memory=3g", "--memory-swap=3g", "--pids-limit=256",
           "--tmpfs=/tmp:rw,exec,nosuid,nodev,size=2g,mode=1777", "--shm-size=512m",
           "-e", "HOME=/tmp", "-e", "UI_CONTAINER=1", "-e", "CI=1", "-w", "/tmp")
POSTGRES = (*LIMITS, "--user=999:999", "--network-alias=db", "--cpus=1", "--memory=1g",
            "--pids-limit=100", "--tmpfs=/var/lib/postgresql/data:uid=999,gid=999,mode=700,size=512m",
            "--tmpfs=/var/run/postgresql:uid=999,gid=999,size=4m", "--tmpfs=/tmp:size=64m",
            "-e", "POSTGRES_USER=iacockpit", "-e", "POSTGRES_PASSWORD=iacockpit")


def docker(*args, data=None, timeout=60):
    return subprocess.check_output(["docker", *args], input=data, timeout=timeout).decode().strip()


@contextmanager
def sandbox():
    name = "iacockpit026-" + uuid.uuid4().hex
    image = docker("image", "inspect", "--format", "{{.Id}}", IMAGE)
    print("Probe", name, image, flush=True)
    with ExitStack() as stack:
        network = docker("network", "create", *NETWORK, name)
        stack.callback(lambda: docker("network", "rm", network))
        for suffix, options, target in (("-db", POSTGRES, DATABASE), ("-runner", RUNNER, image)):
            container = docker("create", "--pull=never", "--network", network,
                               "--name", name + suffix, *options, target)
            stack.callback(lambda owned=container: docker("rm", "-fv", owned))
            docker("start", container)
        yield container


def probe(witness):
    deadline = time.monotonic() + 1800
    with sandbox() as runner:
        def execute(*args, data=None):
            return docker("exec", "-i", runner, *args, data=data)

        execute("mkdir", "/tmp/src")
        execute("tar", "-xf", "-", "-C", "/tmp/src", data=source())
        execute("sh", "-ec", "test ! -w /opt; test ! -e /var/run/docker.sock; "
                "test ! -e /tmp/src/.git; awk '$2 == \"00000000\" { exit 1 }' /proc/net/route")
        snapshot = execute("node", "/opt/contract.mjs", "snapshot")
        if witness == "consumer":
            execute("sed", "-i", "s/getCurrentActor/currentActor/",
                    "/tmp/src/foundation/src/main/java/org/jaalon/iacockpit/core/identity/ActorProvider.java")
        elif witness == "missing":
            execute("sed", "-i", "s/3.40.2/3.40.999/", "/tmp/src/gradle.properties")
        elif witness == "skipped":
            execute("sh", "-ec", """
                cd /tmp/src
                mkdir -p gateway/src/main/java
                echo 'include("gateway")' >> settings.gradle.kts
                cp foundation/build.gradle.kts gateway/
                echo 'tasks.named("checkstyleMain") { onlyIf { false } }' >> gateway/build.gradle.kts
                echo 'public class Gateway {}' > gateway/src/main/java/Gateway.java
            """)
        elif witness == "web-skipped":
            execute("sh", "-ec", """
                echo 'tasks.named("buildWeb") { onlyIf { false } }' >> /tmp/src/build.gradle.kts
            """)
        elif witness == "drift":
            execute("touch", "/tmp/src/web/src/generated/unexpected.ts")
            snapshot = execute("node", "/opt/contract.mjs", "snapshot")
        for stage in STAGES:
            start = time.monotonic()
            result = subprocess.run(["docker", "exec", runner, *command(stage, snapshot)],
                                    timeout=max(1, deadline - start))
            print(stage, result.returncode, round(time.monotonic() - start, 2), "s", flush=True)
            result.check_returncode()
        print(execute("du", "-sh", "/tmp/home", "/tmp/src", "/tmp/package.tar"))


def command(stage, snapshot):
    if stage not in STAGES or not re.fullmatch("[0-9a-f]{64}", snapshot):
        raise ValueError("Invalid stage or snapshot")
    return ["sh", "/opt/step.sh", stage] + ([snapshot] if stage == "contract" else [])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--witness", choices=["consumer", "missing", "drift", "skipped", "web-skipped"])
    probe(parser.parse_args().witness)
