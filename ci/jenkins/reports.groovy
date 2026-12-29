import groovy.json.JsonOutput
import groovy.json.JsonSlurper
import groovy.xml.MarkupBuilder
import hudson.model.Action
import hudson.model.Item
import hudson.model.ParametersAction
import hudson.model.TaskListener
import hudson.model.listeners.RunListener
import jenkins.model.TransientActionFactory
import org.jenkinsci.plugins.workflow.job.WorkflowRun
import org.kohsuke.stapler.StaplerRequest2
import org.kohsuke.stapler.StaplerResponse2
import org.kohsuke.stapler.WebMethod

// Keep the small summary with the run. Only archived projections contain test diagnostics.
class CheckSummary {
    static final List STAGES = ['quick', 'java', 'web', 'contract', 'build', 'package']
    static final List COUNTS = ['passed', 'failures', 'errors', 'skipped']
    static final int LIMIT = 512 * 1024

    static File file(run) { new File(run.rootDir, 'checks-v1.json') }

    static Map read(run) {
        File path = file(run)
        if (!path.isFile() || path.length() > LIMIT) return null
        def data = new JsonSlurper().parse(path, 'UTF-8')
        data.version == 1 && data.build == run.number && data.job == run.parent.name ? data : null
    }

    static String artifact(info, step) {
        "${info.attempt}-${info.build}-${step}.json"
    }

    static boolean submitted(run, info, step) {
        try {
            def marker = run.artifactManager.root().child(artifact(info, step + '.started'))
            if (!marker.isFile() || marker.length() > 512) return false
            def data = marker.open().withCloseable { new JsonSlurper().parse(it, 'UTF-8') }
            return data.version == 1 && data.step == step && data.attempt == info.attempt &&
                data.job == info.job && data.build == info.build
        } catch (Exception ignored) {
            return false
        }
    }

    static Map detail(run, info, step) {
        try {
            def piece = run.artifactManager.root().child(artifact(info, step))
            if (!piece.isFile() || piece.length() > LIMIT) return null
            def data = piece.open().withCloseable { new JsonSlurper().parse(it, 'UTF-8') }
            if (data.version != 1 || data.step != step ||
                !['attempt', 'build', 'job', 'ref', 'requestedSha', 'targetSha', 'parent'].every {
                    (data[it] ?: '') == (info[it] ?: '')
                }) return null
            if (data.status == 'REUSED' && (step != 'package' || !info.targetSha ||
                data.testedSha != info.requestedSha)) return null
            return data
        } catch (Exception ignored) {
            return null
        }
    }

    static Map phaseMetrics(steps, String prefix) {
        def rows = steps.findAll { it.step.startsWith('combined-') == (prefix != '') }
        [testedSha: rows.find { it.testedSha }?.testedSha,
         java: rows.find { it.step == prefix + 'java' }?.coverage,
         web: rows.find { it.step == prefix + 'web' }?.coverage,
         staticWarnings: rows.find { it.step == prefix + 'quick' }?.staticWarnings]
    }

