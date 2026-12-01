
pipeline {                                                        // Defines the Jenkins Declarative Pipeline.

    agent any                                                     // Runs the pipeline on any available Jenkins agent.

    options {                                                      // Defines pipeline-wide execution options.
        timestamps()                                               // Adds timestamps to console output.
        disableConcurrentBuilds()                                  // Prevents two deployments from running simultaneously.
        skipDefaultCheckout(true)                                  // Disables automatic checkout; we checkout explicitly.
    }                                                              // Ends pipeline options.

    stages {                                                       // Starts the pipeline stages.

        // =========================================================
        // STAGE 1: VALIDATE CONFIGURATION
        // =========================================================

        stage('Validate Configuration') {                          // Checks required Jenkins configuration.

            steps {                                                // Starts executable pipeline steps.

                script {                                           // Allows Groovy logic inside Declarative Pipeline.

                    def requiredVariables = [                      // Lists required Jenkins environment variables.
                        'DOCKERHUB_IMAGE_REPO',                    // Docker Hub image repository.
                        'AWX_URL',                                 // AWX server URL.
                        'AWX_JOB_TEMPLATE_ID',                     // AWX job template ID.
                        'K8S_NAMESPACE',                           // Kubernetes namespace.
                        'K8S_DEPLOYMENT_NAME',                     // Kubernetes Deployment name.
                        'K8S_CONTAINER_NAME',                      // Container name inside Deployment.
                        'AWX_TIMEOUT_MINUTES',                     // Maximum AWX execution time.
                        'AWX_POLL_SECONDS'                         // Interval between AWX status checks.
                    ]                                              // Ends required variable list.

                    def missingVariables = requiredVariables.findAll { // Finds variables without configured values.
                        !env."${it}"?.trim()                       // Checks whether each environment variable is empty.
                    }                                              // Ends missing variable check.

                    if (missingVariables) {                        // Checks whether any required values are missing.
                        error("Missing Jenkins Global Environment Variables: ${missingVariables.join(', ')}") // Stops pipeline with details.
                    }                                              // Ends missing variable validation.

                    if (!(env.AWX_JOB_TEMPLATE_ID ==~ '[0-9]+')) { // Checks that AWX template ID contains digits only.
                        error('AWX_JOB_TEMPLATE_ID must be numeric.') // Stops if template ID is invalid.
                    }                                              // Ends template ID validation.

                    if (!(env.AWX_TIMEOUT_MINUTES ==~ '[0-9]+') || // Checks that timeout contains digits only.
                        env.AWX_TIMEOUT_MINUTES.toInteger() <= 0) { // Checks that timeout is greater than zero.
                        error('AWX_TIMEOUT_MINUTES must be a positive integer.') // Stops if timeout is invalid.
                    }                                              // Ends timeout validation.

                    if (!(env.AWX_POLL_SECONDS ==~ '[0-9]+') ||    // Checks that polling interval contains digits only.
                        env.AWX_POLL_SECONDS.toInteger() <= 0) {   // Checks that polling interval is greater than zero.
                        error('AWX_POLL_SECONDS must be a positive integer.') // Stops if polling interval is invalid.
                    }                                              // Ends polling interval validation.

                    if (!(env.DOCKERHUB_IMAGE_REPO ==~ '[A-Za-z0-9._/-]+')) { // Validates Docker Hub repository characters.
                        error('Invalid Docker Hub image repository.') // Stops if repository name is invalid.
                    }                                              // Ends image repository validation.

                    if (!(env.AWX_URL.startsWith('http://') ||     // Checks whether AWX URL uses HTTP.
                          env.AWX_URL.startsWith('https://'))) {   // Also accepts HTTPS.
                        error('AWX_URL must start with http:// or https://') // Stops if URL format is invalid.
                    }                                              // Ends AWX URL validation.

                    env.AWX_BASE_URL = env.AWX_URL.replaceAll('/+$', '') // Removes trailing slashes from AWX URL.

                    echo 'Configuration validation successful.'   // Reports successful validation.

                }                                                  // Ends Groovy script block.

            }                                                      // Ends pipeline steps.

        }                                                          // Ends Validate Configuration stage.

        // =========================================================
        // STAGE 2: CHECKOUT RELEASE BRANCH
        // =========================================================

        stage('Checkout Release Branch') {                         // Retrieves approved release source code.

            steps {                                                // Starts executable steps.

                checkout scm                                       // Checks out the branch configured in Jenkins SCM.

                sh '''                                             // Executes Linux shell commands.

                    set -eu                                         # Stops on command errors and undefined variables.

                    echo "Checking out release branch source..."   # Displays checkout information.

                    git status --short                              # Displays working-tree changes.

                    git log -1 --oneline                            # Displays the latest checked-out commit.

                '''                                                // Ends shell commands.

                script {                                           // Starts Groovy logic.

                    env.SOURCE_COMMIT = sh(                        // Stores the full Git commit SHA.
                        script: 'git rev-parse HEAD',              // Reads the current checked-out commit.
                        returnStdout: true                         // Returns command output to Groovy.
                    ).trim()                                       // Removes whitespace from the SHA.

                    env.IMAGE_TAG = sh(                            // Generates a Docker image tag.
                        script: 'git rev-parse --short=12 HEAD',   // Uses the first 12 characters of the commit.
                        returnStdout: true                         // Returns the short SHA.
                    ).trim()                                       // Removes whitespace.

                    env.FULL_IMAGE = "${env.DOCKERHUB_IMAGE_REPO}:${env.IMAGE_TAG}" // Builds complete image name and tag.

                    env.RELEASE_REQUEST_ID = "JENKINS-${env.BUILD_NUMBER}" // Creates a unique release request ID.

                    echo "Release branch: release"                 // Displays the deployment branch.

                    echo "Source commit: ${env.SOURCE_COMMIT}"     // Displays the complete source commit.

                    echo "Release ID: ${env.RELEASE_REQUEST_ID}"    // Displays the release request ID.

                    echo "Docker image: ${env.FULL_IMAGE}"         // Displays the expected Docker image.

                }                                                  // Ends Groovy script block.

            }                                                      // Ends pipeline steps.

        }                                                          // Ends Checkout Release Branch stage.

        // =========================================================
        // STAGE 3: VALIDATE JENKINS AGENT
        // =========================================================

        stage('Validate Jenkins Agent') {                          // Checks required tools on Jenkins agent.

            steps {                                                // Starts executable steps.

                sh '''                                             // Executes shell commands.

                    set -eu                                         # Stops on errors and undefined variables.

                    command -v git                                  # Verifies Git is installed.

                    command -v curl                                 # Verifies curl is installed.

                    echo "Jenkins agent validation successful."    # Reports successful validation.

                    echo "Docker is not required on Jenkins."      # Image building happens through AWX on VM1.

                    echo "Python is not required on Jenkins."      # JSON extraction uses standard shell utilities.

                '''                                                // Ends shell commands.

            }                                                      // Ends pipeline steps.

        }                                                          // Ends Validate Jenkins Agent stage.

        // =========================================================
        // STAGE 4: LAUNCH AWX DEPLOYMENT
        // =========================================================

        stage('Launch AWX Deployment') {                           // Starts the AWX deployment workflow.

            steps {                                                // Starts executable steps.

                withCredentials([                                 // Retrieves the AWX API token securely.

                    string(                                        // Defines a Jenkins Secret Text credential.

                        credentialsId: 'awx-api-token',            // Uses the existing Jenkins credential ID.

                        variable: 'AWX_TOKEN'                      // Exposes the secret as an environment variable.

                    )                                              // Ends credential definition.

                ]) {                                               // Begins secure credential scope.

                    script {                                       // Prepares the AWX request payload.

                        def launchPayload = [                     // Creates the JSON payload for AWX.

                            extra_vars: [                          // Passes variables to the Ansible playbook.

                                image_repo: env.DOCKERHUB_IMAGE_REPO, // Docker Hub image repository.

                                image_tag: env.IMAGE_TAG,           // Image tag based on Git commit.

                                source_commit: env.SOURCE_COMMIT,   // Exact approved Git commit.

                                namespace: env.K8S_NAMESPACE,       // Kubernetes namespace.

                                deployment_name: env.K8S_DEPLOYMENT_NAME, // Kubernetes Deployment.

                                container_name: env.K8S_CONTAINER_NAME, // Kubernetes container.

                                release_ref: 'release',            // Identifies the release branch.

                                release_request_id: env.RELEASE_REQUEST_ID // Identifies this deployment request.

                            ]                                      // Ends AWX extra variables.

                        ]                                          // Ends launch payload.

                        writeFile(                                 // Writes the request payload to a workspace file.

                            file: 'awx-launch-payload.json',       // JSON payload filename.

                            text: groovy.json.JsonOutput.toJson(launchPayload) // Converts payload to JSON text.

                        )                                          // Ends writeFile.

                    }                                              // Ends payload preparation.

                    sh '''                                         // Sends the AWX API launch request.

                        set -eu                                     # Stops on shell errors and undefined variables.

                        set +x                                      # Prevents shell tracing of sensitive values.

                        curl --fail --silent --show-error \\        # Calls AWX and fails on HTTP errors.

                            --connect-timeout 15 \\                # Limits connection establishment to 15 seconds.

                            --max-time 60 \\                       # Limits the API request to 60 seconds.

                            --request POST \\                      # Uses HTTP POST to launch the job.

                            "$AWX_BASE_URL/api/v2/job_templates/$AWX_JOB_TEMPLATE_ID/launch/" \\ # AWX launch API endpoint.

                            --header "Authorization: Bearer $AWX_TOKEN" \\ # Sends the AWX API token.

                            --header "Content-Type: application/json" \\ # Identifies the request as JSON.

                            --data-binary @awx-launch-payload.json \\ # Sends the generated JSON payload.

                            --output awx-launch-response.json      # Saves AWX launch response.

                        echo "AWX launch request submitted."      # Reports that the API request completed.

                    '''                                            // Ends AWX launch shell command.

                    script {                                       // Extracts the AWX job ID without a JSON parser.

                        env.AWX_JOB_ID = sh(                       // Stores the returned AWX job ID.

                            script: '''                            // Starts the extraction shell command.

                                set -eu                             # Stops if shell commands fail.

                                grep -oE '"id"[[:space:]]*:[[:space:]]*[0-9]+' awx-launch-response.json | head -n 1 | sed -E 's/.*:[[:space:]]*//' // Finds the first numeric AWX job ID.

                            ''',                                   // Ends extraction shell command.

                            returnStdout: true                     // Returns the extracted ID to Groovy.

                        ).trim()                                   // Removes whitespace.

                        if (!(env.AWX_JOB_ID ==~ '[0-9]+')) {      // Validates the extracted job ID.

                            error('AWX response did not contain a valid job ID.') // Stops if no valid ID exists.

                        }                                          // Ends job ID validation.

                        echo "AWX Job started: ${env.AWX_JOB_ID}"  // Displays the AWX job ID.

                        // =================================================
                        // WAIT FOR AWX JOB COMPLETION
                        // =================================================

                        timeout(                                   // Limits how long Jenkins waits for AWX.

                            time: env.AWX_TIMEOUT_MINUTES.toInteger(), // Uses configured timeout.

                            unit: 'MINUTES'                        // Defines timeout units.

                        ) {                                        // Starts timeout block.

                            waitUntil {                            // Repeats until AWX reports completion.

                                script {                           // Allows Groovy statements inside waitUntil.

                                    sh '''                         // Requests the latest AWX job status.

                                        set -eu                     # Stops on shell errors.

                                        set +x                      # Prevents shell tracing.

                                        curl --fail --silent --show-error \\ # Calls the AWX job status API.

                                            --connect-timeout 15 \\ # Limits connection establishment to 15 seconds.

                                            --max-time 60 \\        # Limits the API request to 60 seconds.

                                            "$AWX_BASE_URL/api/v2/jobs/$AWX_JOB_ID/" \\ # AWX job details endpoint.

                                            --header "Authorization: Bearer $AWX_TOKEN" \\ # Sends the API token.

                                            --header "Content-Type: application/json" \\ # Specifies JSON response format.

                                            --output awx-job-status.json # Saves the status response.

                                    '''                            // Ends status request.

                                    env.AWX_JOB_STATUS = sh(       // Extracts the AWX job status.

                                        script: '''                // Starts status extraction command.

                                            set -eu                 # Stops on shell errors.

                                            grep -oE '"status"[[:space:]]*:[[:space:]]*"[^"]+"' awx-job-status.json | head -n 1 | sed -E 's/.*:[[:space:]]*"([^"]+)".*/\\1/' // Extracts status text.

                                        ''',                       // Ends status extraction command.

                                        returnStdout: true         // Returns status to Groovy.

                                    ).trim()                       // Removes whitespace.

                                    if (!env.AWX_JOB_STATUS) {     // Checks whether status extraction returned a value.

                                        error('AWX response did not contain a job status.') // Stops if status is missing.

                                    }                              // Ends status validation.

                                    echo "AWX Job status: ${env.AWX_JOB_STATUS}" // Displays current AWX status.

                                    if (env.AWX_JOB_STATUS == 'successful') { // Checks whether AWX completed successfully.

                                        echo 'AWX deployment completed successfully.' // Reports successful deployment.

                                        return true                // Stops waitUntil polling.

                                    }                              // Ends success condition.

                                    if (env.AWX_JOB_STATUS in [    // Checks for terminal failure states.

                                        'failed',                  // AWX job failed.

                                        'error',                   // AWX job encountered an error.

                                        'canceled'                 // AWX job was canceled.

                                    ]) {                           // Ends failure status list.

                                        error(                     // Fails the Jenkins pipeline.

                                            "AWX deployment failed. Job ID: ${env.AWX_JOB_ID}, Status: ${env.AWX_JOB_STATUS}" // Reports failure details.

                                        )                          // Ends error.

                                    }                              // Ends failure condition.

                                    sleep(                         // Waits before checking AWX again.

                                        time: env.AWX_POLL_SECONDS.toInteger(), // Uses configured polling interval.

                                        unit: 'SECONDS'            // Defines sleep units.

                                    )                              // Ends sleep.

                                    return false                   // Continues waitUntil polling.

                                }                                  // Ends polling script block.

                            }                                      // Ends waitUntil.

                        }                                          // Ends timeout.

                    }                                              // Ends AWX response and polling logic.

                }                                                  // Ends secure credential scope.

            }                                                      // Ends pipeline steps.

        }                                                          // Ends Launch AWX Deployment stage.

        // =========================================================
        // STAGE 5: RELEASE DEPLOYMENT SUMMARY
        // =========================================================

        stage('Release Deployment Summary') {                      // Displays final deployment information.

            steps {                                                // Starts summary steps.

                echo """                                           // Prints a multiline deployment summary.

                ==========================================          // Summary separator.

                   RELEASE DEPLOYMENT SUCCESSFUL                    // Deployment success heading.

                ==========================================          // Summary separator.

                Branch          : release                           // Deployed Git branch.

                Source Commit   : ${env.SOURCE_COMMIT}              // Deployed Git commit.

                Release ID      : ${env.RELEASE_REQUEST_ID}         // Jenkins release identifier.

                Docker Image    : ${env.FULL_IMAGE}                 // Published Docker image.

                AWX Job ID      : ${env.AWX_JOB_ID}                 // AWX job identifier.

                AWX Status      : ${env.AWX_JOB_STATUS}             // Final AWX job status.

                Namespace       : ${env.K8S_NAMESPACE}              // Kubernetes namespace.

                Deployment      : ${env.K8S_DEPLOYMENT_NAME}        // Kubernetes Deployment name.

                ==========================================          // Summary separator.

                """                                                // Ends multiline summary.

            }                                                      // Ends summary steps.

        }                                                          // Ends Release Deployment Summary stage.

    }                                                              // Ends pipeline stages.

    // =============================================================
    // POST-BUILD ACTIONS
    // =============================================================

    post {                                                         // Defines actions after pipeline completion.

        success {                                                  // Executes when all stages succeed.

            echo 'Release successfully built, pushed and deployed through AWX.' // Reports successful release.

        }                                                          // Ends success action.

        failure {                                                  // Executes when any stage fails.

            echo 'Pipeline failed. Check Jenkins Console Output and AWX job details.' // Reports failure.

        }                                                          // Ends failure action.

        always {                                                   // Executes regardless of success or failure.

            cleanWs()                                              // Cleans Jenkins workspace after execution.

        }                                                          // Ends always action.

    }                                                              // Ends post-build actions.

}                                                                  // Ends Jenkins pipeline.
