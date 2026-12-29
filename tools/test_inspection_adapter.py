"""Exercise the standalone adapter with synthetic reviewed evidence and a real Git index."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

# Isolated discovery adds only tools/ to the import path.
with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1]), *sys.path]):
    from tools import diagnostics, inspection_adapter, test_inspect_index as fixture
    from tools.inspection_inputs import SIDES, digest


class InspectionAdapter(unittest.TestCase):
    def setUp(self):
        self.case = fixture.InspectIndex()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.home = self.case.home
        self.approval = self.home / "approval.json"
        self.jdk = self.home / "jdk"
        self.case.env["JAVA_HOME"] = str(self.jdk)
        (self.jdk / "bin").mkdir(parents=True)
        self.markers = {"jdk": {}, "ide": {}, "qodana": {}}
        self.pin("jdk", self.jdk / "release", b'JAVA_VERSION="25.0.1"\n')
        pe = b"MZ" + bytes(58) + (64).to_bytes(4, "little") + b"PE\0\0"
        self.java = self.jdk / "bin" / ("java.exe" if os.name == "nt" else "java")
        self.javac = self.java.with_name("javac" + self.java.suffix)
        for path in (self.java, self.javac):
            self.pin("jdk", path, pe if os.name == "nt" else b"\x7fELF")
        self.ide = self.home / "idea64.exe"
        self.qodana = self.home / "qodana.sh"
        self.pin("ide", self.ide, pe)
        self.pin("qodana", self.qodana, b"#!/bin/sh\nexit 1\n")

    def pin(self, kind, path, raw):
        path.write_bytes(raw)
        self.markers[kind][str(path)] = digest(raw)

    def prepare(self, staged=b"good\n"):
        case = self.case
        case.stage(staged)
        case.source.write_bytes(b"good\n")
        profile = (case.repo / fixture.PROFILE).read_bytes().replace(b"\r\n", b"\n")
        request = dict(profile=digest(profile), policy="errors-v1")
        for side in SIDES:
            tree = self.home / side
            tree.mkdir()
            (tree / "binary.dat").write_bytes(b"\0\xff\r\n")
            (tree / fixture.SOURCE).parent.mkdir()
            (tree / fixture.SOURCE).write_bytes(staged if side == "candidate" else b"good\n")
            revision = "HEAD" if side == "reference" else ""
            files = {path: case.git("rev-parse", revision + ":" + path)
                     for path in (fixture.PROFILE, fixture.SOURCE, "binary.dat")}
            request[side] = dict(revision=case.head, fingerprint=diagnostics.fingerprint(files),
                                 covered=diagnostics.coverage(files, "jetbrains"))
        hashes = subprocess.check_output([sys.executable, "-I", "-B", str(case.runner), "inspect"],
                                         cwd=self.home, env=case.env, input=json.dumps(request).encode(), timeout=10)
        self.data = dict(request=request, jdk=25, dependencies="b" * 64, environment="c" * 64,
                         markers=self.markers, inventories=json.loads(hashes))
        fixture.write(self.approval, self.data)
        shutil.copyfile(Path(__file__).with_name("inspection_adapter.py"), case.runner)

    def test_partial_stage_blocks_and_request_drift_suspends(self):
        self.prepare(b"bad\n")
        before = self.case.state()
        self.assertEqual(1, self.case.invoke(1)["counts"]["new"])
        self.case.invoke(2, "--policy", "regressions-v1")
        self.assertEqual(before, self.case.state())
        self.case.stage(b"good\n")
        self.case.invoke(2)

    def test_cache_requires_all_original_evidence_and_tools(self):
        self.prepare()
        self.assertFalse(self.case.invoke(0)["reused"])
        self.assertTrue(self.case.invoke(0)["reused"])
        for path in (self.approval, self.home / "reference-reports/inventory.json",
                     self.home / "candidate-reports/ide.json", self.home / "reference-reports/qodana.json",
                     self.ide, self.qodana, self.jdk / "release", self.java, self.javac):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.unlink()
                self.case.invoke(2)
                path.write_bytes(original + b"!")
                self.case.invoke(2)
                path.write_bytes(original)
        self.assertTrue(self.case.invoke(0)["reused"])

    def test_reissued_approved_inventory_changes_evidence_and_is_validated_again(self):
        self.prepare()
        first = self.case.invoke(0)
        path = self.home / "candidate-reports/inventory.json"
        manifest = json.loads(path.read_bytes())
        manifest["sources"][0]["durationMs"] += 1
        self.data["inventories"]["candidate"] = fixture.write(path, manifest)
        fixture.write(self.approval, self.data)
        second = self.case.invoke(0)
        self.assertFalse(second["reused"])
        self.assertNotEqual(first["evidence"], second["evidence"])
        manifest["sources"][0]["complete"] = False
        self.data["inventories"]["candidate"] = fixture.write(path, manifest)
        fixture.write(self.approval, self.data)
        self.case.invoke(2)

    def test_invalid_markers_and_links_are_rejected(self):
        self.prepare()
        text = self.home / "marker.txt"
        text.write_bytes(b"fixture")
        for invalid in ({}, {self.ide.name: digest(self.ide.read_bytes())}, {str(self.ide): "0" * 64},
                        {str(text): digest(text.read_bytes())}):
            self.data["markers"]["ide"] = invalid
            fixture.write(self.approval, self.data)
            self.case.invoke(2)
        self.markers["ide"] = {}
        self.pin("ide", self.ide, b"fixture")
        fixture.write(self.approval, self.data)
        self.case.invoke(2)
        self.markers["ide"] = {}
        self.pin("ide", self.home / "idea.sh", b"#!/bin/sh\n")
        marker = self.home / "idea.sh"
        fixture.write(self.approval, self.data)
        (self.home / "alias").hardlink_to(marker)
        self.case.invoke(2)

    def assert_swap_rejected(self, kind, path):
        original_hash, original_stream_hash = hashlib.sha256, hashlib.file_digest
        valid = path.read_bytes()
        self.pin(kind, path, b"invalid " + kind.encode())

        def swap(result):
            if result.hexdigest() == self.markers[kind][str(path)]:
                path.write_bytes(valid)
            return result

        with (patch.dict(os.environ, JAVA_HOME=str(self.jdk)),
              patch.object(hashlib, "sha256", lambda data: swap(original_hash(data))),
              patch.object(hashlib, "file_digest", lambda *args: swap(original_stream_hash(*args)))):
            with self.assertRaises(ValueError):
                inspection_adapter.check_tools(self.markers)
        self.assertEqual(valid, path.read_bytes())

    def test_version_must_match_the_hashed_bytes(self):
        self.assert_swap_rejected("jdk", self.jdk / "release")

    def test_launcher_header_must_match_the_hashed_bytes(self):
        self.assert_swap_rejected("ide", self.ide)

    def test_wrong_jdk_even_with_approved_release(self):
        self.prepare()
        for version in ("21", "25.invalid"):
            with self.subTest(version=version):
                self.pin("jdk", self.jdk / "release", f'JAVA_VERSION="{version}"\n'.encode())
                fixture.write(self.approval, self.data)
                self.case.invoke(2)

    def test_inspect_refuses_existing_destination(self):
        self.prepare()
        path = self.home / "reference-reports/inventory.json"
        before = digest(path.read_bytes())
        result = subprocess.run([sys.executable, "-I", "-B", str(self.case.runner), "inspect"],
                                cwd=self.home, env=self.case.env, input=json.dumps(self.data["request"]).encode(),
                                capture_output=True, timeout=10)
        self.assertEqual((2, b"", b""), (result.returncode, result.stdout, result.stderr))
        self.assertEqual(before, digest(path.read_bytes()))
