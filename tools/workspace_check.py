"""Check a trusted worktree without copying IDE state or installing dependencies."""
import argparse
from functools import cache
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
from xml.etree import ElementTree

PLUGINS = ("Java", "Quarkus", "Database Tools", "JavaScript", "Python")
PROFILE = ".idea/inspectionProfiles/Project_Default.xml"
SDK = ".idea/misc.xml"
GRADLE = ".idea/gradle.xml"


def capture(*args, cwd=None):
    return subprocess.check_output(
        args, cwd=cwd, stderr=subprocess.DEVNULL, timeout=60, text=True, encoding="utf-8"
    )


def checked_setting(name):
    """Checkout applies the settings. Flag staged and unstaged drift, including deletions."""
    path = Path(name)
    # Python 3.11 exposes Windows junctions through lstat, before Path.is_junction.
    for part in reversed((path, *path.parents)):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or (
            os.name == "nt" and info.st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
        ):
            raise ValueError("Linked project settings")
    git = ("git", "--no-optional-locks", "--no-lazy-fetch")
    capture(*git, "diff", "--cached", "--quiet", "HEAD", "--", name)
    expected = capture(*git, "cat-file", "blob", "HEAD:" + name)
    if path.read_text(encoding="utf-8") != expected:
        raise ValueError("Local settings changed")
    return ElementTree.fromstring(expected)


def project_sdk():
    component, = checked_setting(SDK).findall("./component[@name='ProjectRootManager']")
    return (component.get("languageLevel") == "JDK_25"
            and component.get("project-jdk-type") == "JavaSDK"
            and component.get("project-jdk-name") == "temurin-25")


def gradle_selection():
    settings, = checked_setting(GRADLE).findall(".//GradleProjectSettings")
    root, = settings.findall("./option[@name='externalProjectPath']")
    if root.get("value") != "$PROJECT_DIR$":
        raise ValueError("Unexpected Gradle project")
    options = settings.findall("./option[@name='gradleJvm']")
    if not options:
        return None
    jvm, = options
    return jvm.attrib["value"]


def table_sdk25(table):
    """Read only the named Java SDK. Never launch programs selected by IDE XML."""
    component, = ElementTree.fromstring(table.read_text(encoding="utf-8-sig")).findall(
        "./component[@name='ProjectJdkTable']")
    entry, = [jdk for jdk in component.findall("jdk")
              if jdk.find("./name[@value='temurin-25']") is not None]
    name, = entry.findall("name")
    kind, = entry.findall("type")
    location, = entry.findall("homePath")
    if name.get("value") != "temurin-25" or kind.get("value") != "JavaSDK":
        return False
    user = Path.home()
    home = Path(location.attrib["value"].replace("$USER_HOME$", str(user)))
    scoop = Path(os.getenv("SCOOP") or user / "scoop") / "apps/temurin25-jdk/current"
    if not home.is_absolute() or (home.parent != user / ".jdks" and home != scoop):
        return False
    if home.name == "..":
        return False
    try:
        # Scoop may retarget current during an update. Inspect one installation only.
        target = home.resolve(strict=True)
        if target.parent != home.parent.resolve(strict=True):
            return False
        return installed_jdk25(target) and home.resolve(strict=True) == target
    except RuntimeError:  # Path.resolve reports symlink loops this way before Python 3.13.
        return False


def installed_jdk25(home):
    release = (home / "release").read_text(encoding="utf-8")
    version, = re.findall(r'^JAVA_VERSION="([^"]*)"$', release, re.MULTILINE)
    suffix = ".exe" if os.name == "nt" else ""
    return (re.fullmatch(r"25(?:\.\d+)*(?:[-+][\w.+-]+)?", version) is not None
            and all((home / "bin" / (tool + suffix)).is_file() for tool in ("java", "javac")))


def jdk25(home):
    if not home or not Path(home).is_absolute():
        return False
    folder = Path(home) / "bin"
    suffix = ".exe" if os.name == "nt" else ""
    java = capture(folder / ("java" + suffix), "--version")
    javac = capture(folder / ("javac" + suffix), "--version")
    return (re.match(r"(?:openjdk|java) 25\b", java) is not None
            and re.match(r"javac 25\b", javac) is not None)


