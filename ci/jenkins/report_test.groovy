// Run from the repository root with GroovyMain on the Gradle 9.9.4 lib classpath.
def script = new File('ci/jenkins/reports.groovy').getText('UTF-8')
def core = script.substring(0, script.indexOf('import hudson')) +
    script.substring(script.indexOf('// Keep'), script.indexOf('class CheckRecorder'))
new GroovyShell().evaluate(core + '''
def history = [:]
def pieces = [:]
def fields = [REPOSITORY: 'iacockpit', SHA: 'f' * 40, REF: 'refs/heads/main', ATTEMPT: 'a' * 32, PARENT: '', TARGET_SHA: '']
def run = [number: 1, parent: [name: 'main'], description: '027 verified', duration: 100, result: 'SUCCESS',
           artifactManager: [root: { [child: { path ->
               [isFile: { pieces.containsKey(path) }, length: { pieces[path].length() },
                open: { new ByteArrayInputStream(pieces[path].bytes) }]
           }] }]]
CheckSummary.metaClass.static.read = { build -> history[build.number] }
def store = { step, row ->
    def data = [version: 1, build: run.number, job: run.parent.name, ref: fields.REF,
                requestedSha: fields.SHA, targetSha: fields.TARGET_SHA, attempt: fields.ATTEMPT,
                parent: fields.PARENT, step: step, testedSha: fields.SHA, profile: 'stable', status: 'PASS',
                durationMs: 120, reason: 'verified', command: 'check <redacted>', suites: []] + row
    pieces[CheckSummary.artifact(data, step)] = JsonOutput.toJson(data)
}
def populate = {
    CheckSummary.STAGES.each { store(it, [:]) }
    store('java', [coverage: 0, suites: [[module: ':', name: 'test', passed: 3, failures: 0, errors: 0,
        skipped: 0, durationMs: 28, diagnostics: []]]])
}
def summarize = { CheckSummary.create(run, fields) }
def render = { info -> CheckPage.render(info) { step -> CheckSummary.detail(run, info, step) } }
populate()
def first = summarize()
assert first.comparable && !first.reference && first.totals.passed == 3
assert first.metrics.java == 0 && first.metrics.web == null
assert render(first).contains('No comparable reference')
assert render(first).contains('check &lt;redacted&gt;')
history[1] = first
run.previousBuild = [number: 1]
run.number = 2
run.duration = 105
fields.PARENT = fields.ATTEMPT
fields.ATTEMPT = 'b' * 32
populate()
def second = summarize()
assert second.reference.build == 1
fields.REPOSITORY = 'another-repository'
assert !summarize().reference
fields.REPOSITORY = null
assert !summarize().reference
fields.REPOSITORY = 'iacockpit'
assert render(second).contains('(change 5)')
assert render(second).contains('retry of ' + fields.PARENT)
store('quick', [profile: 'changed'])
assert !summarize().reference
fields.REF = 'refs/heads/review'
populate()
assert !summarize().reference
fields.REF = 'refs/heads/main'
populate()
history[2] = second + [profile: ['foreign']]
run.previousBuild = [number: 2, previousBuild: [number: 1]]
run.number = 3
fields.ATTEMPT = 'c' * 32
populate()
assert summarize().reference.build == 1
run.result = 'FAILURE'
store('web', [status: 'FAIL', suites: [[module: 'web', name: 'test', passed: 0, failures: 1,
    errors: 1, skipped: 1, durationMs: 1, diagnostics: [[test: '<script>', message: 'assertion', trace: 'line 2']]]]])
def failed = summarize()
assert failed.metrics.failed == 2 && failed.steps.last().reason == 'blocked by web'
assert !render(failed).contains('<script>') && render(failed).contains('&lt;script&gt;')
pieces.clear()
assert render(failed).contains('Artifact expired') && render(failed).contains('errors 1')
run.result = 'ABORTED'
def active = { step -> run.description = "027 agent1 main ${run.number} ${fields.ATTEMPT} ${step} ${fields.SHA}" }
def started = { step ->
    pieces[CheckSummary.artifact(failed, step + '.started')] = JsonOutput.toJson(
        [version: 1, job: run.parent.name, attempt: fields.ATTEMPT, build: run.number, step: step])
}
active('quick')
store('quick', [:])
def between = summarize()
assert between.steps*.status == ['PASS'] + ['BLOCKED'] * 5
assert between.steps[1].reason == 'build aborted before this stage'
assert between.steps[2].reason == 'blocked by java'
active('java')
assert summarize().steps[1].status == 'UNKNOWN'
assert summarize().steps[1].reason.contains('no confirmation')
store('java', [status: 'BLOCKED', reason: 'runner or admission unavailable', incomplete: true])
def unconfirmed = summarize()
assert unconfirmed.steps*.status == ['PASS', 'UNKNOWN'] + ['BLOCKED'] * 4
assert unconfirmed.steps[1].reason.contains('no confirmation')
assert unconfirmed.steps[2].reason == 'blocked by java'
pieces.remove(CheckSummary.artifact(failed, 'java'))
started('java')
def foreign = CheckSummary.artifact(failed, 'java.started')
pieces[foreign] = pieces[foreign].replace(fields.ATTEMPT, fields.PARENT)
assert summarize().steps[1].status == 'UNKNOWN'
started('java')
def during = summarize()
assert during.steps*.status == ['PASS', 'INTERRUPTED'] + ['BLOCKED'] * 4
assert during.steps[1].reason == 'build aborted after command submission'
assert during.steps[2].reason == 'blocked by java'
store('java', [status: 'BLOCKED', reason: 'runner or admission unavailable', incomplete: true,
               suites: [first.totals + [module: ':', name: 'test', diagnostics: []]]])
def late = summarize()
assert late.steps*.status == during.steps*.status && late.steps[1].reason == during.steps[1].reason
assert late.totals.passed == 3 && late.steps[1].archived && !late.comparable
assert render(late).contains('retry of ' + fields.PARENT)
run.result = 'FAILURE'
def refused = summarize()
assert refused.steps[1].status == 'BLOCKED' && refused.steps[1].reason == 'runner or admission unavailable'
assert refused.steps[2].reason == 'blocked by java'
run.result = 'ABORTED'
pieces.clear()
store('quick', [:])
store('java', [status: 'BLOCKED', reason: 'runner or admission unavailable'])
assert summarize().steps[1].status == 'UNKNOWN'
assert summarize().steps[1].archived
active('quick')
assert summarize().steps[1].status == 'BLOCKED'
active('web')
populate()
started('web')
pieces.remove(CheckSummary.artifact(failed, 'web'))
def aborted = summarize()
assert aborted.steps[2].status == 'INTERRUPTED' && aborted.totals.passed == 3 && !aborted.reference
run.description = '027 verified'
run.result = 'SUCCESS'
fields.TARGET_SHA = 'e' * 40
populate()
store('package', [status: 'REUSED'])
def reused = summarize()
assert reused.steps.size() == 12 && reused.steps.last().reason.contains('fast-forward from package')
assert reused.totals.passed == 3 && reused.metrics.java == 0
assert render(reused).contains('Combined phase reuses the source measurements')
def key = CheckSummary.artifact(reused, 'java')
pieces[key] = pieces[key].replace(fields.ATTEMPT, 'd' * 32)
assert !summarize().totals && !summarize().comparable
run.description = 'METADATA ONLY main'
assert render(summarize()).contains('No tests were executed')
run.description = '027 verified'
run.result = 'FAILURE'
populate()
store('quick', [staticWarnings: 7])
store('web', [status: 'FAIL'])
def partial = summarize()
assert partial.metrics.java == 0 && partial.metrics.staticWarnings == 7
assert render(partial).contains('Source phase')
assert render(partial).contains('Static warnings (quick) = 7')
assert render(partial).contains('Combined phase')
assert render(partial).contains('Static warnings (quick) = unavailable')

run.result = 'SUCCESS'
store('web', [coverage: 42])
CheckSummary.STAGES.each { store('combined-' + it, [testedSha: '1' * 40]) }
store('combined-java', [coverage: 83, testedSha: '1' * 40])
def combined = summarize()
assert combined.metrics.java == 0 && combined.metrics.combined.java == 83
assert render(combined).contains('Combined phase - tested SHA ' + '1' * 40)
history[3] = combined
run.previousBuild = [number: 3]
run.number = 4
fields.ATTEMPT = 'd' * 32
populate()
store('java', [coverage: 9, suites: [first.totals + [module: ':', name: 'test', diagnostics: []]]])
CheckSummary.STAGES.each { store('combined-' + it, [testedSha: '2' * 40]) }
store('combined-java', [coverage: 80, testedSha: '2' * 40])
store('combined-web', [coverage: 72, testedSha: '2' * 40])
def comparison = render(summarize())
assert comparison.contains('= 9 (change 9)')
assert comparison.contains('= 80 (change -3)')
assert comparison.contains('= 72 (change not comparable)')
history[3] = combined + [metrics: combined.metrics.combined]
assert !summarize().reference
history[3] = combined
store('combined-java', [profile: 'changed'])
assert !summarize().reference
println 'Jenkins report model and HTML assertions passed'
''')

