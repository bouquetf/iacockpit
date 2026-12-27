import groovy.json.JsonSlurper
import hudson.model.*
import hudson.security.*
import hudson.slaves.*
import jenkins.model.Jenkins
import jenkins.security.ApiTokenProperty
import org.jenkinsci.plugins.matrixauth.PermissionEntry
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.job.properties.DisableConcurrentBuildsJobProperty

def server = Jenkins.get()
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
jobs.each { repo, refs ->
    assert repo ==~ /[a-zA-Z0-9_-]+/
    refs.each { ref, name ->
        assert ref ==~ /refs\/heads\/[a-zA-Z0-9_][a-zA-Z0-9_.\/-]*/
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
jobs.each { repo, refs ->
    refs.each { ref, name ->
        def job = server.getItem(name) ?: server.createProject(WorkflowJob, name)
        def script = new File('/opt/Jenkinsfile').text
            .replace('@REPO@', repo).replace('@REF@', ref)
            .replace('@MODE@', mode)
            .replace('@TIMEOUT@', limit.toString()).replace('@HOLD@', hold.toString())
        job.definition = new CpsFlowDefinition(script, true)
        job.quietPeriod = 0
        job.removeProperty(ParametersDefinitionProperty)
        def fields = ['VERSION', 'REPOSITORY', 'REF', 'SHA', 'ATTEMPT', 'PARENT', 'TARGET_REF', 'TARGET_SHA']
        job.addProperty(new ParametersDefinitionProperty(fields.collect { new StringParameterDefinition(it, '') }))
        if (!job.getProperty(DisableConcurrentBuildsJobProperty)) {
            job.addProperty(new DisableConcurrentBuildsJobProperty())
        }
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