def gradle25():
    command = (Path.cwd() / "gradlew.bat",) if os.name == "nt" else ("sh", Path.cwd() / "gradlew")
    report = capture(*command, "--offline", "--version")
    launcher = re.search(r"^Launcher JVM:[ \t]+25\b", report, re.MULTILINE)
    daemon = re.search(r"^Daemon JVM:[ \t]+(.+)$", report, re.MULTILINE)
    if not launcher or not daemon:
        return False
    # The wrapper reports the daemon home, not necessarily its Java version.
    # Inspect the installation without executing a path supplied by wrapper output.
    home = Path(daemon[1].rsplit(" (", 1)[0].strip())
    return home.is_absolute() and installed_jdk25(home)


def web_dependencies():
    web = Path("web")
    manifest = json.loads((web / "package.json").read_text(encoding="utf-8"))
    packages = json.loads((web / "package-lock.json").read_text(encoding="utf-8"))["packages"]
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm or not (web / "node_modules").is_dir():
        return False
    installed = json.loads(capture(npm, "ls", "--offline", "--ignore-scripts", "--include=dev",
                                   "--depth=0", "--json", cwd=web))["dependencies"]
    for group in ("dependencies", "devDependencies"):
        if not manifest[group] or packages[""][group] != manifest[group]:
            return False
        for name in manifest[group]:
            if installed[name]["version"] != packages["node_modules/" + name]["version"]:
                return False
    return True


def check(label, probe, remedy):
    try:
        ready = probe()
    except (OSError, ValueError, KeyError, TypeError, ElementTree.ParseError, subprocess.SubprocessError):
        ready = False
    print(f"OK {label}" if ready else f"BLOCKED {label} - {remedy}")
    return ready


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sdk = parser.add_mutually_exclusive_group()
    sdk.add_argument("--ide-sdk", help="Verified project SDK home from IntelliJ")
    sdk.add_argument("--ide-jdk-table", type=Path, help="Local IntelliJ jdk.table.xml for temurin-25")
    parser.add_argument("--ide-gradle", help="Verified Gradle JVM home from IntelliJ")
    parser.add_argument("--active-plugin", action="append", default=[], choices=PLUGINS,
                        help="Confirm an enabled plugin in the current IDE")
    parser.add_argument("--probe-gradle", action="store_true",
                        help="Run the trusted wrapper (requires a cached distribution for offline use)")
    args = parser.parse_args(argv)
    review = "Review the local diff against HEAD without overwriting local edits."
    project = check("Project Default (checkout)", lambda: checked_setting(PROFILE).find(
        "./profile/option[@name='myName'][@value='Project Default']") is not None, review)
    sdk_setting = check("temurin-25 / JDK_25 (checkout)", project_sdk, review)
    selection = cache(gradle_selection)
    gradle = check("Gradle project (checkout)", lambda: selection() in (
        None, "#USE_PROJECT_JDK", "#JAVA_HOME", "temurin-25"), review)
    java = check("JAVA_HOME JDK 25", lambda: jdk25(os.getenv("JAVA_HOME")), "Set JAVA_HOME to JDK 25.")
    ide = check("IDE SDK 25", lambda: sdk_setting and (
        table_sdk25(args.ide_jdk_table) if args.ide_jdk_table else jdk25(args.ide_sdk)),
        "Verify Project SDK and supply --ide-sdk or --ide-jdk-table.")

    def ide_gradle():
        if args.ide_gradle is not None:
            return jdk25(args.ide_gradle)
        if not args.ide_jdk_table or not gradle:
            return False
        if selection() == "#JAVA_HOME":
            return java
        return selection() in ("#USE_PROJECT_JDK", "temurin-25") and ide

    results = [
        project, sdk_setting, gradle, java, ide,
        check("IDE Gradle JVM 25", ide_gradle,
              "Verify Gradle JVM and supply --ide-gradle."),
        check("Gradle launcher and daemon 25", lambda: args.probe_gradle and gradle25(),
              "Verify the wrapper, cached distribution and daemon JDK 25, then use --probe-gradle."),
        check("Web dependencies", web_dependencies, "Review the lockfile and run npm ci in web."),
    ]
    for plugin in PLUGINS:
        results.append(check(f"IDE plugin (confirmation): {plugin}", lambda name=plugin: name in args.active_plugin,
                             f'Check Settings > Plugins and supply --active-plugin "{plugin}" if enabled.'))
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
