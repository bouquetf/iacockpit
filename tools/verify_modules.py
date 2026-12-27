"""Compare the root build with a pre-extraction snapshot.

In a clean checkout of 7fba426, with JDK 25 and Node 22.20, run:
    npm --prefix web ci --no-audit
    ./gradlew quarkusBuild
    python -c "import shutil; shutil.copytree('build/openapi', 'out/reference/openapi'); shutil.copytree('build/quarkus-app/app', 'out/reference/app')"
Keep that snapshot unchanged. From the candidate checkout with JDK 25 and Node 22.20, run:
    ./gradlew quarkusBuild
    python tools/verify_modules.py <path-to-reference> --self-test
"""

import argparse
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile


MIGRATIONS = "db/migration/"
WEB = "META-INF/resources/"


def resources(directory: Path) -> dict[str, bytes]:
    files = {}
    for jar in directory.glob("*.jar"):
        with ZipFile(jar) as archive:
            for entry in archive.infolist():
                name = entry.filename
                if entry.is_dir() or not name.startswith((MIGRATIONS, WEB)):
                    continue
                if name in files:
                    raise ValueError(f"Duplicate packaged file: {name}")
                files[name] = archive.read(entry)
    if not any(name.startswith(MIGRATIONS) for name in files) or WEB + "index.html" not in files:
        raise ValueError(f"Incomplete migrations or web bundle in {directory}")
    return files


def check_packaging(package: Path) -> None:
    for module, entry in (
        ("workspace", "project/ProjectResource.class"),
        ("infrastructure", "gateway/SecurityGateway.class"),
    ):
        jars = list((package / "lib/main").glob(f"org.jaalon.{module}-*.jar"))
        if len(jars) != 1:
            raise ValueError(f"Expected one packaged {module} jar, found {len(jars)}")
        with ZipFile(jars[0]) as archive:
            archive.getinfo("META-INF/beans.xml")
            archive.getinfo("org/jaalon/iacockpit/" + entry)
            if any(name.startswith("org/jaalon/iacockpit/action/") for name in archive.namelist()):
                raise ValueError(f"Action class packaged in {module}")


def test_forbidden_dependencies() -> None:
    wrapper = [str(Path("gradlew.bat").resolve())] if os.name == "nt" else ["sh", "./gradlew"]
    with TemporaryDirectory() as directory:
        fixture = Path(directory) / "forbidden.gradle"
        for target, reason in (
            (":gateway", "Workspace must depend only on foundation and infrastructure"),
            (":", "Project dependency cycle"),
        ):
            fixture.write_text(
                "gradle.projectsEvaluated {\n"
                "    def workspace = gradle.rootProject.project(':workspace')\n"
                f"    workspace.dependencies.add('implementation', gradle.rootProject.project('{target}'))\n"
                "}\n", encoding="utf-8")
            result = subprocess.run([*wrapper, "--offline", "--init-script", fixture, "verifyModules"],
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            if not result.returncode or reason not in result.stdout:
                raise ValueError(f"Unexpected result for workspace -> {target}: {result.stdout}")
            print(f"Rejected workspace -> {target}: {reason}")


def compare(reference: Path, build: Path) -> None:
    contract = Path("openapi/openapi.json")
    expected = json.loads((reference / contract).read_bytes())
    actual = json.loads((build / contract).read_bytes())
    if not expected or expected != actual:
        raise ValueError("OpenAPI JSON mismatch")
    before = resources(reference / "app")
    after = resources(build / "quarkus-app/app")
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            raise ValueError(f"Packaged file mismatch: {name}")
    print(f"OpenAPI matches, {len(before)} packaged files identical.")


def test_missing_asset(reference: Path) -> None:
    files = resources(reference / "app")
    missing = next(name for name in files if name.startswith(WEB + "assets/"))
    with TemporaryDirectory() as directory:
        build = Path(directory)
        contract = Path("openapi/openapi.json")
        (build / contract).parent.mkdir()
        (build / contract).write_bytes((reference / contract).read_bytes())
        app = build / "quarkus-app/app"
        app.mkdir(parents=True)
        with ZipFile(app / "copy.jar", "w") as archive:
            for name, data in files.items():
                if name != missing:
                    archive.writestr(name, data)
        try:
            compare(reference, build)
        except ValueError as mismatch:
            if str(mismatch) != f"Packaged file mismatch: {missing}":
                raise
            print(f"Detected missing asset: {missing}")
        else:
            raise AssertionError("Missing web asset was accepted")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--self-test", action="store_true", help="Test missing assets and forbidden workspace dependencies.")
    args = parser.parse_args()
    try:
        compare(args.reference, Path("build"))
        check_packaging(Path("build/quarkus-app"))
        if args.self_test:
            test_missing_asset(args.reference)
            test_forbidden_dependencies()
    except (OSError, ValueError, KeyError, BadZipFile) as error:
        raise SystemExit(str(error)) from error
