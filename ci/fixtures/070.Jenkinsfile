// The controller substitutes trusted constants before registering each job.
stage('Admission') {
    if (params.VERSION != '1' || params.REPOSITORY != '@REPO@' || env.JOB_NAME != '@JOB@' ||
        !(params.REF ==~ /refs\/heads\/[A-Za-z0-9_][A-Za-z0-9_.\/-]*/) ||
        (params.REF == 'refs/heads/master') != ('@ROLE@' == 'master') ||
        ('@ROLE@' == 'master' && params.TARGET_REF) ||
        !(params.SHA ==~ /[0-9a-f]{40}([0-9a-f]{24})?/) || params.SHA ==~ /0+/ ||
        (params.TARGET_REF ? (!(params.TARGET_REF ==~ /refs\/heads\/(?!.*\.\.)(?!.*\.lock(?:\/|$))(?!.*\.$)[A-Za-z0-9_][A-Za-z0-9_.-]*(?:\/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*/) ||
            params.TARGET_REF == params.REF || !(params.TARGET_SHA ==~ /[0-9a-f]{40}([0-9a-f]{24})?/) ||
            params.TARGET_SHA ==~ /0+/ || params.TARGET_SHA.size() != params.SHA.size()) : params.TARGET_SHA) ||
        !(params.ATTEMPT ==~ /[0-9a-f]{32}/) ||
        (params.PARENT && (!(params.PARENT ==~ /[0-9a-f]{32}/) || params.PARENT == params.ATTEMPT)) ||
        !hostAdmission.approved()) {
        error 'Invalid admission'
    }
    currentBuild.description = "${params.REPOSITORY} ${params.REF} ${params.SHA} ${params.ATTEMPT} ${params.PARENT}"
}
lock(resource: "ci-${params.REPOSITORY}-${params.REF}") {
    if (!hostAdmission.approved()) {
        error 'Invalid admission after branch reservation'
    }
    echo "Reserved ${params.ATTEMPT} at ${System.currentTimeMillis()}"
    try {
        timeout(time: @TIMEOUT@, unit: 'SECONDS') {
            node('metadata') {
                echo "Started ${params.ATTEMPT} on ${env.NODE_NAME} at ${System.currentTimeMillis()}"
                if (@HOLD@ > 0) {
                    sleep time: @HOLD@, unit: 'SECONDS'
                }
                if ('@MODE@' == 'metadata') {
                    currentBuild.description = "METADATA ONLY ${currentBuild.description}"
                    echo "Accepted ${params.SHA} at ${System.currentTimeMillis()}"
                } else {
                    def stepsToRun = ['quick', 'java', 'web', 'contract', 'build', 'package']
                    if (params.TARGET_SHA) {
                        stepsToRun += ['combined-quick', 'combined-java', 'combined-web', 'combined-contract',
                                       'combined-build', 'combined-package']
                    }
                    def receipt = ''
                    for (stepName in stepsToRun) {
                        def outcome
                        stage(stepName) {
                            echo "Running ${stepName}"
                            def key = "027 ${env.NODE_NAME} ${env.JOB_NAME} ${env.BUILD_NUMBER} ${params.ATTEMPT} ${stepName}"
                            currentBuild.description = "${key} ${params.SHA}"
                            withEnv(["REQUEST=${key}", "STEP=${stepName}"]) {
                                outcome = sh(returnStdout: true, script: '''#!/bin/sh
set -eu
cd /home/jenkins/mail
for i in $(seq 1 30); do
    test ! -w inbox || break
    sleep 1
done
cd inbox
printf '%s %s\\n' "$REQUEST" "$(date +%s)" > pending
mv -f pending request
trap 'rm -f request' EXIT
while :; do
    if test -f reply; then
        read -r identity response < reply
        if test "$identity" = "$ATTEMPT-$BUILD_NUMBER-$STEP"; then
            printf '%s\\n' "$response"
            exit 0
        fi
    fi
    sleep 1
done
''').trim()
                            }
                            def fields = parseReply(outcome, stepName)
                            outcome = fields[0]
                            echo "${stepName} ${outcome} ${fields[1]}ms"
                            if (fields[3] != '-') {
                                error "Unverified stage: ${stepName} - ${fields[3].replace('-', ' ')}"
                            }
                            if (fields[2] != '-') {
                                def terminal = stepName == 'combined-package' ||
                                    (stepName == 'package' && (!params.TARGET_SHA || outcome == 'REUSED'))
                                if (receipt || !terminal) {
                                    error 'Unexpected qualification receipt'
                                }
                                def identity = "${params.ATTEMPT}-${env.BUILD_NUMBER}-${stepName}"
                                withEnv(["EXPECTED_RECEIPT=${identity} ${outcome} ${fields[2]}"]) {
                                    if (sh(returnStatus: true, script: '''#!/bin/sh
printf '%s\\n' "$EXPECTED_RECEIPT" | cmp -s - /run/iacockpit-receipt
''') != 0) {
                                        error 'Invalid qualification receipt'
                                    }
                                }
                                receipt = fields[2]
                            }
                        }
                        if (outcome == 'REUSED') {
                            break
                        }
                    }
                    stage('Verify evidence') {
                        if (!receipt) {
                            error 'Missing qualification receipt'
                        }
                        if (receipt == 'build-only') {
                            currentBuild.description =
                                "027 BUILD ONLY ${params.SHA} ${params.ATTEMPT} ${params.TARGET_SHA}".trim()
                        } else {
                            currentBuild.description = "027 qualified ${params.ATTEMPT} ${receipt}"
                        }
                    }
                    echo "Completed ${params.ATTEMPT} at ${System.currentTimeMillis()}"
                }
            }
        }
    } finally {
        echo "Exited ${params.ATTEMPT} at ${System.currentTimeMillis()}"
    }
}

// Only validated fields may appear in the console or the qualification receipt.
def parseReply(String response, String stepName) {
    if (!(response ==~ /(PASS|REUSED|FAIL|BLOCKED) [0-9]+ (-|build-only|[0-9a-f]{64}) [a-z-]+/)) {
        error 'Invalid stage reply'
    }
    def fields = response.split(' ')
    def status = fields[0]
    def reason = fields[3]
    if (status == 'PASS' || status == 'REUSED') {
        if (reason != '-' || (status == 'REUSED' && !(stepName == 'package' && params.TARGET_SHA))) {
            error 'Invalid stage reply'
        }
    } else {
        def blocked = reason == 'runner-or-admission-unavailable' || reason == 'cleanup-failed' ||
            (reason == 'merge-conflict' && stepName == 'combined-quick')
        if (fields[2] != '-' || !(status == 'FAIL' ? reason == 'check-failed' : blocked)) {
            error 'Invalid stage reply'
        }
    }
    return fields
}
