"""Compare the root build with a pre-extraction snapshot.

In a clean checkout of c944e80, with JDK 25 and Node 22.20, run:
    npm --prefix web ci --no-audit
    ./gradlew quarkusBuild
    python -c "import shutil; shutil.copytree('build/openapi', 'out/reference/openapi'); shutil.copytree('build/quarkus-app/app', 'out/reference/app')"
Keep that snapshot unchanged. From the candidate checkout with JDK 25 and Node 22.20, run:
    ./gradlew quarkusBuild
    python tools/verify_modules.py <path-to-reference> --self-test
"""

import argparse
import json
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
    parser.add_argument("--self-test", action="store_true", help="Also test a copy with a missing web asset.")
    args = parser.parse_args()
    try:
        compare(args.reference, Path("build"))
        if args.self_test:
            test_missing_asset(args.reference)
    except (OSError, ValueError, BadZipFile) as error:
        raise SystemExit(str(error)) from error