// Exercise the real pipeline finally block with a delayed or missing broker projection.
def pipeline = new File('ci/jenkins/Jenkinsfile').getText('UTF-8')
    .replace('@TIMEOUT@', '1800').replace('@HOLD@', '0')
def attempt = 'a' * 32
def expected = attempt + '-42-quick.json'
def marker = attempt + '-42-quick.started.json'
def exercise = { availableAfter, submitted = false ->
    int waits = 0
    boolean transferred = false
    def archived = []
    def interrupted = new InterruptedException('cancelled')
    def binding = new Binding([
        params: [VERSION: '1', REPOSITORY: '@REPO@', REF: 'refs/heads/topic', SHA: 'a' * 40, ATTEMPT: attempt],
        env: [BUILD_NUMBER: '42', JOB_NAME: '@JOB@', NODE_NAME: 'agent1'], currentBuild: [:],
        hostAdmission: [approved: { true }, reportLink: { step -> "Build checks - $step" }],
        stage: { name, body -> body() }, lock: { options, body -> body() },
        timeout: { options, body -> body() }, node: { label, body -> body() },
        withEnv: { variables, body -> body() }, catchError: { options, body -> body() },
        echo: { message -> }, sh: { command ->
            if (command instanceof Map && command.returnStdout) throw interrupted
            assert command.contains('mv -f "$source" "$file"')
            transferred = waits >= availableAfter
        },
        sleep: { options ->
            assert options == [time: 1, unit: 'SECONDS']
            waits++
            assert waits <= 30
        },
        fileExists: { file -> file.toString() == expected ? transferred : submitted && file.toString() == marker },
        archive: { options -> archived << options.includes.toString() }
    ])
    try {
        new GroovyShell(binding).evaluate(pipeline)
        assert false
    } catch (InterruptedException error) {
        assert error.is(interrupted)
    }
    [waits, archived]
}
assert exercise(0) == [0, [expected]]
assert exercise(3) == [3, [expected]]
assert exercise(30) == [30, [expected]]
assert exercise(31) == [30, []]
assert exercise(3, true) == [3, [expected, marker]]
assert exercise(31, true) == [30, [marker]]
println 'Interrupted pipeline collection assertions passed'
