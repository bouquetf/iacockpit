// The controller substitutes trusted constants before registering each job.
if (params.VERSION != '1' || params.REPOSITORY != '@REPO@' || params.REF != '@REF@' ||
    !(params.SHA ==~ /[0-9a-f]{40}([0-9a-f]{24})?/) || params.SHA ==~ /0+/ ||
    !(params.ATTEMPT ==~ /[0-9a-f]{32}/) ||
    (params.PARENT && (!(params.PARENT ==~ /[0-9a-f]{32}/) || params.PARENT == params.ATTEMPT))) {
    error 'Invalid admission'
}
currentBuild.description = "${params.REPOSITORY} ${params.REF} ${params.SHA} ${params.ATTEMPT} ${params.PARENT}"
timeout(time: @TIMEOUT@, unit: 'SECONDS') {
    node('metadata') {
        echo "Started ${params.ATTEMPT} on ${env.NODE_NAME} at ${System.currentTimeMillis()}"
        if (@HOLD@ > 0) {
            sleep time: @HOLD@, unit: 'SECONDS'
        }
        echo "Accepted ${params.SHA} at ${System.currentTimeMillis()}"
    }
}
