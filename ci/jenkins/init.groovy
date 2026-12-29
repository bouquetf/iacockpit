import groovy.json.JsonSlurperClassic
import org.jenkinsci.plugins.scriptsecurity.sandbox.whitelists.Whitelisted
import org.jenkinsci.plugins.workflow.cps.CpsScript
import org.jenkinsci.plugins.workflow.cps.GlobalVariable
import java.nio.file.Files
import java.nio.file.StandardOpenOption
import groovy.json.JsonSlurper
import hudson.model.*
import hudson.model.queue.CauseOfBlockage
import hudson.model.queue.QueueTaskDispatcher
import hudson.security.*
import hudson.slaves.*
import jenkins.model.Jenkins
import jenkins.util.Timer
import jenkins.security.ApiTokenProperty
import org.jenkinsci.plugins.matrixauth.PermissionEntry
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.job.properties.DisableConcurrentBuildsJobProperty
import org.jenkinsci.plugins.workflow.support.steps.ExecutorStepExecution.PlaceholderTask

// Keep the Pipeline sandbox enabled. Expose one decision about the calling
// build, never a generic file API or a caller-selected job or authorization.
class AdmissionCheck extends GlobalVariable {
    String getName() { 'hostAdmission' }

    Object getValue(CpsScript script) {
        new BuildAuthorization(script.$build())
    }
}

class BuildAuthorization {
    private final Run run

    BuildAuthorization(Run run) { this.run = run }

    @Whitelisted
    boolean approved() {
        return check(true)
    }

    boolean check(boolean claim) {
        try {
            def fields = run.getAction(ParametersAction).parameters.collectEntries { [(it.name): it.value] }
            if (!(fields.ATTEMPT ==~ /[0-9a-f]{32}/)) return false
            def directory = new File('/opt/authorizations')
            def authorization = new File(directory, fields.ATTEMPT)
            if (!authorization.isFile() || authorization.length() > 4096) return false
            def ticket = new JsonSlurperClassic().parseText(authorization.text)
            def now = System.currentTimeMillis()
            if (ticket.parameters != fields || ticket.job != run.parent.fullName ||
                    !(ticket.origin ==~ /[0-9a-f]{64}/) || ticket.origin != new File(directory, 'origin').text ||
                    !(ticket.issued instanceof Number) || ticket.issued > now + 5000 ||
                    now - ticket.issued > 1800000) return false

            // Atomic create prevents simultaneous builds from claiming the same
            // attempt. The same owner can check again after a wait or restart.
            def claims = new File(Jenkins.get().rootDir, 'admission-claims')
            def owner = new File(claims, fields.ATTEMPT)
            if (!claim) return owner.text == run.externalizableId
            claims.mkdirs()
            try {
                Files.writeString(owner.toPath(), run.externalizableId, StandardOpenOption.CREATE_NEW)
            } catch (java.nio.file.FileAlreadyExistsException ignored) {
                if (owner.text != run.externalizableId) return false
            }
            // Run.setDisplayName persists the claim independently of stage descriptions.
            String marker = "Admitted ${fields.ATTEMPT}"
            if (run.displayName != marker) run.setDisplayName(marker)
            return true
        } catch (Exception ignored) {
            return false
        }
    }
}

// Jenkins calls canTake for each available executor, after any wait for a node.
// Only recheck the existing claim here. Never create or transfer one in the queue.
class ExecutorAdmission extends QueueTaskDispatcher {
    static class Refusal extends CauseOfBlockage {
        String getShortDescription() { 'Invalid admission after executor wait' }
    }

    @Override
    CauseOfBlockage canTake(Node node, hudson.model.Queue.BuildableItem item) {
        if (!(item.task instanceof PlaceholderTask)) return null
        def run = item.task.run()
        if (run != null && new BuildAuthorization(run).check(false)) return null

        // Never mutate the queue during scheduling. Cancellation interrupts the
        // waiting node step and releases its branch lock without an allocation.
        def refusal = new Refusal()
        Timer.get().execute({
            def queue = Jenkins.get().queue
            if (queue.getItem(item.id) == null) return
            try {
                run?.execution?.owner?.listener?.logger?.println(refusal.shortDescription)
            } finally {
                queue.cancel(item)
            }
        } as Runnable)
        return refusal
    }
}

