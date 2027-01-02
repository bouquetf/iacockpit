"""Build a runner from the reviewed fixture or the approved offline cache."""

import argparse
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile

TRUST = "bf0c614a43cf9d8b1c3c0b2c534544659f72f712"
ROOT = Path(__file__).resolve().parent
IMAGE = "iacockpit026-runner:bf0c614"
CURRENT = "4406f0edffcdc851df7b02df3bf63981b093ad1e"
BASE = "iacockpit063-release:206cd972706d47309ebfef99ab455840-base"
BASE_ID = "sha256:1ed85e7e05d45e1c2aac7a83456f61880c76ea4a55dd49f2188e3266de5c2a13"
IMAGES = {"historical": IMAGE, "current": "iacockpit082-runner:4406f0e-git"}
DATABASE = "postgres:17@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a"


def source(profile="historical"):
    revision = {"historical": TRUST, "current": CURRENT}[profile]
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-c", "core.autocrlf=false", "archive", "--format=tar", revision],
        cwd=ROOT.parents[1], timeout=60,
    )


def build_context(profile):
    context = io.BytesIO()
    files = ["Dockerfile"]
    if profile == "historical":
        files.extend(("wrapper.sha256", "step.sh", "contract.mjs", "verify.gradle", "Coverage.java", "source.tar"))
    with tarfile.open(fileobj=context, mode="w") as archive:
        for name in files:
            content = source() if name == "source.tar" else (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
            info = tarfile.TarInfo(name)
            info.size = len(content)
            archive.addfile(info, io.BytesIO(content))
    return context.getvalue()


def inspect_image(image):
    return json.loads(subprocess.check_output(["docker", "image", "inspect", image], timeout=30))[0]


def require_free_tag(image):
    if subprocess.check_output(["docker", "image", "ls", "--quiet", image], timeout=30).strip():
        raise ValueError(f"Runner tag already exists: {image}")


def prepare(profile="historical"):
    image = IMAGES[profile]
    if profile == "current":
        base = inspect_image(BASE)
        if base["Id"] != BASE_ID:
            raise ValueError("Unexpected offline runner base image")
        layers = base["RootFS"]["Layers"]
        require_free_tag(image)
    else:
        subprocess.run(["docker", "pull", DATABASE], check=True, timeout=300)
    with tempfile.TemporaryDirectory() as directory:
        iid = Path(directory) / "image.id"
        subprocess.run(["docker", "build", "--progress=plain", "--target", profile, "--iidfile", str(iid), "-"],
                       input=build_context(profile), check=True, timeout=1500)
        result = inspect_image(iid.read_text(encoding="ascii").strip())
    if profile == "current" and result["RootFS"]["Layers"][:len(layers)] != layers:
        raise ValueError("Unexpected offline runner layers")
    require_free_tag(image)
    subprocess.run(["docker", "tag", result["Id"], image], check=True, timeout=30)
    print(image, result["Id"], result["Size"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=IMAGES, default="historical")
    prepare(parser.parse_args().profile)
