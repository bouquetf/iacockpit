"""Install repository-local Git settings shared by linked worktrees."""
from pathlib import Path
import subprocess


def install():
    if not Path(".githooks/reference-transaction").is_file():
        raise SystemExit("Run from the root of a checkout containing the Git hooks.")
    current = subprocess.run(["git", "config", "--get", "core.hooksPath"],
                             capture_output=True, text=True, check=False)
    if current.returncode not in (0, 1) or current.stdout.strip() not in ("", ".githooks"):
        raise SystemExit("Review the existing hooks path before installing.")
    for key, value in (("merge.ff", "only"), ("pull.ff", "only"), ("core.hooksPath", ".githooks")):
        subprocess.run(["git", "config", "--local", key, value], check=True)


if __name__ == "__main__":
    install()
