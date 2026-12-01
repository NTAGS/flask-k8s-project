
pipeline {
    agent any

    // Pipeline-wide execution settings.
    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    stages {

        // =====================================================
        // STAGE 1: VALIDATE CONFIGURATION
        // =====================================================

        stage('Validate Configuration') {
            steps {
                script {
                    // List all required Jenkins environment variables.
                    def requiredVariables = [
                        'DOCKERHUB_IMAGE_REPO',
                        'AWX_URL',
                        'AWX_JOB_TEMPLATE_ID',
                        'K8S_NAMESPACE',
                        'K8S_DEPLOYMENT_NAME',
                        'K8S_CONTAINER_NAME',
                        'AWX_TIMEOUT_MINUTES',
                        'AWX_POLL_SECONDS'
                    ]

                    // Identify any missing environment variables.
                    def missingVariables = requiredVariables.findAll {
                        !env."${it}"?.trim()
                    }

                    // Stop if any required variable is missing.
                    if (missingVariables) {
                        error("Missing Jenkins variables: ${missingVariables.join(', ')}")
                    }

                    // Validate that the AWX template ID is numeric.
                    if (!(env.AWX_JOB_TEMPLATE_ID ==~ '[0-9]+')) {
                        error('AWX_JOB_TEMPLATE_ID must be numeric.')
                    }

                    // Validate the AWX timeout.
                    if (!(env.AWX_TIMEOUT_MINUTES ==~ '[0-9]+') ||
                        env.AWX_TIMEOUT_MINUTES.toInteger() <= 0) {
                        error('AWX_TIMEOUT_MINUTES must be positive.')
                    }

                    // Validate the AWX polling interval.
                    if (!(env.AWX_POLL_SECONDS ==~ '[0-9]+') ||
                        env.AWX_POLL_SECONDS.toInteger() <= 0) {
                        error('AWX_POLL_SECONDS must be positive.')
                    }

                    // Validate Docker Hub repository characters.
                    if (!(env.DOCKERHUB_IMAGE_REPO ==~ '[A-Za-z0-9._/-]+')) {
                        error('Invalid Docker Hub image repository.')
                    }

                    // Validate the AWX URL scheme.
                    if (!(env.AWX_URL.startsWith('http://') ||
                          env.AWX_URL.startsWith('https://'))) {
                        error('Invalid AWX URL.')
                    }

                    // Remove trailing slashes from the AWX URL.
                    env.AWX_BASE_URL = env.AWX_URL.replaceAll('/+$', '')

                    echo 'Configuration validation successful.'
                }
            }
        }

        // =====================================================
        // STAGE 2: CHECKOUT RELEASE BRANCH
        // =====================================================

        stage('Checkout Release Branch') {
            steps {

                // Checkout the branch configured in Jenkins SCM.
                checkout scm

                // Run Git verification commands.
                sh '''
                    set -eu

                    # Display checkout information.
                    echo "Checking out release branch..."

                    # Display working-tree status.
                    git status --short

                    # Display the latest commit.
                    git log -1 --oneline
                '''

                script {
                    // Capture the complete Git commit SHA.
                    env.SOURCE_COMMIT = sh(
                        script: 'git rev-parse HEAD',
                        returnStdout: true
                    ).trim()

                    // Generate a 12-character Docker image tag.
                    env.IMAGE_TAG = sh(
                        script: 'git rev-parse --short=12 HEAD',
                        returnStdout: true
                    ).trim()

                    // Construct the complete Docker image name.
                    env.FULL_IMAGE =
                        "${env.DOCKERHUB_IMAGE_REPO}:${env.IMAGE_TAG}"

                    // Generate a unique Jenkins release identifier.
                    env.RELEASE_REQUEST_ID =
                        "JENKINS-${env.BUILD_NUMBER}"

                    // Display release information.
                    echo "Release branch: release"
                    echo "Source commit: ${env.SOURCE_COMMIT}"
                    echo "Image tag: ${env.IMAGE_TAG}"
                    echo "Docker image: ${env.FULL_IMAGE}"
                    echo "Release ID: ${env.RELEASE_REQUEST_ID}"
                }
            }
        }

        // =====================================================
        // STAGE 3: VALIDATE JENKINS AGENT
        // =====================================================

        stage('Validate Jenkins Agent') {
            steps {
                // Verify required Linux commands.
                sh '''
                    set -eu

                    # Verify Git installation.
                    command -v git

                    # Verify curl installation.
                    command -v curl

                    # Report successful validation.
                    echo "Jenkins agent validation successful."

                    # Docker image building happens on VM1 through AWX.
                    echo "Docker is not required on Jenkins."

                    # JSON extraction uses standard shell utilities.
                    echo "Python is not required on Jenkins."
                '''
            }
        }

        // =====================================================
        // STAGE 4: LAUNCH AWX DEPLOYMENT
        // =====================================================

        stage('Launch AWX Deployment') {
            steps {

                // Retrieve the AWX API token securely.
                withCredentials([
                    string(
                        credentialsId: 'awx-api-token',
                        variable: 'AWX_TOKEN'
                    )
                ]) {

                    script {

                        // Prepare variables for the Ansible playbook.
                        def launchPayload = [
                            extra_vars: [
                                image_repo: env.DOCKERHUB_IMAGE_REPO,
                                image_tag: env.IMAGE_TAG,
                                source_commit: env.SOURCE_COMMIT,
                                namespace: env.K8S_NAMESPACE,
                                deployment_name: env.K8S_DEPLOYMENT_NAME,
                                container_name: env.K8S_CONTAINER_NAME,
                                release_ref: 'release',
                                release_request_id: env.RELEASE_REQUEST_ID
                            ]
                        ]

                        // Convert the payload into JSON.
                        writeFile(
                            file: 'awx-launch-payload.json',
                            text: groovy.json.JsonOutput.toJson(launchPayload)
                        )

                        // Submit the AWX job launch request.
                        sh '''
                            set -eu

                            # Disable shell tracing for security.
                            set +x

                            # Send the launch request to AWX.
                            curl --fail --silent --show-error \
                                --connect-timeout 15 \
                                --max-time 60 \
                                --request POST \
                                "$AWX_BASE_URL/api/v2/job_templates/$AWX_JOB_TEMPLATE_ID/launch/" \
                                --header "Authorization: Bearer $AWX_TOKEN" \
                                --header "Content-Type: application/json" \
                                --data-binary @awx-launch-payload.json \
                                --output awx-launch-response.json

                            # Confirm that the API request completed.
                            echo "AWX launch request submitted."
                        '''

                        // Extract the AWX job ID without Python or a JSON parser.
                        env.AWX_JOB_ID = sh(
                            script: '''
                                set -eu

                                # Find the numeric ID field in the AWX response.
                                grep -oE '"id"[[:space:]]*:[[:space:]]*[0-9]+' \
                                    awx-launch-response.json |
                                    head -n 1 |
                                    sed -E 's/.*:[[:space:]]*//'
                            ''',
                            returnStdout: true
                        ).trim()

                        // Validate the returned AWX job ID.
                        if (!(env.AWX_JOB_ID ==~ '[0-9]+')) {
                            error('AWX response did not contain a valid job ID.')
                        }

                        // Display the AWX job ID.
                        echo "AWX Job started: ${env.AWX_JOB_ID}"

                        // =================================================
                        // WAIT FOR AWX JOB COMPLETION
                        // =================================================

                        // Set the maximum time Jenkins will wait.
                        timeout(
                            time: env.AWX_TIMEOUT_MINUTES.toInteger(),
                            unit: 'MINUTES'
                        ) {

                            // Repeat until AWX reaches a terminal status.
                            waitUntil {

                                script {

                                    // Request the latest AWX job status.
                                    sh '''
                                        set -eu

                                        # Disable shell tracing.
                                        set +x

                                        # Query the AWX job details endpoint.
                                        curl --fail --silent --show-error \
                                            --connect-timeout 15 \
                                            --max-time 60 \
                                            "$AWX_BASE_URL/api/v2/jobs/$AWX_JOB_ID/" \
                                            --header "Authorization: Bearer $AWX_TOKEN" \
                                            --header "Content-Type: application/json" \
                                            --output awx-job-status.json
                                    '''

                                    // Extract the status using grep and sed.
                                    env.AWX_JOB_STATUS = sh(
                                        script: '''
                                            set -eu

                                            # Extract the status value from the JSON response.
                                            grep -oE '"status"[[:space:]]*:[[:space:]]*"[^"]+"' \
                                                awx-job-status.json |
                                                head -n 1 |
                                                sed -E 's/.*"status"[[:space:]]*:[[:space:]]*"([^"]+)".*/\\1/'
                                        ''',
                                        returnStdout: true
                                    ).trim()

                                    // Ensure the status was extracted.
                                    if (!env.AWX_JOB_STATUS) {
                                        error('AWX response did not contain a job status.')
                                    }

                                    // Display the current AWX job status.
                                    echo "AWX Job status: ${env.AWX_JOB_STATUS}"

                                    // Stop polling when AWX succeeds.
                                    if (env.AWX_JOB_STATUS == 'successful') {
                                        echo 'AWX deployment completed successfully.'
                                        return true
                                    }

                                    // Stop the pipeline for terminal failure states.
                                    if (env.AWX_JOB_STATUS in [
                                        'failed',
                                        'error',
                                        'canceled'
                                    ]) {
                                        error(
                                            "AWX deployment failed. Job ID: ${env.AWX_JOB_ID}, Status: ${env.AWX_JOB_STATUS}"
                                        )
                                    }

                                    // Wait before checking AWX again.
                                    sleep(
                                        time: env.AWX_POLL_SECONDS.toInteger(),
                                        unit: 'SECONDS'
                                    )

                                    // Return false to continue polling.
                                    return false
                                }
                            }
                        }
                    }
                }
            }
        }

        // =====================================================
        // STAGE 5: RELEASE DEPLOYMENT SUMMARY
        // =====================================================

        stage('Release Deployment Summary') {
            steps {

                // Display final deployment information.
                echo """
                ==========================================
                    RELEASE DEPLOYMENT SUCCESSFUL
                ==========================================

                Branch          : release
                Source Commit   : ${env.SOURCE_COMMIT}
                Release ID      : ${env.RELEASE_REQUEST_ID}
                Docker Image    : ${env.FULL_IMAGE}
                AWX Job ID      : ${env.AWX_JOB_ID}
                AWX Status      : ${env.AWX_JOB_STATUS}
                Namespace       : ${env.K8S_NAMESPACE}
                Deployment      : ${env.K8S_DEPLOYMENT_NAME}

                ==========================================
                """
            }
        }
    }

    // =========================================================
    // POST-BUILD ACTIONS
    // =========================================================

    post {

        // Runs when all pipeline stages succeed.
        success {
            echo 'Release successfully built, pushed and deployed through AWX.'
        }

        // Runs when any pipeline stage fails.
        failure {
            echo 'Pipeline failed. Check Jenkins Console Output and AWX job details.'
        }

        // Runs whether the pipeline succeeds or fails.
        always {
            cleanWs()
        }
    }
}
