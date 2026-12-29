"""Check the read-only adapter and its durable Jenkins correlation."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from ci import source
from ci.broker import Broker
from ci.__main__ import main
from ci.client import Jenkins, parameters
from ci.jenkins.credentials import export_credentials
from ci.measure import fixture, git, peak
from ci.registry import Registry, preflight
from ci.service import background_watch, scan, watch
from ci.source import Config, revisions
from ci.test_cluster import Cluster, target_cases


class MonitorTest(unittest.TestCase):
    def test_target_ref_pattern(self):
        script = Path(__file__).with_name("jenkins").joinpath("Jenkinsfile").read_text()
        pattern = re.search(r"params\.TARGET_REF ==~ /(.+?)/\)", script)[1]
        for branch in ("a..b", "a//b", "a/.b", "a.lock/b", "a.lock", "a.", "a/", "a/b-c_2.3", "a/-b"):
            ref = "refs/heads/" + branch
            with self.subTest(ref=ref):
                self.assertEqual(bool(re.fullmatch(pattern, ref)), bool(source.valid_ref(ref)))
        for target, tip, expected in target_cases():
            with self.subTest(target=target, tip=tip):
                self.assertEqual(source.valid_target(self.main, "b" * 40, target, tip), expected)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        home = Path(directory.name) / "credentials"
        home.mkdir()
        home.with_name("credentials.authorizations").mkdir()
        self.repo, self.path = fixture(home)
        self.config = Config.read(self.path)
        self.registry = Registry(self.config)
        self.client: Jenkins = self.registry.client
        self.main, self.review = self.config.refs

    def commit(self, ref):
        git(self.repo, "commit", "--allow-empty", "-m", ref)
        sha = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "update-ref", ref, sha)
        return sha

    def test_job_names_before_registry_access(self):
        alias = self.config.alias
        jobs = source.JOBS[alias].copy()
        self.assertEqual(set(jobs.values()), {"iacockpit-master", "iacockpit-branches"})
        with patch.dict(source.JOBS, {alias: jobs}):
            for offline in (False, True):
                for name in ("j", "j" * 64, "A_0-z", "master", "main", "review"):
                    jobs["branches"] = name
                    self.assertEqual(Config.read(self.path, offline=offline).job(self.review), name)
            before = self.config.state.read_bytes()
            for name in ("j" * 65, "", "a.b", None):
                jobs["branches"] = name
                for command in ("scan", "stop"):
                    args = ["ci", "--config", str(self.path), command]
                    with self.subTest(name=name, command=command), patch.object(sys, "argv", args), \
                            patch("ci.__main__.Registry") as registry, patch("sys.stderr", new_callable=StringIO) as error:
                        with self.assertRaisesRegex(ValueError, "Invalid job name"):
                            main()
                        self.assertIn("Invalid job name", error.getvalue())
                        registry.assert_not_called()
                        self.assertEqual(self.config.state.read_bytes(), before)
            jobs["branches"] = "review"
            jobs["master"] = "j" * 65
            with self.assertRaisesRegex(ValueError, "Invalid job name"):
                Config.read(self.path)

    def test_job_rename_preserves_v4_attempts(self):
        with patch.object(Jenkins, "submit", return_value=("rejected", None)) as submit:
            sha = self.commit(self.main)
            previous, _ = self.registry.admit(self.main, sha)
            legacy = "j" * 65
            with self.registry.transaction() as db:
                db.execute("UPDATE attempts SET job=? WHERE id=?", (legacy, previous))
            jobs = {**source.JOBS[self.config.alias], "branches": "j" * 64}
            with patch.dict(source.JOBS, {self.config.alias: jobs}):
                migrated = Registry(Config.read(self.path))
                current, _ = migrated.admit(self.main, sha)
                self.assertIsNone(migrated.admit(self.main, sha))
                with self.assertRaisesRegex(ValueError, "Unknown parent"):
                    migrated.retry(previous)
                migrated = Registry(Config.read(self.path))
                migrated.retry(current)
                old, new, child = migrated.history()
                self.assertEqual((old["id"], old["job"]), (previous, legacy))
                self.assertEqual((new["job"], child["job"], child["parent"]), ("j" * 64, "j" * 64, current))
                self.assertEqual(submit.call_count, 3)

    def test_exact_ref_and_read_only_git(self):
        (self.repo / "monitor.json").write_text('{"refs":["refs/heads/excluded"]}')
        self.commit("refs/heads/main/child")
        git(self.repo, "config", "core.fsmonitor", "touch leaked")
        snapshot = {p: p.read_bytes() for p in self.repo.rglob("*") if p.is_file()}
        self.assertEqual(scan(self.registry), 0)
        self.assertEqual(self.registry.history(), [])
        self.assertEqual(snapshot, {p: p.read_bytes() for p in self.repo.rglob("*") if p.is_file()})

    def assert_review_only(self, sha, invalid="refs/heads/main"):
        rejected = []
        self.assertEqual(list(revisions(self.config, rejected.append)), [(self.review, sha)])
        self.assertEqual(rejected, [invalid])

    def test_compaction_admits_only_the_current_tip(self):
        self.assert_compaction(after_lookup=False)

    def test_compaction_before_stat_admits_only_the_current_tip(self):
        self.assert_compaction(after_lookup=True)

    def assert_compaction(self, *, after_lookup):
        metadata = self.repo / ".git"
        loose = metadata / self.main
        packed = metadata / "packed-refs"
        previous, tip = self.commit(self.main), self.commit(self.main)
        packed.write_text(f"{previous} {self.main}\n")
        loose.write_text(f"{tip}\n")
        read_packed = source.packed_refs
        lookup = source.loose_path

        def find_loose(directory, ref):
            path = lookup(directory, ref)
            if after_lookup and path == loose:
                packed.write_text(f"{tip} {self.main}\n")
                loose.unlink()
            return path

        def compact(directory, refs):
            snapshot = read_packed(directory, refs)
            if not after_lookup and loose.exists():
                self.assertEqual(snapshot[self.main], previous.encode())
                packed.write_text(f"{tip} {self.main}\n")
                loose.unlink()
            return snapshot

        posts = []

        def request(path, fields=None, *, admission=None):
            if fields is None:
                return {"items": [], "allBuilds": []}
            self.assertEqual(path, f"/job/{self.config.job(self.main)}/buildWithParameters")
            posts.append((fields["REF"], fields["SHA"]))
            return "queued", None

        with patch.object(self.client, "request", request):
            with patch.object(source, "packed_refs", compact), patch.object(source, "loose_path", find_loose):
                self.assertEqual(scan(self.registry), 0)
            self.assertFalse(loose.exists())
            first = self.registry.history()
            self.assertEqual(scan(self.registry), 0)
        expected = [(self.main, tip)]
        self.assertEqual([(row["ref"], row["sha"]) for row in first], expected)
        self.assertEqual([(row["ref"], row["sha"]) for row in self.registry.history()], expected)
        self.assertEqual(posts, expected)

    def test_unstable_packed_tip_does_not_hide_loose_review(self):
        sha = self.commit(self.review)
        values = [{self.main: letter * 40} for letter in (b"a", b"b", b"c")]
        with patch.object(source, "packed_refs", side_effect=values):
            self.assert_review_only(sha)

    def test_symbolic_main_does_not_hide_packed_review(self):
        sha = self.commit(self.review)
        git(self.repo, "update-ref", self.main, sha)
        git(self.repo, "pack-refs", "--all")
        (self.repo / ".git" / self.main).write_bytes(b"ref: refs/heads/synthetic-secret\n")
        self.assert_review_only(sha)

    def test_invalid_packed_main_does_not_hide_packed_review(self):
        sha = self.commit(self.review)
        git(self.repo, "pack-refs", "--all")
        packed = self.repo / ".git" / "packed-refs"
        packed.write_bytes(b"\xffsynthetic-secret refs/heads/main\n" + f"{sha} {self.review}\n".encode())
        self.assert_review_only(sha)

    def test_unreadable_main_does_not_hide_loose_review(self):
        sha = self.commit(self.review)
        git(self.repo, "update-ref", self.main, sha)
        original = Path.open

        def open_ref(path, *args, **kwargs):
            if path == self.repo / ".git" / self.main:
                raise PermissionError("synthetic-secret")
            return original(path, *args, **kwargs)

        with patch.object(Path, "open", open_ref):
            self.assert_review_only(sha)

    def test_unavailable_packed_refs_do_not_hide_loose_review(self):
        sha = self.commit(self.review)
        (self.repo / ".git" / "packed-refs").mkdir()
        self.assert_review_only(sha, "packed-refs")

    def test_forbidden_before_post_and_revoked_retry(self):
        with patch.object(self.client, "submit", return_value=("queued", None)) as submit:
            for ref, sha in [("refs/heads/excluded", "f" * 40), (self.main, "0" * 40), (self.main, "HEAD")]:
                with self.assertRaises(ValueError):
                    self.registry.admit(ref, sha)
            sha = self.commit(self.review)
            with self.assertRaises(ValueError):
                self.registry.admit(self.main, sha)
            self.assertEqual(self.registry.history(), [])
            git(self.repo, "update-ref", self.main, sha)
            identifier, _ = self.registry.admit(self.main, sha)
            submit.assert_called_once()
        restricted = Registry(replace(self.config, refs=(self.review,)))
        with self.assertRaises(ValueError):
            restricted.retry(identifier)
        with self.assertRaises(ValueError):
            Registry(replace(self.config, repository=self.repo.parent))
        self.assertEqual(len(restricted.history()), 1)

    def test_unknown_object_does_not_consume_the_automatic_key(self):
        path = self.repo / ".git" / self.main
        sha = self.commit(self.main)
        obj = self.repo / ".git/objects" / sha[:2] / sha[2:]
        unavailable = obj.rename(self.repo / "unavailable")
        with patch.object(self.client, "submit", return_value=("queued", None)) as submit:
            self.assertEqual(scan(self.registry), 1)
            submit.assert_not_called()
            self.assertEqual(self.registry.history(), [])
            unavailable.rename(obj)
            self.assertEqual(path.read_text().strip(), sha)
            self.assertEqual(scan(self.registry), 0)
            submit.assert_called_once()

    def test_concurrent_first_post_publishes_separate_authorizations(self):
        self.client.token.write_bytes(b"synthetic-token")
        branches = [(ref, self.commit(ref)) for ref in self.config.refs]
        with patch("http.client.HTTPConnection") as connection:
            answer = connection.return_value.getresponse.return_value
            answer.status = 201
            answer.getheader.return_value = "/queue/item/1/"
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda item: Registry(self.config).admit(*item), branches))
            self.assertEqual([status for _, status in results], ["queued", "queued"])
            self.assertEqual(connection.return_value.request.call_count, 2)
        root = self.config.state.parent.with_name("credentials.authorizations")
        self.assertEqual(len(list(root.iterdir())), 3)
        for row in self.registry.history():
            ticket = json.loads((root / row["id"]).read_bytes())
            self.assertEqual(ticket["parameters"], parameters(row))
            self.assertEqual(ticket["origin"], (root / "origin").read_text())
            self.assertNotIn("synthetic-token", str(ticket))

    def test_v3_untouched(self):
        old = self.path.with_suffix(".sqlite3")
        old.write_bytes(b"original")
        Registry(Config.read(self.path))
        self.assertEqual(old.read_bytes(), b"original")

    def test_concurrent_admission_is_at_most_once(self):
        sha = self.commit(self.main)
        with patch("ci.client.Jenkins.submit", side_effect=TimeoutError) as submit:
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _: Registry(self.config).admit(self.main, sha), range(12)))
            submit.assert_called_once()
        self.assertEqual(sum(bool(result) for result in results), 1)
        with patch.object(self.client, "request", side_effect=[{"items": []}, {"allBuilds": []}]):
            self.registry.reconcile()
        self.assertEqual(self.registry.history()[0]["status"], "unknown")

    @patch("ci.client.Jenkins.submit", return_value=("queued", None))
    @patch("ci.registry.Registry.reconcile")
    def test_targeted_scan_after_restart(self, _reconcile, submit):
        config = replace(self.config, target="refs/heads/master")
        target = self.commit("refs/heads/master")
        first = self.commit(self.main)
        second = self.commit(self.review)
        started = time.monotonic()
        self.assertEqual(scan(Registry(config)), 0)
        third = self.commit(self.main)
        self.assertEqual(scan(Registry(config)), 0)
        self.assertEqual(scan(Registry(config)), 0)
        self.assertLess(time.monotonic() - started, 60)
        self.assertEqual(submit.call_count, 3)
        self.assertEqual([(row["ref"], row["sha"], row["target_sha"]) for row in self.registry.history()],
                         [(self.main, first, target), (self.review, second, target), (self.main, third, target)])

    @patch("ci.client.Jenkins.submit", side_effect=TimeoutError)
    def test_returning_target_after_v6_migration_is_reserved_once(self, submit):
        config = replace(self.config, target=source.MASTER)
        revision = self.commit(self.main)
        first = self.commit(source.MASTER)
        registry = Registry(config)
        original, _ = registry.admit(self.main, revision)
        counts = [submit.call_count]
        second = self.commit(source.MASTER)
        registry.admit(self.main, revision)
        counts.append(submit.call_count)
        history = registry.history()
        with registry.transaction() as db:
            db.execute("DROP INDEX automatic")
            db.execute("""CREATE UNIQUE INDEX automatic ON attempts(repo, ref, sha, target_ref, target_sha, job)
                          WHERE parent IS NULL""")
            db.execute("PRAGMA user_version=6")
        restarted = Registry(config)
        self.assertEqual(restarted.history(), history)
        self.assertIsNone(restarted.admit(self.main, revision))
        counts.append(submit.call_count)
        git(self.repo, "update-ref", source.MASTER, first)
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: Registry(config).admit(self.main, revision), range(8)))
        counts.append(submit.call_count)
        self.assertEqual(counts, [1, 2, 2, 3])
        returned, = [result for result in results if result]
        self.assertEqual(returned[1], "unknown")
        self.assertNotEqual(returned[0], original)
        self.assertEqual([row["target_sha"] for row in restarted.history()], [first, second, first])
        self.assertIsNone(restarted.history()[-1]["parent"])
        self.assertIsNone(Registry(config).admit(self.main, revision))
        child, _ = restarted.retry(returned[0])
        replay = restarted.history()[-1]
        self.assertEqual((replay["id"], replay["parent"]), (child, returned[0]))
        self.assertIsNone(Registry(config).admit(self.main, revision))
        self.assertEqual(submit.call_count, 4)

    def restore_v4_schema(self):
        with self.registry.transaction() as db:
            db.execute("DROP INDEX automatic")
            db.execute("CREATE UNIQUE INDEX automatic ON attempts(repo,ref,sha) WHERE parent IS NULL")
            for name in ("target_ref", "target_sha", "pipeline"):
                db.execute("ALTER TABLE attempts DROP COLUMN " + name)
            db.execute("PRAGMA user_version=4")

    def test_migration_requires_explicit_recovery_of_empty_legacy_directory(self):
        self.check_legacy_recovery({})

    def test_migration_requires_explicit_recovery_of_legacy_draft(self):
        self.check_legacy_recovery({"manifest.json.pending": b'{"status":'})

    def test_migration_rejects_unexpected_legacy_archive_content(self):
        self.check_legacy_recovery({"unexpected": b"x"}, unexpected=True)

    def check_legacy_recovery(self, contents, *, unexpected=False):
        with patch("ci.client.Jenkins.submit", return_value=("queued", None)):
            attempt, _ = self.registry.admit(self.main, self.commit(self.main))
        self.registry.record(self.registry.history()[0], "finished", self.client.url + "/job/iacockpit-branches/42/", "FAILURE")
        self.restore_v4_schema()
        original = self.config.state.read_bytes()
        folder = self.config.state.parent / "builds" / attempt
        folder.mkdir(parents=True)
        for name, payload in contents.items():
            (folder / name).write_bytes(payload)
        error = "Unexpected incomplete archive" if unexpected else "incomplete 026 archive " + attempt
        for operation in (preflight, Registry, Registry):
            with self.assertRaisesRegex(ValueError, error):
                operation(self.config)
            self.assertEqual(self.config.state.read_bytes(), original)
            self.assertEqual({p.name: p.read_bytes() for p in folder.iterdir()}, contents)
        if unexpected:
            return
        retained = folder.rename(self.config.state.parent / attempt)
        preflight(self.config)
        self.assertEqual(self.config.state.read_bytes(), original)
        with patch("ci.broker.cleanup"):
            for _ in range(2):
                upgraded = Registry(self.config)
                Broker(upgraded, "ci027-test", "sha256:" + "a" * 64).recover()
                self.assertFalse(folder.exists())
                self.assertEqual({p.name: p.read_bytes() for p in retained.iterdir()}, contents)
        with patch("ci.client.Jenkins.submit", return_value=("queued", None)):
            self.assertEqual(upgraded.admit(self.main, self.commit(self.main))[1], "queued")
        self.assertEqual([row["pipeline"] for row in upgraded.history()], ["026", "027"])

    @patch("ci.client.Jenkins.submit", return_value=("queued", None))
    def test_migration_and_concurrent_target_admissions(self, submit):
        source = self.commit(self.main)
        first, _ = self.registry.admit(self.main, source)
        child, _ = self.registry.retry(first)
        self.restore_v4_schema()
        previous = [dict(row) for row in self.registry.history()]
        upgraded = Registry(self.config)
        self.assertIsNone(upgraded.admit(self.main, source))
        old, retry = upgraded.history()
        self.assertEqual((old["id"], retry["id"], retry["parent"]), (first, child, first))
        for before, after in zip(previous, upgraded.history(), strict=True):
            self.assertEqual(dict(after), dict(before, target_ref="", target_sha="", pipeline="026"))
            self.assertNotIn("TARGET_SHA", parameters(after))

        target = "refs/heads/master"
        data = json.loads(self.path.read_bytes())
        for invalid in ("HEAD", self.main, "refs/heads/../test", True):
            self.path.write_text(json.dumps(dict(data, target=invalid)))
            with self.assertRaises(ValueError):
                Config.read(self.path)
        self.path.write_text(json.dumps(dict(data, target=target)))
        config = Config.read(self.path)
        observer = Registry(config)
        with self.assertRaisesRegex(ValueError, "target"):
            observer.admit(self.main, source)
        tip = self.commit(target)
        git(self.repo, "pack-refs", "--all")
        with ThreadPoolExecutor(max_workers=4) as pool:
            attempts = list(pool.map(lambda _: Registry(config).admit(self.main, source), range(8)))
        self.assertEqual(sum(bool(attempt) for attempt in attempts), 1)
        parent = observer.history()[-1]
        moved = self.commit(target)
        restarted = Registry(config)
        restarted.admit(self.main, source)
        restarted.retry(parent["id"])
        current, replay = restarted.history()[-2:]
        self.assertEqual(parameters(current)["TARGET_SHA"], moved)
        self.assertEqual(parameters(replay)["TARGET_SHA"], tip)
        self.assertEqual(parameters(replay)["TARGET_REF"], target)
        self.assertEqual(replay["parent"], parent["id"])
        self.assertIsNone(Registry(config).admit(self.main, source))
        self.assertEqual(submit.call_count, 5)

    def stop_cli(self):
        subprocess.run([sys.executable, "-m", "ci", "--config", str(self.path), "stop"],
                       check=True, timeout=8)
        self.assertTrue(self.registry.stopping())

    def test_stop_after_observer_lock_before_first_scan(self):
        self.commit(self.main)

        def before_watch(registry, cancelled):
            with self.assertRaises(sqlite3.OperationalError), self.registry.exclusive():
                self.fail("Concurrent observer")
            self.stop_cli()
            self.assertTrue(registry.stopping())
            watch(registry, cancelled)

        with patch("sys.argv", ["ci", "--config", str(self.path), "watch"]), \
                patch("ci.client.Jenkins.submit", return_value=("queued", None)) as submit:
            with patch("ci.__main__.watch", side_effect=before_watch):
                main()
            submit.assert_not_called()
            self.assertEqual(self.registry.history(), [])
            with patch("ci.__main__.Event") as event:
                event.return_value.is_set.side_effect = [False, True]
                main()
            submit.assert_called_once()

    def test_stop_during_retry_reconciliation_cancels_before_reservation(self):
        sha = self.commit(self.main)
        command = ["ci", "--config", str(self.path)]
        with patch("ci.client.Jenkins.submit", return_value=("queued", None)) as submit, \
                patch("sys.stdout", new_callable=StringIO) as stdout, \
                patch("sys.stderr", new_callable=StringIO) as stderr:
            parent, _ = self.registry.admit(self.main, sha)
            original, = self.registry.history()
            retry = [*command, "retry", parent]

            def stop_during_lookup(pending):
                self.assertEqual([row["id"] for row in pending], [parent])
                Registry(self.config).stop()
                return []

            with patch("sys.argv", retry), patch("ci.client.Jenkins.lookup", side_effect=stop_during_lookup):
                code = main()
            self.assertNotEqual(code, 0)
            self.assertIn("Retry cancelled before reservation", stderr.getvalue())
            self.assertEqual(stdout.getvalue(), "")
            self.assertEqual(self.registry.history(), [original])
            submit.assert_called_once()

            with patch("ci.client.Jenkins.lookup", return_value=[]):
                with patch("sys.argv", [*command, "scan"]):
                    self.assertEqual(main(), 0)
                self.assertEqual(self.registry.history(), [original])
                submit.assert_called_once()
                self.assertNotEqual(self.commit(self.main), sha)
                with patch("sys.argv", retry):
                    self.assertEqual(main(), 0)
            previous, child = self.registry.history()
            self.assertEqual(previous, original)
            self.assertEqual((child["parent"], child["ref"], child["sha"]), (parent, self.main, sha))
            self.assertEqual(stdout.getvalue(), f"queued {child['id']}\n")
            self.assertEqual(submit.call_count, 2)
            self.assertEqual(submit.call_args.args[0]["id"], child["id"])

    def test_offline_stop(self):
        self.repo.rename(self.repo.with_name("offline"))
        self.stop_cli()

    def test_interruption_after_reservation_never_resubmits(self):
        sha = self.commit(self.main)
        with patch.object(self.client, "submit", side_effect=KeyboardInterrupt), \
                self.assertRaises(KeyboardInterrupt):
            self.registry.admit(self.main, sha)
        resumed = Registry(self.config)
        resumed_client: Jenkins = resumed.client
        with patch.object(resumed_client, "request", side_effect=[{"items": []}, {"allBuilds": []}]), \
                patch.object(resumed_client, "submit") as submit:
            self.assertEqual(scan(resumed), 0)
            submit.assert_not_called()
        row, = resumed.history()
        self.assertEqual((row["sha"], row["status"]), (sha, "unknown"))

    def test_stop_after_reservation_before_post(self):
        sha = self.commit(self.main)
        submit = self.registry.client.submit
        self.registry.client.token.write_bytes(b"synthetic-token")

        def after_commit(row):
            self.assertEqual(self.registry.history()[0]["status"], "unknown")
            self.stop_cli()
            return submit(row)

        with patch.object(self.client, "submit", side_effect=after_commit), \
                patch("http.client.HTTPConnection") as connection:
            connection.return_value.getresponse.return_value.status = 403
            identifier, status = self.registry.admit(self.main, sha)
            connection.return_value.request.assert_not_called()
            self.assertEqual(status, "stopped")
        resumed = Registry(self.config)
        resumed_client: Jenkins = resumed.client
        with patch.object(resumed_client, "lookup", return_value=[]) as lookup, \
                patch.object(resumed_client, "submit", return_value=("queued", None)) as retry:
            self.assertEqual(scan(resumed), 0)
            lookup.assert_not_called()
            retry.assert_not_called()
            resumed.retry(identifier)
            retry.assert_called_once()
        original, child = resumed.history()
        self.assertEqual(original["status"], "stopped")
        self.assertEqual((child["parent"], child["sha"]), (identifier, sha))

    def test_invalid_queue_response_is_rejected(self):
        with patch.object(self.client, "request", return_value=[]), self.assertRaises(ValueError):
            list(self.client.lookup([]))

    def test_invalid_jenkins_history_preserves_pending_attempt(self):
        with patch.object(self.client, "request", return_value=("queued", None)) as post:
            self.registry.admit(self.main, self.commit(self.main))
            post.assert_called_once()
        original = self.registry.history()
        for queue, builds in [
            ({"items": [{"task": None}]}, {"allBuilds": []}),
            ([], {"allBuilds": []}),
            ({"items": {}}, {"allBuilds": []}),
            ({"items": []}, {"allBuilds": None}),
            ({"items": []}, {"allBuilds": [None]}),
            ({"items": []}, {"allBuilds": [{"actions": [None]}]}),
            ({"items": []}, {"allBuilds": [{"actions": [{"parameters": [None]}]}]}),
        ]:
            with self.subTest(queue=queue, builds=builds), \
                    patch.object(self.client, "request", side_effect=[queue, builds]):
                with self.assertRaises(ValueError):
                    self.registry.reconcile()
                self.assertEqual(self.registry.history(), original)

    def test_reconciliation_requires_a_unique_claim_after_restart(self):
        with patch.object(self.client, "submit", side_effect=ConnectionResetError):
            self.registry.admit(self.main, self.commit(self.main))
        row, = self.registry.history()
        actions = [{"parameters": [{"name": k, "value": v} for k, v in parameters(row).items()]}]
        rejected = dict(number=1, building=False, result="FAILURE", actions=actions, displayName="#1")
        owner = dict(rejected, number=2, building=True, result=None, displayName=f"Admitted {row['id']}")

        def resume(*builds):
            registry = Registry(self.config)
            responses = [{"items": []}, {"allBuilds": list(builds)}]
            with patch.object(registry.client, "request", side_effect=responses):
                registry.reconcile()
            return registry.history()[0]

        label = f"#2 {row['ref']} {row['sha']} - Admitted {row['id']}"
        for builds in ([rejected], [rejected, dict(owner, displayName="#2")],
                       [dict(owner, displayName=label.replace("#2", "#1"))],
                       [dict(owner, displayName=label.replace(row["ref"], "refs/heads/other"))],
                       [dict(owner, displayName=label.replace(row["sha"], "0" * 40))],
                       [dict(owner, displayName=label + " extra")],
                       [owner, dict(rejected, displayName=owner["displayName"])]):
            with self.subTest(builds=builds):
                pending = resume(*builds)
                self.assertEqual((pending["status"], pending["result"], pending["url"]), ("unknown", None, None))
        running = resume(dict(owner, displayName=label), rejected)
        self.assertEqual((running["status"], running["result"]), ("running", None))
        self.assertEqual(running["url"], f"{self.client.url}/job/{row['job']}/2/")
        failed = resume(rejected, dict(owner, building=False, result="FAILURE"))
        self.assertEqual((failed["status"], failed["result"]), ("finished", "FAILURE"))
        self.assertEqual(failed["url"], running["url"])

    def test_invalid_matching_build_or_queue_fields_are_rejected(self):
        with patch.object(self.client, "request", return_value=("queued", None)):
            self.registry.admit(self.main, self.commit(self.main))
        row, = self.registry.history()
        fields = parameters(row)
        actions = [{"parameters": [{"name": k, "value": v} for k, v in fields.items()]}]
        build = dict(number=7, building=False, result="SUCCESS", actions=actions)
        item = {"task": {"name": row["job"]}, "actions": actions}
        for change in (dict(result={}), dict(result=[]), dict(result=""), dict(building=1),
                       dict(number=True), dict(number=0), dict(number=1.5)):
            responses = [{"items": []}, {"allBuilds": [dict(build, **change)]}]
            with self.subTest(change=change), patch.object(self.client, "request", side_effect=responses):
                with self.assertRaises(ValueError):
                    self.registry.reconcile()
                self.assertEqual(self.registry.history(), [row])
        for identifier in (None, False, -1, "2", 1.5):
            responses = [{"items": [dict(item, id=identifier)]}, {"allBuilds": []}]
            with self.subTest(identifier=identifier), patch.object(self.client, "request", side_effect=responses):
                with self.assertRaises(ValueError):
                    self.registry.reconcile()
                self.assertEqual(self.registry.history(), [row])

    def test_status_and_watch_recover_after_invalid_queue(self):
        self.client.token.write_bytes(b"synthetic-token")
        with patch.object(self.client, "request", return_value=("queued", None)) as post:
            self.registry.admit(self.main, self.commit(self.main))
            post.assert_called_once()
        row, = self.registry.history()
        invalid = {"items": [{"task": None}], "message": "synthetic-body"}
        diagnostic = "Cannot refresh Jenkins history. Showing last known state.\n"
        with patch("sys.argv", ["ci", "--config", str(self.path), "status"]), \
                patch("ci.client.Jenkins.request", side_effect=[invalid, {"allBuilds": []}]), \
                patch("sys.stdout", new_callable=StringIO) as stdout, \
                patch("sys.stderr", new_callable=StringIO) as stderr:
            self.assertEqual(main(), 1)
            self.assertEqual(json.loads(stdout.getvalue()), dict(row))
            self.assertEqual(stderr.getvalue(), diagnostic)

        def actions(fields):
            return [{}, {"parameters": [{"name": k, "value": v} for k, v in fields.items()]}]

        expected = parameters(row)
        queue = {"items": [{"id": 5, "task": {"name": row["job"]}, "actions": actions(expected)}]}
        build = dict(number=7, building=False, result="SUCCESS", actions=actions(expected),
                     displayName=f"Admitted {row['id']}")
        other = dict(build, number=6, actions=actions(dict(expected, ATTEMPT="other")))
        queues = iter([invalid, queue])
        histories = iter([[], [other, build]])

        def request(path, fields=None, *, admission=None):
            self.assertIsNone(fields)
            if path.startswith("/queue/"):
                return next(queues)
            self.assertTrue(path.startswith(f"/job/{row['job']}/"))
            return {"allBuilds": next(histories)}

        cancelled = Mock()
        cancelled.is_set.side_effect = [False, False, True]
        with patch.object(self.client, "request", request), patch("sys.stderr", new_callable=StringIO) as stderr:
            watch(self.registry, cancelled)
            self.assertEqual(stderr.getvalue(), diagnostic)
        updated, = self.registry.history()
        self.assertEqual(updated["id"], row["id"])
        self.assertEqual((updated["status"], updated["result"]), ("finished", "SUCCESS"))
        self.assertEqual(updated["url"], f"{self.client.url}/job/{row['job']}/7/")

    def test_missing_windows_sid_prevents_credential_export(self):
        home = self.repo.parent / "credentials"
        with patch("os.name", "nt"), patch("subprocess.check_output", return_value=b""), \
                patch("subprocess.run") as run, self.assertRaises(ValueError):
            export_credentials(home, [])
        run.assert_not_called()
        self.assertEqual(list(home.iterdir()), [])

    def test_redirect_is_never_followed(self):
        self.registry.client.token.write_bytes(b"synthetic-token")
        with patch("http.client.HTTPConnection") as connection:
            response = connection.return_value.getresponse.return_value
            response.status = 302
            response.getheader.return_value = "https://example.invalid/synthetic-token"
            _, status = self.registry.admit(self.main, self.commit(self.main))
            self.assertEqual(status, "unknown")
            connection.assert_called_once_with("127.0.0.1", 18080, timeout=5)
            connection.return_value.request.assert_called_once()
        self.assertNotIn("synthetic-token", str(dict(self.registry.history()[0])))

    def test_stop_does_not_wait_for_jenkins_response(self):
        self.registry.client.token.write_bytes(b"synthetic-token")

        def lose_response():
            self.stop_cli()
            raise TimeoutError

        with patch("http.client.HTTPConnection") as connection:
            connection.return_value.getresponse.side_effect = lose_response
            _, status = self.registry.admit(self.main, self.commit(self.main))
            self.assertEqual(status, "unknown")
            self.assertIsNone(self.registry.admit(self.review, "b" * 40))
            connection.return_value.request.assert_called_once()

    def test_measurement_shutdown_after_git_or_worker_error(self):
        with self.assertRaises(ValueError):
            with background_watch(self.registry):
                raise ValueError("Synthetic Git error")
        with patch("ci.service.watch", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            with background_watch(self.registry):
                pass
        with self.registry.exclusive(), self.assertRaises(sqlite3.OperationalError):
            with background_watch(self.registry):
                self.fail("Concurrent observer")

    def test_reject_overlapping_intervals(self):
        first = dict(ref="main", job="iacockpit-branches", agent="agent1", start_ms=1, end_ms=5)
        for second in [dict(first, agent="agent2"), dict(first, ref="review")]:
            with self.assertRaises(ValueError):
                peak([first, second])


class JenkinsTest(unittest.TestCase):
    def wait_for(self, condition, timeout=40):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if value := condition():
                return value
            time.sleep(0.3)
        self.fail("Jenkins condition timed out")

    @staticmethod
    def output(cluster, job="iacockpit-branches", number=1):
        status, _, text = cluster.request(f"/job/{job}/{number}/consoleText")
        return text if status == 200 else ""

    def test_stop_before_post_leaves_jenkins_empty_until_retry(self):
        with Cluster() as cluster:
            repo, path = fixture(cluster.home, cluster.port)
            git(repo, "commit", "--allow-empty", "-m", "Published")
            sha = git(repo, "rev-parse", "HEAD")
            git(repo, "update-ref", "refs/heads/main", sha)
            config = Config.read(path)
            registry = Registry(config)
            guard = registry.post_guard

            def stop_before_send():
                subprocess.run([sys.executable, "-m", "ci", "--config", str(path), "stop"],
                               check=True, timeout=8)
                return guard()

            client: Jenkins = registry.client
            with patch.object(client, "post_guard", side_effect=stop_before_send):
                identifier, status = registry.admit(config.refs[0], sha)
            self.assertEqual(status, "stopped")
            self.assertEqual(cluster.get("/queue/api/json")["items"], [])
            self.assertEqual(cluster.get("/job/iacockpit-branches/api/json")["builds"], [])
            resumed = Registry(config)
            child, status = resumed.retry(identifier)
            self.assertEqual(status, "queued")
            self.wait_for(lambda: "Finished: SUCCESS" in self.output(cluster))
            resumed.reconcile()
            first, second = resumed.history()
            self.assertEqual(first["status"], "stopped")
            self.assertEqual((second["id"], second["result"]), (child, "SUCCESS"))
            self.assertEqual(len(cluster.get("/job/iacockpit-branches/api/json")["builds"]), 1)

    @staticmethod
    def report_images(cluster):
        containers = cluster.compose("ps", "-q").splitlines()
        images = subprocess.check_output(
            ["docker", "inspect", "--format", "{{.Image}}", *containers], text=True
        ).splitlines()
        if len(images) != 3 or not all(re.fullmatch(r"sha256:[0-9a-f]{64}", image) for image in images):
            raise ValueError("Missing disposable cluster image IDs")
        print(json.dumps(dict(project=cluster.project, images=images)), flush=True)

    def expired_interval(self, cluster, row, number, minimum, limit, *, restarted=False):
        job = row["job"]
        log = self.output(cluster, job, number)
        for name in ("adapter.token", "admin.password"):
            secret = (cluster.home / name).read_text().strip()
            self.assertTrue(secret and secret not in log, "Unsafe Jenkins console output")
        self.assertTrue("Timeout has been exceeded" in log and "Finished: ABORTED" in log)
        self.assertFalse("Accepted " in log or "Finished: SUCCESS" in log)
        # Jenkins can repeat the sleep message when resuming the same pipeline step.
        sleep_messages = log.count("Sleeping for")
        self.assertEqual(log.count("[Pipeline] sleep"), 1)
        if restarted:
            self.assertIn(sleep_messages, (1, 2))
        else:
            self.assertEqual(sleep_messages, 1)
        starts = re.findall(rf"Started {row['id']} on (agent[12]) at (\d+)", log)
        self.assertEqual(log.count(f"Started {row['id']} on"), 1)
        self.assertEqual(len(starts), 1)
        agent, started = starts[0]
        build = cluster.get(f"/job/{job}/{number}/api/json")
        self.assertFalse(build["building"])
        self.assertEqual(build["result"], "ABORTED")
        self.assertEqual((row["status"], row["result"]), ("finished", "ABORTED"))
        reserved, = re.findall(rf"Reserved {row['id']} at (\d+)", log)
        exited, = re.findall(rf"Exited {row['id']} at (\d+)", log)
        interval = dict(job=job, ref=row["ref"], agent=agent, start_ms=int(started), end_ms=int(exited),
                        reserved_ms=int(reserved))
        self.assertLessEqual(interval["reserved_ms"], interval["start_ms"])
        self.assertLess(interval["start_ms"], interval["end_ms"])
        elapsed = interval["end_ms"] - interval["reserved_ms"]
        print(json.dumps(dict(interval, attempt=row["id"], parent=row["parent"], number=number,
                              duration_ms=build["duration"], reserved_duration_ms=elapsed,
                              sleep_messages=sleep_messages, jenkins=build["result"], registry=row["result"])),
              flush=True)
        self.assertTrue(minimum <= elapsed < limit, elapsed)
        if not row["parent"]:
            self.assertTrue(minimum <= build["duration"] < limit, build["duration"])
        return interval

    def test_expiry_uses_controller_exit_even_when_build_duration_disagrees(self):
        cluster = Mock()
        cluster.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ("adapter.token", "admin.password"):
            (cluster.home / name).write_text("private marker")
        attempt = "a" * 32
        row = dict(id=attempt, parent="b" * 32, ref="refs/heads/main", job="iacockpit-branches",
                   status="finished", result="ABORTED")
        cluster.get.return_value = dict(building=False, result="ABORTED", timestamp=1000, duration=35000)
        for elapsed in (14999, 15000, 24999, 25000):
            with self.subTest(elapsed=elapsed):
                log = (f"Reserved {attempt} at 20000\nStarted {attempt} on agent1 at 20100\n"
                       "[Pipeline] sleep\nSleeping for 45 sec\nTimeout has been exceeded\n"
                       f"Exited {attempt} at {20000 + elapsed}\nFinished: ABORTED\n")
                cluster.request.return_value = (200, None, log)
                if elapsed in (14999, 25000):
                    with self.assertRaisesRegex(AssertionError, str(elapsed)):
                        self.expired_interval(cluster, row, 3, 15000, 25000)
                else:
                    interval = self.expired_interval(cluster, row, 3, 15000, 25000)
                    self.assertEqual(interval["end_ms"], 20000 + elapsed)

    def test_agent_loss_expiry_and_linked_retry(self):
        with Cluster(timeout=15, hold=45) as cluster:
            self.report_images(cluster)
            repo, path = fixture(cluster.home, cluster.port)
            (repo / "Jenkinsfile").write_text("error 'Candidate pipeline ran'")
            config = Config.read(path)
            registry = Registry(config)
            for ref in config.refs:
                git(repo, "commit", "--allow-empty", "-m", ref)
                git(repo, "update-ref", ref, "HEAD")
            submit = registry.client.submit

            def drop_response(row):
                self.assertEqual(submit(row)[0], "queued")
                raise ConnectionResetError

            client: Jenkins = registry.client
            with patch.object(client, "submit", side_effect=drop_response):
                self.assertEqual(scan(registry), 1)
            self.assertEqual([r["status"] for r in registry.history()], ["unknown"] * 2)
            self.wait_for(lambda: all("Sleeping for" in self.output(cluster, number=n) for n in (1, 2)))
            resumed = Registry(config)
            self.assertEqual(scan(resumed), 0)
            first, second = resumed.history()
            self.assertEqual([first["status"], second["status"]], ["running"] * 2)
            self.assertNotEqual(first["sha"], second["sha"])
            match = re.search(r"on (agent[12]) at", self.output(cluster))
            if match is None:
                self.fail("Missing Jenkins agent in build output")
            agent = match[1]

            def cli(*args):
                return subprocess.check_output(
                    [sys.executable, "-m", "ci", "--config", str(path), *args], text=True, timeout=15
                )

            git(repo, "update-ref", config.refs[0], second["sha"])
            self.assertIn("queued", cli("retry", first["id"]))
            child = json.loads(cli("status").splitlines()[-1])
            self.assertIn(child["status"], ("queued", "running"))
            self.assertEqual((child["parent"], child["sha"]), (first["id"], first["sha"]))
            print(json.dumps(dict(attempt=child["id"], parent=first["id"], status=child["status"],
                                  stopping_agent=agent)), flush=True)
            cluster.compose("stop", agent)
            self.assertFalse("Sleeping for" in self.output(cluster, number=3))
            self.wait_for(lambda: "Sleeping for" in self.output(cluster, number=3), timeout=25)
            resumed.reconcile()
            rows = resumed.history()
            self.assertEqual([row["result"] for row in rows], ["ABORTED", "ABORTED", None])
            self.assertEqual((rows[2]["id"], rows[2]["status"]), (child["id"], "running"))
            self.wait_for(lambda: "Finished: ABORTED" in self.output(cluster, number=3))
            resumed.reconcile()
            main_attempt, review, retry = resumed.history()
            self.assertEqual((retry["id"], retry["parent"]), (child["id"], main_attempt["id"]))
            intervals = [self.expired_interval(cluster, row, number, 15000, 25000)
                         for row, number in ((main_attempt, 1), (review, 2), (retry, 3))]
            self.assertNotEqual(intervals[2]["agent"], agent)
            self.assertGreaterEqual(intervals[2]["reserved_ms"], intervals[0]["end_ms"])
            self.assertEqual(peak(intervals), 2)
            self.assertEqual(len(cluster.get("/job/iacockpit-branches/api/json")["builds"]), 3)
            self.assertEqual(len(cluster.get("/job/iacockpit-master/api/json")["builds"]), 0)

    def test_controller_restart_keeps_one_timeout_budget(self):
        with Cluster(timeout=30, hold=60) as cluster:
            self.report_images(cluster)
            repo, path = fixture(cluster.home, cluster.port)
            git(repo, "commit", "--allow-empty", "-m", "Published")
            sha = git(repo, "rev-parse", "HEAD")
            git(repo, "update-ref", "refs/heads/main", sha)
            registry = Registry(Config.read(path))
            identifier, _ = registry.admit("refs/heads/main", sha)
            self.wait_for(lambda: "Sleeping for" in self.output(cluster))
            observed = time.monotonic_ns()
            time.sleep(12)
            elapsed_ms = (time.monotonic_ns() - observed) // 1_000_000
            self.assertGreaterEqual(elapsed_ms, 12000)
            active = cluster.get("/job/iacockpit-branches/1/api/json")
            self.assertTrue(active["building"])
            self.assertIsNone(active["result"])
            print(json.dumps(dict(attempt=identifier, active_before_restart_ms=elapsed_ms)), flush=True)
            cluster.compose("restart", "controller")
            cluster.wait_ready()
            self.wait_for(lambda: "Finished: ABORTED" in self.output(cluster))
            registry.reconcile()
            row, = registry.history()
            self.assertEqual(row["id"], identifier)
            self.assertEqual(len(cluster.get("/job/iacockpit-branches/api/json")["builds"]), 1)
            interval = self.expired_interval(cluster, row, 1, 30000, 39000, restarted=True)
            self.assertEqual(peak([interval]), 1)
