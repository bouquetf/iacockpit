#!/bin/sh
set -eu
printf 'Runner started %s\n' "$1"
cd /tmp/src
export RUNNER_STAGE="$1"
sha256sum -c /opt/controls.sha256

gradle() {
    sha256sum -c /opt/wrapper.sha256
    JAVA_OPTS=--enable-native-access=ALL-UNNAMED sh /opt/bootstrap/gradlew --offline --no-daemon --max-workers=3 --warning-mode=fail \
        --init-script /opt/verify.gradle "$@" :verifyRunnerStage
}

serve() {
    java -jar "$1/quarkus-app/quarkus-run.jar" &
    server=$!
    trap 'kill "$server" 2>/dev/null || true; wait "$server" || true' EXIT
    for attempt in $(seq 1 60); do
        kill -0 "$server"
        if node /opt/contract.mjs ready 2>/dev/null; then
            return
        fi
        sleep 1
    done
    echo "Package did not become ready" >&2
    exit 1
}

case "$1" in
    quick)
        test ! -e .git
        mkdir "$HOME"
        cp -R /opt/cache/. "$HOME/"
        gradle installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules
        npm --prefix web run check
        npm --prefix web run lint
        ;;
    java)
        gradle test
        report=build/test-results/test/TEST-org.jaalon.iacockpit.core.db.FlywayMigrationTest.xml
        grep 'testcase name="testMigrationApplied' "$report"
        grep 'skipped="0" failures="0" errors="0"' "$report"
        ;;
    web)
        # Vitest terminates its forks with SIGTERM before Node can flush V8 coverage.
        preload=$(mktemp /tmp/flush-v8-XXXXXX.cjs)
        cat > "$preload" <<'V8_WORKER'
const { takeCoverage } = require('node:v8')
process.once('SIGTERM', () => {
  takeCoverage()
  process.kill(process.pid, 'SIGTERM')
})
V8_WORKER
        NODE_V8_COVERAGE=/tmp/web-v8 npm --prefix web test -- \
            --execArgv="--require=$preload" \
            --reporter=default --reporter=junit --outputFile.junit=/tmp/web-junit.xml
        ;;
    contract)
        gradle quarkusBuild
        serve build
        node /opt/contract.mjs generate "$2"
        ;;
    build)
        gradle build
        test -s build/quarkus-app/quarkus-run.jar
        ;;
    package)
        test -z "$(find build/quarkus-app ! -type d ! \( -type f -links 1 \) -print -quit)"
        tar -cf /tmp/package.tar -C build quarkus-app
        mkdir /tmp/release
        tar -xf /tmp/package.tar -C /tmp/release
        serve /tmp/release
        node /opt/contract.mjs ui
        sha256sum /tmp/package.tar
        ;;
    *)
        echo "Unknown runner stage" >&2
        exit 64
        ;;
esac
