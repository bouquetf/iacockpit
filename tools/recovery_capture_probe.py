"""Measure production capture on three disposable, synthetic PostgreSQL 17 sources."""
import hashlib
import json
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import recovery
import recovery_drill as drill
import recovery_postgres as pg
import recovery_store as store
from recovery_store import require


SIZES = (100, 10_000, 100_000)

# Sample inside the source container. RSS is the largest individual postgres
# process at each sample. It includes shared pages and must not be summed.
SAMPLER = """
i=0
while [ ! -e /tmp/iac064-stop ]; do
    [ "$i" -lt 6000 ] || exit 1
    read -r bytes < /sys/fs/cgroup/memory.current
    largest=0
    for status in /proc/[0-9]*/status; do
        # A short-lived backend may exit between enumeration and open.
        while read -r key value unit; do
            case "$key" in
                Name:) [ "$value" = postgres ] || break ;;
                VmRSS:) if [ "$value" -gt "$largest" ]; then largest=$value; fi; break ;;
            esac
        done 2>/dev/null < "$status" || :
    done
    echo "$bytes $largest"
    if [ "$i" -eq 0 ]; then touch /tmp/iac064-sampling; fi
    i=$((i + 1))
    sleep 0.02
done
"""


@contextmanager
def sample_memory(db, pool, result):
    samples = pool.submit(pg.docker, "exec", db, "sh", "-ec", SAMPLER, timeout=135)
    try:
        pg.docker("exec", db, "sh", "-ec",
                  "until [ -e /tmp/iac064-sampling ]; do sleep 0.05; done", timeout=10)
        yield
    finally:
        pg.docker("exec", db, "touch", "/tmp/iac064-stop", timeout=10)
    rows = [tuple(map(int, row.split())) for row in samples.result(timeout=10).splitlines()]
    require(len(rows) >= 2 and all(current > 0 and rss > 0 for current, rss in rows),
            "Incomplete source memory sampling")
    current, rss = zip(*rows)
    result.update(samples=len(rows), memory_current_baseline_bytes=current[0],
                  memory_current_peak_bytes=max(current), largest_postgres_rss_baseline_kib=rss[0],
                  largest_postgres_rss_peak_kib=max(rss))


def write_action(db, size):
    query = f"""
        SET application_name = 'iac064-writer';
        SET statement_timeout = '120s';
        BEGIN;
        UPDATE actions SET state='DONE', revision=revision+1
        WHERE id='{drill.ACTION}' AND revision={size} AND state='IN_PROGRESS'
        RETURNING pg_backend_pid(), (extract(epoch FROM clock_timestamp()) * 1000000)::bigint;
        INSERT INTO mutation_events(resource_kind, resource_id, revision, operation)
        VALUES ('ACTION','{drill.ACTION}',{size + 1},'UPDATE');
        COMMIT;
    """
    return pg.docker("exec", "-i", db, *pg.PSQL, input=query.encode(), timeout=130)


def observe_wait(db, writer):
    query = """
        SELECT w.pid, (extract(epoch FROM w.waitstart) * 1000000)::bigint,
               (extract(epoch FROM clock_timestamp()) * 1000000)::bigint
        FROM pg_locks w JOIN pg_stat_activity a ON a.pid=w.pid
        JOIN pg_locks b ON b.pid=ANY(pg_blocking_pids(w.pid)) AND b.relation=w.relation
        WHERE a.application_name='iac064-writer' AND w.relation='public.actions'::regclass
          AND w.locktype='relation' AND w.mode='RowExclusiveLock' AND NOT w.granted
          AND w.waitstart IS NOT NULL AND b.locktype='relation' AND b.mode='ShareLock' AND b.granted
    """
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if writer.done():
            writer.result()
            raise store.RecoveryError("Writer completed before lock observation")
        observed = pg.docker("exec", "-i", db, *pg.PSQL, input=query.encode(), timeout=10)
        if observed:
            return tuple(map(int, observed.split("|")))
        time.sleep(0.05)
    raise store.RecoveryError("No waiting writer blocked by the SHARE lock")