def server = Jenkins.get()
server.getExtensionList(QueueTaskDispatcher).add(new ExecutorAdmission())
server.getExtensionList(GlobalVariable).add(new AdmissionCheck())
def realm = server.securityRealm
assert realm instanceof HudsonPrivateSecurityRealm
def matrix = new GlobalMatrixAuthorizationStrategy()
matrix.add(Jenkins.ADMINISTER, PermissionEntry.user('operator'))
[Jenkins.READ, Item.READ, Item.BUILD].each {
    matrix.add(it, PermissionEntry.user('adapter'))
}
server.authorizationStrategy = matrix
server.numExecutors = 0
server.slaveAgentPort = -1
server.save()

def secret = { name, value ->
    def path = new File(server.rootDir, "secrets/${name}")
    path.text = value
}
def password = { UUID.randomUUID().toString() + UUID.randomUUID().toString() }
if (!User.getById('operator', false)) {
    def value = password()
    realm.createAccount('operator', value)
    secret('admin.password', value)
}
if (!User.getById('adapter', false)) {
    def user = realm.createAccount('adapter', password())
    def token = user.getProperty(ApiTokenProperty).generateNewToken('local')
    user.save()
    secret('adapter.token', token.plainValue)
}

def jobs = new JsonSlurper().parse(new File('/opt/jobs.json'))
assert jobs.keySet() == ['iacockpit'] as Set
jobs.each { repo, roles ->
    assert roles.keySet() == ['branches', 'master'] as Set
    roles.each { role, name ->
        if (!(name instanceof String) || !(name ==~ /[a-zA-Z0-9_-]{1,64}/)) {
            throw new IllegalArgumentException('Invalid job name in jobs.json: expected [a-zA-Z0-9_-]{1,64}')
        }
    }
}
def names = jobs.values().collectMany { it.values().toList() }
assert names.unique(false).size() == names.size()
server.getAllItems(WorkflowJob).each { job ->
    if (!names.contains(job.name)) {
        job.makeDisabled(true)
    }
}
def mode = System.getenv('CI_MODE')
assert mode in ['metadata', 'build']
int limit = System.getenv('CI_TIMEOUT').toInteger()
int hold = System.getenv('CI_HOLD').toInteger()
assert limit in 1..1800 && hold in 0..3600
jobs.each { repo, roles ->
    roles.each { role, name ->
        def job = server.getItem(name) ?: server.createProject(WorkflowJob, name)
        def script = new File('/opt/Jenkinsfile').text
            .replace('@REPO@', repo).replace('@ROLE@', role).replace('@JOB@', name)
            .replace('@MODE@', mode)
            .replace('@TIMEOUT@', limit.toString()).replace('@HOLD@', hold.toString())
        job.definition = new CpsFlowDefinition(script, true)
        job.quietPeriod = 0
        job.removeProperty(ParametersDefinitionProperty)
        def fields = ['VERSION', 'REPOSITORY', 'REF', 'SHA', 'ATTEMPT', 'PARENT', 'TARGET_REF', 'TARGET_SHA']
        job.addProperty(new ParametersDefinitionProperty(fields.collect { new StringParameterDefinition(it, '') }))
        job.removeProperty(DisableConcurrentBuildsJobProperty)
        job.makeDisabled(false)
        job.save()
    }
}

(1..2).each { index ->
    String name = "agent${index}"
    if (!server.getNode(name)) {
        def agent = new DumbSlave(name, '/home/jenkins/agent', new JNLPLauncher(true))
        agent.numExecutors = 1
        agent.mode = Node.Mode.EXCLUSIVE
        agent.labelString = 'metadata'
        server.addNode(agent)
    }
    new File("/opt/key${index}/key").text = server.getComputer(name).jnlpMac
}
