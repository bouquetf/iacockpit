"""Acquire dependencies only from the reviewed bootstrap commit."""

import io
from pathlib import Path
import subprocess
import tarfile

TRUST = "bf0c614a43cf9d8b1c3c0b2c534544659f72f712"
ROOT = Path(__file__).resolve().parent
IMAGE = "iacockpit026-runner:bf0c614"
DATABASE = "postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a"


def source():
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-c", "core.autocrlf=false", "archive", "--format=tar", TRUST],
        cwd=ROOT.parents[1], timeout=60,
    )


def prepare():
    context = io.BytesIO()
    with tarfile.open(fileobj=context, mode="w") as archive:
        for name in ("Dockerfile", "wrapper.sha256", "step.sh", "contract.mjs", "verify.gradle",
                     "Coverage.java", "source.tar"):
            content = source() if name == "source.tar" else (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            info = tarfile.TarInfo(name)
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    subprocess.run(["docker", "pull", DATABASE], check=True, timeout=300)
    subprocess.run(["docker", "build", "--progress=plain", "-t", IMAGE, "-"],
                   input=context.getvalue(), check=True, timeout=1500)
    subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}} {{.Size}}", IMAGE], check=True)


if __name__ == "__main__":
    prepare()
