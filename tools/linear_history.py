"""Install repository-local Git settings shared by linked worktrees."""
from pathlib import Path
import subprocess


def install():
    source = Path(".githooks/reference-transaction")
    if not source.is_file():
        raise SystemExit("Run from the root of a checkout containing the Git hooks.")
    current = subprocess.run(["git", "config", "--get", "core.hooksPath"],
                             capture_output=True, text=True, check=False)
    if current.returncode not in (0, 1) or current.stdout.strip() not in ("", ".githooks"):
        raise SystemExit("Review the existing hooks path before installing.")
    if current.stdout.strip() == ".githooks":
        local = subprocess.run(["git", "config", "--local", "--get", "core.hooksPath"],
                               capture_output=True, text=True, check=False)
        if local.stdout.strip() != ".githooks":
            raise SystemExit("Cannot migrate a non-local hooks path.")
    common = subprocess.check_output(["git", "rev-parse", "--git-common-dir"], text=True).strip()
    hook = Path(common) / "hooks" / source.name
    content = source.read_bytes()
    if hook.is_symlink() or (hook.exists() and hook.read_bytes() != content):
        raise SystemExit("Review the existing reference-transaction hook before installing.")
    hook.parent.mkdir(exist_ok=True)
    if not hook.exists():
        with hook.open("xb") as stream:
            stream.write(content)
    hook.chmod(0o755)
    if current.stdout.strip() == ".githooks":
        subprocess.run(["git", "config", "--local", "--unset", "core.hooksPath",
                        r"^\.githooks$"], check=True)
    for key, value in (("merge.ff", "only"), ("pull.ff", "only")):
        subprocess.run(["git", "config", "--local", key, value], check=True)


if __name__ == "__main__":
    install()
