# Run python -B tools/verify_project_profiles.py after review from the project root.
# All services and fixtures belong to a unique disposable Compose project.
from ipaddress import IPv4Network
import os
import shutil
import subprocess
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory


def catalog(directory: Path, project_id: str) -> list[str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Fixture", GIT_AUTHOR_EMAIL="fixture@example.invalid",
               GIT_COMMITTER_NAME="Fixture", GIT_COMMITTER_EMAIL="fixture@example.invalid")

    def git(*args: str, data: str = "") -> str:
        return subprocess.run(["git", *args], cwd=directory, env=env, input=data,
                              capture_output=True, text=True, timeout=10, check=True).stdout.strip()

    git("init", "--bare", "--quiet")
    sample = Path("src/test/resources/profile.yaml").read_text(encoding="utf-8")
    revisions = []
    for manifest in (sample, sample.replace("required", "advisory"), sample + f"\nprojectId: {project_id}\n",
                     "name: canary-private\n", sample.replace("local-chat", "remote")):
        blob = git("hash-object", "-w", "--stdin", data=manifest)
        # A text-mode newline would append a carriage return to the filename on Windows.
        tree = git("mktree", "-z", data=f"100644 blob {blob}\tprofile.yaml\0")
        parent = ["-p", revisions[-1]] if revisions else []
        revisions.append(git("commit-tree", tree, *parent, "-m", "Synthetic profile"))
        if git("rev-parse", "--verify", f"{revisions[-1]}:profile.yaml") != blob:
            raise RuntimeError("The synthetic revision does not resolve the expected profile")
    return revisions


def verify(directory: Path) -> None:
    subnet = os.environ.get("IACOCKPIT_PROFILE_TEST_SUBNET")
    network = IPv4Network(subnet) if subnet else None
    name = "iac-profile-" + uuid.uuid4().hex[:12]
    project_id = str(uuid.uuid4())
    foreign_id = str(uuid.uuid4())
    revisions = catalog(directory, project_id)
    reports = Path("build/validation") / name
    reports.mkdir(parents=True)
    shutil.copyfile("Dockerfile", reports / "Dockerfile")
    runner = reports / "runner.yaml"
    runner.write_text('services:\n  app:\n    environment:\n'
                      '      IACOCKPIT_CHAT_DOCKER: "false"\n'
                      '      IACOCKPIT_CHAT_PORT: "12434"\n', encoding="utf-8")
    extra = ["-f", str(runner)]
    if network:
        override = reports / "network.yaml"
        override.write_text(f"networks:\n  default:\n    ipam:\n      config:\n        - subnet: {network}\n",
                            encoding="utf-8")
        extra.extend(["-f", str(override)])
    baseline = reports / "baseline.yaml"
    baseline.write_text('services:\n  app:\n    environment:\n'
                        '      QUARKUS_FLYWAY_BASELINE_ON_MIGRATE: "true"\n'
                        '      QUARKUS_FLYWAY_BASELINE_VERSION: "1.4.0"\n', encoding="utf-8")
    fresh = reports / "fresh.yaml"
    fresh.write_text("services:\n  app:\n    environment:\n"
                     "      QUARKUS_DATASOURCE_JDBC_URL: jdbc:postgresql://db:5432/profiles_fresh\n", encoding="utf-8")
    env = dict(os.environ, UI_REPORT_DIR="./" + reports.as_posix(), IACOCKPIT_CHAT_ENABLED="true",
               IACOCKPIT_PROFILES_SOURCE=directory.as_posix(), IACOCKPIT_PROFILES_REVISIONS=",".join(revisions))

    def compose(*args: str, sql: str | None = None, logs: bool = False) -> str:
        result = subprocess.run(["docker", "compose", "-p", name, "-f", "compose.yaml",
                                 "-f", "compose.ui.yaml", *extra, *args], env=env, input=sql,
                                stdout=subprocess.PIPE if sql or logs else None,
                                stderr=subprocess.STDOUT if logs else None,
                                text=True, encoding="utf-8", check=True, timeout=900)
        return (result.stdout or "").strip()

    def check_logs() -> None:
        output = compose("logs", "--no-color", "app", "db", logs=True)
        if "canary-private" in output or "Listening on:" not in output:
            raise RuntimeError("Service logs contain private data or application logs are missing")
        print("Verified service logs without private data")

    def query(sql: str, database: str = "iacockpit") -> str:
        return compose("exec", "-T", "db", "psql", "-U", "iacockpit", "-d", database,
                       "-Atq", "-v", "ON_ERROR_STOP=1", sql=sql)

    def verify_history(database: str, expected: str) -> None:
        history = query("select version from flyway_schema_history where success order by installed_rank;", database)
        if history != expected:
            raise RuntimeError(f"Unexpected Flyway history for {database}: {history}")
        print(f"Verified migrations for {database}: {history.splitlines()}")

    def browser(phase: str) -> None:
        try:
            compose("run", "--rm", "--no-deps", "-T", "browser", "node",
                    "tests/e2e/profile-restart.mjs", phase, project_id, foreign_id, *revisions)
        finally:
            check_logs()

    up = ("up", "-d", "--wait", "--wait-timeout", "120")
    try:
        compose("build", "app", "browser")
        compose(*up, "db")
        migrations = Path("src/main/resources/db/migration")
        for minor in range(5):
            script, = migrations.glob(f"V1.{minor}.0__*.sql")
            query(script.read_text(encoding="utf-8"))
        if query("select count(*) from information_schema.columns where table_name='projects' and column_name='profile';") != "0":
            raise RuntimeError("The baseline already has the profile column")
        query("insert into projects(id, name, status, owner_id) "
              f"values ('{project_id}', 'Historical', 'ACTIVE', 'local-admin'), "
              f"('{foreign_id}', 'Private', 'ACTIVE', 'other');")
        compose("-f", str(baseline), *up, "app")
        verify_history("iacockpit", "1.4.0\n1.5.0")
        browser("write")
        env["IACOCKPIT_PROFILES_REVISIONS"] = ""
        compose(*up, "--force-recreate", "--no-deps", "app")
        browser("read")
        query("create database profiles_fresh;")
        compose("-f", str(fresh), *up, "--force-recreate", "--no-deps", "app")
        verify_history("profiles_fresh", "1.0.0\n1.1.0\n1.2.0\n1.3.0\n1.4.0\n1.5.0")
        check_logs()
    finally:
        compose("down", "--volumes", "--rmi", "local")


if __name__ == "__main__":
    with TemporaryDirectory() as temporary:
        verify(Path(temporary).resolve())
