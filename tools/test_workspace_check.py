"""Verify isolated checkout and recovery without executing any build or installer."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch

import workspace_check as workspace


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
        stderr=subprocess.PIPE, text=True
    ).strip()


def fingerprints(root):
    return {path.relative_to(root): hashlib.sha256(path.read_bytes()).digest()
            for path in root.rglob("*") if path.is_file()}


class PortabilityTest(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(contextlib.chdir(folder))

    def test_settings_without_path_is_junction(self):
        Path("settings.xml").write_text("<project/>")
        with patch.object(Path, "is_junction", create=True, side_effect=AttributeError), \
                patch.object(workspace, "capture", side_effect=["", "<project/>"]):
            self.assertEqual(workspace.checked_setting("settings.xml").tag, "project")

    def test_linked_parent_blocks_settings_before_git(self):
        Path("private").mkdir()
        Path("private/settings.xml").write_text("<project/>")
        if os.name == "nt":
            subprocess.check_output(["cmd.exe", "/d", "/c", "mklink", "/J", "linked", "private"])
        else:
            Path("linked").symlink_to("private", target_is_directory=True)
        with patch.object(workspace, "capture") as capture:
            with self.assertRaisesRegex(ValueError, "Linked project settings"):
                workspace.checked_setting("linked/settings.xml")
            capture.assert_not_called()

    def test_non_executable_wrapper(self):
        wrapper = Path("gradlew")
        wrapper.write_text(
            'test "$*" = "--offline --version" || exit 1\n'
            'echo "Launcher JVM: 25.0.1"\n'
            'echo "Daemon JVM: $PWD"\n'
        )
        if os.name == "nt":
            # Model the POSIX command without changing pathlib's native platform.
            self.enterContext(patch.object(workspace, "os", SimpleNamespace(name="posix")))
            report = f"Launcher JVM: 25.0.1\nDaemon JVM: {Path.cwd()}\n"
            capture = self.enterContext(patch.object(workspace, "capture", return_value=report))
            chmod = self.enterContext(patch.object(Path, "chmod"))
        else:
            wrapper.chmod(0o644)
        Path("release").write_text('JAVA_VERSION="25.0.1"')
        Path("bin").mkdir()
        for tool in ("java", "javac"):
            (Path("bin") / tool).touch()
        self.assertTrue(workspace.gradle25())
        Path("release").write_text('JAVA_VERSION="21.0.1"')
        self.assertFalse(workspace.gradle25())
        if os.name == "nt":
            expected = call("sh", wrapper.absolute(), "--offline", "--version")
            self.assertEqual(capture.call_args_list, [expected, expected])
            chmod.assert_not_called()
        else:
            self.assertEqual(wrapper.stat().st_mode & 0o777, 0o644)


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        folder = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        source = folder / "source"
        source.mkdir()
        self.enterContext(contextlib.chdir(source))
        self.enterContext(patch.dict(os.environ))
        for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            os.environ.pop(name, None)
        git("init", "-q")
        (source / ".idea/inspectionProfiles").mkdir(parents=True)
        Path(workspace.PROFILE).write_text(
            '<component><profile><option name="myName" value="Project Default"/></profile></component>')
        Path(workspace.SDK).write_text(
            '<project><component name="ProjectRootManager" languageLevel="JDK_25" '
            'project-jdk-name="temurin-25" project-jdk-type="JavaSDK"/></project>')
        Path(workspace.GRADLE).write_text(
            '<project><GradleProjectSettings><option name="externalProjectPath" value="$PROJECT_DIR$"/>'
            '</GradleProjectSettings></project>')
        Path("web").mkdir()
        manifest = {"dependencies": {"react": "^1"}, "devDependencies": {"vite": "^1"}}
        packages = {"": manifest, "node_modules/react": {"version": "1.0.0"},
                    "node_modules/vite": {"version": "1.0.0"}}
        Path("web/package.json").write_text(json.dumps(manifest))
        Path("web/package-lock.json").write_text(json.dumps({"packages": packages}))
        git("add", "-f", ".idea", "web")
        revision = git("commit-tree", git("write-tree"), "-m", "Fixture")
        self.first, self.second = folder / "first", folder / "second"
        for root in (self.first, self.second):
            git("worktree", "add", "--detach", str(root), revision)
            (root / "web/node_modules").mkdir()
            (root / ".idea/workspace.xml").write_text("private " + root.name)
            (root / "untracked.txt").write_text("local " + root.name)

        self.sdk = folder / "jdk"
        self.sdk.mkdir()
        os.environ["JAVA_HOME"] = str(self.sdk)
        self.args = ["--ide-sdk", str(self.sdk), "--ide-gradle", str(self.sdk), "--probe-gradle"]
        for plugin in workspace.PLUGINS:
            self.args.extend(["--active-plugin", plugin])
        self.launcher = "25"
        self.daemon = folder / "daemon"
        (self.daemon / "bin").mkdir(parents=True)
        (self.daemon / "release").write_text('JAVA_VERSION="25.0.1"')
        for tool in ("java", "javac"):
            (self.daemon / "bin" / (tool + (".exe" if os.name == "nt" else ""))).touch()
        self.vite = "1.0.0"
        self.capture = workspace.capture
        self.enterContext(patch.object(workspace, "capture", self.probe))
        self.enterContext(patch.object(workspace.shutil, "which", return_value="npm"))

    def probe(self, executable, *args, cwd=None):
        if executable == "git":
            return self.capture(executable, *args, cwd=cwd)
        if executable == "npm":
            self.assertEqual(cwd, Path("web"))
            self.assertEqual(args, ("ls", "--offline", "--ignore-scripts", "--include=dev", "--depth=0", "--json"))
            return json.dumps({"dependencies": {"react": {"version": "1.0.0"}, "vite": {"version": self.vite}}})
        if executable == "sh":
            executable, *args = args
        if executable.stem == "gradlew":
            self.assertEqual(tuple(args), ("--offline", "--version"))
            return f"Launcher JVM: {self.launcher}.0.1\nDaemon JVM: {self.daemon} (using current Java home)\n"
        if not executable.parent.parent.is_dir():
            raise FileNotFoundError
        self.assertEqual(executable.parent.parent, self.sdk, "Unexpected JDK execution")
        return {"java": "openjdk 25.0.1", "javac": "javac 25.0.1"}[executable.stem]

    def diagnose(self, root, code, args=None):
        output = io.StringIO()
        with contextlib.chdir(root), contextlib.redirect_stdout(output):
            self.assertEqual(workspace.main(self.args if args is None else args), code, output.getvalue())
        self.assertNotIn(str(root.parent), output.getvalue())
        return output.getvalue()

    def configure_table(self, location):
        user = self.first.parent
        self.enterContext(patch.object(Path, "home", return_value=user))
        target = Path(location.replace("$USER_HOME$", str(user)))
        target.parent.mkdir(parents=True)
        self.daemon.rename(target)
        self.daemon = target
        table = user / "jdk.table.xml"
        table.write_text('<application><component name="ProjectJdkTable"><jdk>'
                         '<name value="temurin-25"/><type value="JavaSDK"/>'
                         f'<homePath value="{location}"/>'
                         '</jdk></component></application>', encoding="utf-8")
        return table

    def test_table_sdk_does_not_confirm_implicit_gradle_or_plugins(self):
        table = self.configure_table("$USER_HOME$/.jdks/temurin-25")
        args = ["--ide-jdk-table", str(table)]
        report = self.diagnose(self.first, 1, args)
        self.assertIn("OK IDE SDK 25", report)
        self.assertIn("BLOCKED IDE Gradle JVM", report)
        self.assertIn("BLOCKED IDE plugin", report)
        self.diagnose(self.first, 0, args + self.args[2:])

    def test_scoop_table_and_explicit_gradle_selection(self):
        scoop = self.first.parent / "custom-scoop"
        os.environ["SCOOP"] = str(scoop)
        table = self.configure_table((scoop / "apps/temurin25-jdk/current").as_posix())
        args = ["--ide-jdk-table", str(table)] + self.args[4:]
        original = workspace.checked_setting
        for value in ("#USE_PROJECT_JDK", "temurin-25", "#JAVA_HOME", "unknown"):
            def setting(name):
                xml = original(name)
                if name == workspace.GRADLE:
                    workspace.ElementTree.SubElement(xml.find(".//GradleProjectSettings"), "option",
                                                     name="gradleJvm", value=value)
                return xml

            with self.subTest(value=value), patch.object(workspace, "checked_setting", setting):
                if value == "unknown":
                    self.assertIn("BLOCKED IDE Gradle JVM", self.diagnose(self.first, 1, args))
                else:
                    self.diagnose(self.first, 0, args)

    def test_scoop_target_change_and_link_loop_are_blocked(self):
        scoop = self.first.parent / "scoop"
        os.environ["SCOOP"] = str(scoop)
        current = scoop / "apps/temurin25-jdk/current"
        table = self.configure_table(current.as_posix())
        first = current.with_name("25.0.1")
        second = current.with_name("25.0.2")
        with patch.object(Path, "resolve", side_effect=[first, current.parent, second]), \
                patch.object(workspace, "installed_jdk25", return_value=True) as inspect:
            self.assertFalse(workspace.table_sdk25(table))
            inspect.assert_called_once_with(first)
        with patch.object(Path, "resolve", side_effect=RuntimeError("Symlink loop")):
            self.assertFalse(workspace.table_sdk25(table))

    def test_untrusted_or_incomplete_table_sdk_is_blocked(self):
        table = self.configure_table("$USER_HOME$/.jdks/temurin-25")
        args = ["--ide-jdk-table", str(table)] + self.args[2:]
        xml = table.read_text(encoding="utf-8")
        for invalid in ("<bad", xml.replace("JavaSDK", "Python SDK"), xml.replace("temurin-25", "jdk", 1),
                        xml.replace("</jdk>", '</jdk><jdk><name value="temurin-25"/></jdk>'),
                        xml.replace("$USER_HOME$/.jdks/temurin-25", self.sdk.as_posix())):
            table.write_text(invalid, encoding="utf-8")
            self.assertIn("BLOCKED IDE SDK", self.diagnose(self.first, 1, args))
        table.write_text(xml, encoding="utf-8")
        (self.daemon / "release").write_text('JAVA_VERSION="21"')
        self.assertIn("BLOCKED IDE SDK", self.diagnose(self.first, 1, args))
        (self.daemon / "release").write_text('JAVA_VERSION="25"')
        (self.daemon / "bin" / ("javac.exe" if os.name == "nt" else "javac")).unlink()
        self.assertIn("BLOCKED IDE SDK", self.diagnose(self.first, 1, args))

    def test_isolated_repeated_preparation_and_sdk_recovery(self):
        self.diagnose(self.first, 0)
        self.diagnose(self.second, 0)
        (self.first / workspace.PROFILE).write_text("<local/>")
        before = fingerprints(self.first), fingerprints(self.second)
        self.sdk.rmdir()
        for root in (self.first, self.second):
            self.assertIn("BLOCKED IDE SDK", self.diagnose(root, 1))
        self.sdk.mkdir()
        for _ in range(2):
            self.assertIn("BLOCKED Project Default", self.diagnose(self.first, 1))
            self.diagnose(self.second, 0)
            self.assertEqual(before, (fingerprints(self.first), fingerprints(self.second)))

    def test_staged_only_change_is_preserved(self):
        with contextlib.chdir(self.first):
            profile = Path(workspace.PROFILE)
            saved = profile.read_bytes()
            profile.write_text("<local/>")
            git("add", workspace.PROFILE)
            profile.write_bytes(saved)
            self.assertIn("BLOCKED Project Default", self.diagnose(self.first, 1))
            self.assertEqual(git("show", ":" + workspace.PROFILE), "<local/>")
            self.assertEqual(profile.read_bytes(), saved)

    def test_missing_probes_and_wrong_versions_block(self):
        report = self.diagnose(self.first, 1, [])
        self.assertIn("BLOCKED IDE plugin", report)
        self.assertIn("BLOCKED Gradle launcher", report)
        self.launcher = "21"
        self.assertIn("BLOCKED Gradle launcher", self.diagnose(self.first, 1))
        self.launcher = "25"
        (self.daemon / "release").write_text('JAVA_VERSION="21.0.1"')
        self.assertIn("BLOCKED Gradle launcher", self.diagnose(self.first, 1))
        (self.daemon / "release").write_text('JAVA_VERSION="25.0.1"')
        self.vite = "1.0.1"
        self.assertIn("BLOCKED Web dependencies", self.diagnose(self.first, 1))
        self.vite = "1.0.0"
        (self.first / "web/package-lock.json").write_text("{}")
        self.assertIn("BLOCKED Web dependencies", self.diagnose(self.first, 1))