def measure(root, db, size, operation):
    result = dict(events=size)
    locked = pg.locked

    @contextmanager
    def measured_lock(source, names):
        require(source == db, "Unexpected capture source")
        with ThreadPoolExecutor(max_workers=2) as pool:
            start = time.monotonic_ns()
            with locked(db, names):
                acquired = time.monotonic_ns()
                with sample_memory(db, pool, result):
                    writer = pool.submit(write_action, db, size)
                    pid, wait_start, observed = observe_wait(db, writer)
                    yield
                    require(not writer.done(), "Writer escaped the capture lock")
                leaving = time.monotonic_ns()
            released = time.monotonic_ns()
            resumed_pid, resumed = map(int, writer.result(timeout=10).split("|"))
            require(pid == resumed_pid and wait_start <= observed < resumed,
                    "Writer identity or database clock mismatch")
            # The true lock duration falls between the inner and outer host
            # timings. The writer interval ends at UPDATE RETURNING on the server.
            result.update(lock_lower_ms=(leaving - acquired) / 1e6,
                          lock_upper_ms=(released - start) / 1e6,
                          writer_wait_to_returning_ms=(resumed - wait_start) / 1000)

    with patch.object(pg, "locked", measured_lock):
        start = time.monotonic_ns()
        generation = recovery.capture(root, db, db, drill.VERSION, operation=operation)
        result["capture_ms"] = (time.monotonic_ns() - start) / 1e6
    require("writer_wait_to_returning_ms" in result, "Capture lock was not measured")
    return generation, result


def trial(size):
    source, target = uuid4().hex, uuid4().hex
    with tempfile.TemporaryDirectory(prefix="iac064-") as temp:
        root = Path(temp).resolve() / "recovery"
        store.initialize(root, [recovery.ROOT])
        with pg.fresh(operation=source) as db:
            drill.populate(db)
            drill.check_sample(db)
            pg.sql(db, f"""
                INSERT INTO mutation_events(resource_kind, resource_id, revision, operation)
                SELECT 'ACTION','{drill.ACTION}',n,'UPDATE' FROM generate_series(3,{size}) AS n;
                UPDATE actions SET revision={size} WHERE id='{drill.ACTION}';
            """)
            original = pg.snapshot(db)
            require(original["tables"]["mutation_events"]["rows"] == size, "Incomplete synthetic history")
            history_bytes = int(pg.sql(db, "SELECT pg_total_relation_size('mutation_events')"))
            generation, result = measure(root, db, size, target)
            committed = pg.sql(db, f"""
                SELECT count(*) FROM actions a JOIN mutation_events e ON a.id=e.resource_id
                WHERE a.id='{drill.ACTION}' AND a.state='DONE' AND a.revision={size + 1}
                  AND e.resource_kind='ACTION' AND e.revision=a.revision AND e.operation='UPDATE'
            """)
            require(committed == "1", "Concurrent mutation did not commit")
            directory, data = store.latest(root)
            require(directory.name == generation and data["database"] == original
                    and data["catalog"]["profile"]["sha256"] == hashlib.sha256(drill.MARKER.encode()).hexdigest(),
                    "Verified generation differs from the original source")
            result.update(postgres=data["schema"]["postgres"], history_relation_bytes=history_bytes,
                          dump_bytes=(directory / "postgres.dump").stat().st_size,
                          catalog_bytes=(directory / "catalog.tar").stat().st_size)
    for operation in (source, target):
        pg.unused("iac064-" + operation)
    require(not Path(temp).exists(), "Temporary recovery directory remains")
    print(json.dumps(dict(result, writer_committed=True, consistent=True, cleaned=True), sort_keys=True),
          flush=True)


if __name__ == "__main__":
    for events in SIZES:
        trial(events)