    static Map create(run, fields) {
        def metadata = run.description?.startsWith('METADATA ONLY ')
        def result = [version: 1, build: run.number, job: run.parent.name, repository: fields.REPOSITORY,
                      ref: fields.REF,
                      requestedSha: fields.SHA, targetSha: fields.TARGET_SHA, attempt: fields.ATTEMPT,
                      parent: fields.PARENT, metadata: metadata, outcome: run.result.toString(),
                      metrics: [durationMs: run.duration], steps: [], comparable: false]
        if (metadata) return result
        def plan = STAGES + (fields.TARGET_SHA ? STAGES.collect { 'combined-' + it } : [])
        // The controller selects a stage before it submits the request. Only the broker confirms submission.
        def active = result.outcome == 'ABORTED' ? plan.findIndexOf { step ->
            ['agent1', 'agent2'].any { agent ->
                run.description == "027 ${agent} ${result.job} ${result.build} ${result.attempt} ${step} ${fields.SHA}"
            }
        } : -1
        def blocked = null
        boolean reuse = false
        boolean complete = true
        def sums = COUNTS.collectEntries { [(it): 0] }
        int suites = 0
        for (String step : plan) {
            def row = reuse || blocked ? null : detail(run, result, step)
            if (row) {
                for (def suite : row.suites) {
                    suites++
                    COUNTS.each { sums[it] += suite[it] }
                }
                if (row.incomplete || row.status == 'BLOCKED') complete = false
                if (row.status in ['FAIL', 'BLOCKED']) blocked = step
                if (row.status == 'REUSED') reuse = true
                row.remove('suites')
                row.archived = true
            } else {
                String stage = step.replace('combined-', '')
                row = [step: step, command: 'sh /opt/step.sh ' + stage + (stage == 'contract' ? ' [client digest]' : '')]
                if (reuse) {
                    row.status = 'REUSED'
                    row.reason = "fast-forward from ${stage} of ${fields.ATTEMPT}"
                } else if (blocked) {
                    row.status = 'BLOCKED'
                    row.reason = "blocked by ${blocked}"
                } else {
                    complete = false
                    row.status = 'UNKNOWN'
                    row.reason = 'missing, incomplete or foreign report'
                    if (result.outcome == 'ABORTED' && result.steps.size() > active) {
                        row.status = 'BLOCKED'
                        row.reason = 'build aborted before this stage'
                        blocked = step
                    }
                }
            }
            if (result.steps.size() == active && !reuse && row.status in ['UNKNOWN', 'BLOCKED'] &&
                    (!blocked || blocked == step)) {
                boolean confirmed = submitted(run, result, step)
                row.status = confirmed ? 'INTERRUPTED' : 'UNKNOWN'
                row.reason = confirmed ? 'build aborted after command submission' :
                    'build aborted with no confirmation of command submission'
                blocked = step
            }
            result.steps.add(row)
        }
        result.metrics.putAll(phaseMetrics(result.steps, ''))
        if (fields.TARGET_SHA && !reuse) {
            result.metrics.combined = phaseMetrics(result.steps, 'combined-')
        }
        if (suites) {
            result.totals = sums
            result.metrics.failed = sums.failures + sums.errors
        }
        result.comparable = complete && suites > 0 && result.outcome in ['SUCCESS', 'FAILURE']
        result.profile = result.steps.collect { [it.step, it.profile, it.archived == true] }
        if (result.comparable) {
            for (def previous = run.previousBuild; previous != null; previous = previous.previousBuild) {
                def ref = read(previous)
                if (ref?.comparable && result.repository && ref.repository == result.repository &&
                        ref.ref == result.ref && ref.profile == result.profile &&
                        ref.attempt != result.attempt &&
                        ref.metrics.containsKey('combined') == result.metrics.containsKey('combined')) {
                    result.reference = [build: ref.build, sha: ref.requestedSha, metrics: ref.metrics]
                    break
                }
            }
        }
        result
    }
}

class CheckPage {
    static final Map BUILD = [durationMs: 'Build duration (ms)', failed: 'Failed tests including errors']
    static final Map PHASE = [
        java: 'Java coverage (% of probes in loaded production classes)',
        web: 'Web coverage (% of functions in loaded source modules)', staticWarnings: 'Static warnings (quick)']

