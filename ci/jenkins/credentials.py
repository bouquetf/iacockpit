"""Export local Jenkins credentials once, through the trusted Docker daemon."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import time

COMPOSE = Path(__file__).resolve().parents[1] / "compose.yaml"


def export_credentials(home: Path, compose: list[str], env=None):
    """Create a fresh private directory without overwriting existing credentials."""
    home = home.resolve()
    if home.is_relative_to(COMPOSE.parents[1]):
        raise ValueError("Choose a private location outside the source tree")
    home.mkdir(mode=0o700)
    if os.name == "nt":
        sid = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"]).decode(
            "ascii", errors="ignore"
        )
        match = re.search(r"S-1-[0-9-]+", sid)
        if match is None:
            raise ValueError("Cannot determine the Windows account SID")
        owner = match.group()
        subprocess.run(
            ["icacls", home, "/inheritance:r", "/grant:r", f"*{owner}:(OI)(CI)F"],
            check=True, stdout=subprocess.DEVNULL,
        )

    for name in ("adapter.token", "admin.password"):
        deadline = time.monotonic() + 90
        while True:
            result = subprocess.run(
                [*compose, "exec", "-T", "controller", "cat", "/var/jenkins_home/secrets/" + name],
                capture_output=True, env=env, timeout=15,
            )
            if result.returncode == 0 and result.stdout:
                break
            if time.monotonic() >= deadline:
                raise TimeoutError("Check controller initialization")
            time.sleep(1)
        with (home / name).open("xb") as target:
            target.write(result.stdout)
        if os.name != "nt":
            (home / name).chmod(0o600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    export_credentials(args.directory, ["docker", "compose", "-f", str(COMPOSE)])
