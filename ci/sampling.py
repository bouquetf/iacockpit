"""Read resource usage from a live, owned container."""

import subprocess
import time

from .runner.probe import docker


def sample_runner(runner):
    script = """
        cut -d' ' -f1 /proc/uptime
        awk '/^usage_usec / {print $2}' /sys/fs/cgroup/cpu.stat
        cat /sys/fs/cgroup/memory.current
        df -k --output=used /tmp | tail -1
    """
    probe = subprocess.run(["docker", "exec", runner, "sh", "-ec", script], capture_output=True, timeout=5)
    if probe.returncode:
        # Docker can reject exec before the broker's removal is visible in ps.
        for attempt in range(5):
            if attempt:
                time.sleep(0.25)
            if not docker("ps", "-aq", "--filter", "id=" + runner, timeout=1):
                return None
        raise AssertionError("Runner measurements unavailable")
    timestamp, cpu, memory, temporary = probe.stdout.split()
    return float(timestamp), int(cpu), int(memory), int(temporary)