    static String render(info, Closure details) {
        def buffer = new StringWriter()
        buffer.write('<!doctype html>')
        def html = new MarkupBuilder(buffer)
        html.html(lang: 'en') {
            head {
                meta(charset: 'UTF-8')
                meta(name: 'viewport', content: 'width=device-width, initial-scale=1')
                title("Build checks #${info.build}")
                style('body{font:1rem/1.5 sans-serif;max-width:70rem;margin:auto;padding:1rem;overflow-wrap:anywhere;color:#17233a;background:white}a{color:#154698}a:focus-visible{outline:3px solid #963500}section{border-top:1px solid;padding-block:1rem}')
            }
            body {
                main {
                    a(href: '../', 'Back to build')
                    h1("Build checks #${info.build} - ${info.outcome}")
                    p("${info.repository} - ${info.ref} - requested SHA ${info.requestedSha}")
                    p("Attempt ${info.attempt} - retry of ${info.parent ?: 'none'}")
                    if (info.targetSha) p("Target SHA ${info.targetSha}")
                    if (info.metadata) {
                        p('Metadata only. No tests were executed. No tested SHA or comparable metrics.')
                        p("Build duration (ms) ${info.metrics.durationMs}")
                        return
                    }
                    def tested = info.steps.collect { it.testedSha }.findAll().unique()
                    p("Tested SHA ${tested ? tested.join(', ') : 'unavailable'}")
                    if (info.steps.any { it.incomplete || it.status in ['INTERRUPTED', 'UNKNOWN', 'BLOCKED'] }) {
                        p(role: 'status', 'Incomplete report. Totals include available results only.')
                    }
                    h2('Metrics')
                    if (info.reference) {
                        p("Reference #${info.reference.build} - ${info.reference.sha}")
                    } else {
                        p('No comparable reference for this branch, profile and completed checks.')
                    }
                    def measurements = { labels, metrics, reference ->
                        labels.each { key, label ->
                            def value = metrics[key]
                            def base = reference?.get(key)
                            def delta = value == null || base == null ? 'not comparable' : (value - base).toString()
                            p("${label} = ${value == null ? 'unavailable' : value} (change ${delta})")
                        }
                    }
                    measurements(BUILD, info.metrics, info.reference?.metrics)
                    if (info.metrics.containsKey('testedSha')) {
                        h3("Source phase - tested SHA ${info.metrics.testedSha ?: 'unavailable'}")
                    }
                    measurements(PHASE, info.metrics, info.reference?.metrics)
                    if (info.metrics.combined) {
                        h3("Combined phase - tested SHA ${info.metrics.combined.testedSha ?: 'unavailable'}")
                        measurements(PHASE, info.metrics.combined, info.reference?.metrics?.combined)
                    } else if (info.steps.any { it.status == 'REUSED' }) {
                        p('Combined phase reuses the source measurements (fast-forward).')
                    }
                    h2('Test totals')
                    if (info.totals) {
                        p(CheckSummary.COUNTS.collect { it + ' ' + info.totals[it] }.join(', '))
                    } else {
                        p('No test results available.')
                    }
                    h2('Checks in execution order')
                    ol {
                        info.steps.each { row ->
                            li {
                                a(href: '#' + row.step, "${row.step} - ${row.status}")
                                span(" - ${row.durationMs == null ? 'duration unavailable' : row.durationMs + ' ms'}")
                            }
                        }
                    }
                    info.steps.each { row ->
                        section(id: row.step) {
                            h2("${row.step} - ${row.status}")
                            code(row.command)
                            p(row.reason)
                            if (row.testedSha) p("Tested SHA ${row.testedSha}")
                            if (row.javaVerification) p("Java results checked again (${row.javaVerification}), counted once.")
                            if (row.incomplete) p('Incomplete test report')
                            if (row.archived) {
                                def detail = details(row.step)
                                if (!detail) {
                                    p('Artifact expired or unavailable. Use ci.evidence for retained promotion evidence.')
                                } else {
                                    a(href: '../artifact/' + CheckSummary.artifact(info, row.step), 'Diagnostic JSON')
                                    detail.suites.each { suite ->
                                        h3("${suite.module} / ${suite.name}")
                                        p(CheckSummary.COUNTS.collect { it + ' ' + suite[it] }.join(', ') +
                                            (suite.durationMs == null ? ' - duration unavailable' : " - ${suite.durationMs} ms"))
                                        suite.diagnostics.each { item ->
                                            h4(item.test)
                                            p(item.message)
                                            code(item.trace)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        buffer.toString()
    }
}

class CheckRecorder extends RunListener<WorkflowRun> {
    CheckRecorder() { super(WorkflowRun.class) }

    @Override void onCompleted(WorkflowRun run, TaskListener listener) {
        try {
            def fields = run.getAction(ParametersAction)?.parameters?.collectEntries { [(it.name): it.value] }
            if (!fields || run.displayName != "#${run.number} ${fields.REF} ${fields.SHA} - Admitted ${fields.ATTEMPT}") return
            def summary = CheckSummary.create(run, fields)
            CheckSummary.file(run).setText(JsonOutput.toJson(summary), 'UTF-8')
        } catch (Exception ignored) {
            listener.logger.println('Build checks unavailable. Promotion evidence is unchanged.')
        }
    }
}

class CheckAction implements Action {
    WorkflowRun run
    String getIconFileName() { 'symbol-document' }
    String getDisplayName() { 'Build checks' }
    String getUrlName() { 'build-checks' }

    @WebMethod(name = '')
    void doIndex(StaplerRequest2 request, StaplerResponse2 response) {
        run.parent.checkPermission(Item.READ)
        def info = CheckSummary.read(run)
        if (!info) {
            response.sendError(404)
            return
        }
        response.setContentType('text/html;charset=UTF-8')
        response.setHeader('Cache-Control', 'private, no-store')
        response.setHeader('X-Content-Type-Options', 'nosniff')
        response.setHeader('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        response.writer.write(CheckPage.render(info) { step -> CheckSummary.detail(run, info, step) })
    }
}

class CheckActions extends TransientActionFactory<WorkflowRun> {
    @Override Class<WorkflowRun> type() { WorkflowRun.class }
    @Override Collection<? extends Action> createFor(WorkflowRun run) {
        CheckSummary.file(run).isFile() ? [new CheckAction(run: run)] : []
    }
}

RunListener.all().add(new CheckRecorder())
hudson.ExtensionList.lookup(TransientActionFactory.class).add(new CheckActions())
