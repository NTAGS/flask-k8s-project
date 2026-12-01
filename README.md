# Flask Kubernetes CI/CD Platform

An end-to-end DevOps lab demonstrating a controlled application release
workflow using **GitHub, Jenkins, AWX, Ansible, BuildKit, Docker Hub,
and Kubernetes**.

> **Verified result:** Jenkins build #18 completed successfully, AWX job
> #81 completed successfully, and Kubernetes independently showed three
> application pods in `Running` state with all three Deployment replicas
> available.

<img width="1774" height="887" alt="image" src="https://github.com/user-attachments/assets/43189c20-e1db-4553-9262-c4108cb1d011" />



## Table of contents

-   [Project overview](#project-overview)
-   [Architecture](#architecture)
-   [Technology stack](#technology-stack)
-   [Lab infrastructure](#lab-infrastructure)
-   [Release workflow](#release-workflow)
-   [Git branching strategy](#git-branching-strategy)
-   [Repository structure](#repository-structure)
-   [Jenkins configuration](#jenkins-configuration)
-   [AWX configuration](#awx-configuration)
-   [Ansible deployment](#ansible-deployment)
-   [BuildKit and Docker Hub](#buildkit-and-docker-hub)
-   [Kubernetes deployment](#kubernetes-deployment)
-   [Validation commands](#validation-commands)
-   [Application access](#application-access)
-   [Screenshot guide](#screenshot-guide)
-   [Security considerations](#security-considerations)
-   [Troubleshooting](#troubleshooting)
-   [Interview preparation](#interview-preparation)
-   [Future enhancements](#future-enhancements)

------------------------------------------------------------------------

## Project overview

The goal is to automate the delivery of a Flask application to
Kubernetes after a controlled GitHub release process. Jenkins detects
changes merged into the `release` branch, checks out the exact commit,
and launches an AWX job through its REST API. AWX runs Ansible on VM1,
where BuildKit builds and pushes an ARM64 image and Ansible deploys it
to Kubernetes.

### Project objectives

-   Use GitHub for source control and pull-request-based release
    governance.
-   Use Jenkins Poll SCM to detect merged release changes.
-   Pass the exact Git commit SHA from Jenkins to AWX.
-   Use AWX for centralized Ansible execution, inventory, and
    credentials.
-   Build and push a `linux/arm64` image using BuildKit.
-   Deploy Kubernetes ConfigMap, Deployment, and Service resources.
-   Wait for Kubernetes rollout completion.
-   Return the AWX job result to Jenkins and fail the pipeline if
    deployment fails.

### Implemented and validated

-   Jenkins detected changes on `release` using Poll SCM.
-   Jenkins checked out the exact release commit.
-   Jenkins launched AWX Job Template `flask-app-cicd` (ID `12`).
-   AWX executed `ansible_trigger.yaml` on VM1.
-   BuildKit built and pushed the application image to Docker Hub.
-   Ansible applied Kubernetes manifests, updated the Deployment image,
    and waited for rollout.
-   Jenkins polled AWX until the job reached `successful`.
-   Kubernetes validation showed three healthy application pods
    distributed across VM1 and VM2.

## Architecture

### End-to-end CI/CD flow

``` mermaid
flowchart TD
    DEV["Developer"] --> MAIN["GitHub: main"]
    MAIN --> PR["Pull request: main to release"]
    PR --> REVIEW["Review and approval"]
    REVIEW --> MERGE["Merge into release"]
    MERGE --> POLL["Jenkins Poll SCM"]
    POLL --> CHECKOUT["Checkout exact release commit"]
    CHECKOUT --> API["Jenkins calls AWX REST API"]
    API --> TEMPLATE["AWX Job Template"]
    TEMPLATE --> PLAY["Ansible playbook on VM1"]
    PLAY --> SOURCE["Checkout exact source commit"]
    SOURCE --> BUILD["BuildKit: linux/arm64"]
    BUILD --> HUB["Push image to Docker Hub"]
    HUB --> APPLY["Apply Kubernetes manifests"]
    APPLY --> UPDATE["Update Deployment image"]
    UPDATE --> ROLLOUT["Wait for rollout"]
    ROLLOUT --> K8S["Kubernetes cluster"]
    K8S --> RESULT["AWX job result"]
    RESULT --> JENKINS["Jenkins polls AWX status"]
```

### Lab infrastructure

``` mermaid
flowchart TB
    subgraph LAB["VirtualBox Ubuntu lab"]
      subgraph VM1["VM1 - 192.168.56.5"]
        CP["Kubernetes control plane"]
        BK["BuildKit daemon"]
        ANS["Ansible deployment target"]
        KUBECTL["kubectl / root kubeconfig"]
      end
      subgraph VM2["VM2 - 192.168.56.6"]
        WORKER["Kubernetes worker"]
        AWX["AWX"]
        JENKINS["Jenkins"]
      end
    end
    GH["GitHub"] --> JENKINS
    JENKINS -->|"AWX API"| AWX
    AWX -->|"SSH: vmssh"| VM1
    VM1 -->|"Build and push"| DH["Docker Hub"]
    VM1 -->|"kubectl"| CP
    CP --> WORKER
    CP --> PODS["Flask application pods"]
    WORKER --> PODS
```

The deployment playbook targets VM1. VM3 is present in the AWX inventory
but disabled and is not part of the active deployment path.

## Technology stack

  -----------------------------------------------------------------------
  Area                    Technology              Responsibility
  ----------------------- ----------------------- -----------------------
  Source control          GitHub                  Source code, branches,
                                                  pull requests

  CI/CD                   Jenkins                 Poll release branch,
                                                  orchestrate deployment

  Automation controller   AWX                     Execute Ansible jobs
                                                  and manage
                                                  inventory/credentials

  Configuration           Ansible                 Build and deploy
  management                                      application

  Image builder           BuildKit                Build container image

  Registry                Docker Hub              Store versioned images

  Orchestration           Kubernetes              Run and manage
                                                  application replicas

  Application             Python / Flask          Web application

  Lab                     VirtualBox / Ubuntu     VM infrastructure
  -----------------------------------------------------------------------

## Lab infrastructure

### Virtual machines

  -----------------------------------------------------------------------
  Host              Address           Role              State
  ----------------- ----------------- ----------------- -----------------
  VM1               `192.168.56.5`    Kubernetes        Active
                                      control plane,    
                                      BuildKit, Ansible 
                                      target            

  VM2               `192.168.56.6`    Kubernetes        Active
                                      worker, AWX and   
                                      Jenkins           
                                      environment       

  VM3               MacBook           Additional AWX    Disabled
                                      inventory host    
  -----------------------------------------------------------------------

Jenkins runs in the Kubernetes environment and its job uses the
configured built-in Jenkins node.

### Web consoles

  Service             Lab URL
  ------------------- -----------------------------
  Jenkins             `http://192.168.56.5:30084`
  AWX                 `http://192.168.56.6:30474`
  Flask application   `http://192.168.56.5:31315`

These are private lab addresses and may need changing in another
environment.

### Kubernetes application resources

  Resource           Value
  ------------------ --------------------
  Namespace          `flask-cicd`
  Deployment         `flask-deployment`
  Container          `flask-app`
  Service            `flask-service`
  Service type       NodePort
  NodePort           `31315`
  Desired replicas   `3`

## Release workflow

1.  Developer pushes application changes to GitHub `main`.
2.  Production Support creates a pull request from `main` into
    `release`.
3.  The pull request is reviewed and approved.
4.  The pull request is merged into `release`.
5.  Jenkins Poll SCM checks the `release` branch approximately every two
    minutes.
6.  Jenkins checks out the changed release commit and captures its full
    SHA.
7.  Jenkins derives a 12-character image tag from the commit SHA.
8.  Jenkins sends an AWX launch request with release and deployment
    variables.
9.  AWX launches the configured Ansible playbook.
10. Ansible connects to VM1 using the `vmssh` credential.
11. Ansible validates variables and verifies BuildKit is active.
12. Ansible checks out the exact `source_commit` supplied by Jenkins.
13. Ansible creates temporary Docker Hub authentication configuration.
14. BuildKit builds and pushes the `linux/arm64` image.
15. Ansible applies ConfigMap, Deployment, and Service manifests.
16. Ansible updates the Deployment to the new image.
17. Ansible waits for the Kubernetes rollout.
18. Ansible displays release details and removes temporary
    authentication and source directories.
19. Jenkins polls the AWX job until it reaches a terminal status.
20. Jenkins reports success only when AWX reports `successful`.

**Important release rule:** opening or approving a pull request does not
deploy the application. The deployment is triggered after the pull
request is merged into `release` and Jenkins detects the resulting
branch change.

## Git branching strategy

  Branch      Purpose
  ----------- ---------------------------------------------
  `main`      Development changes and proposed updates
  `release`   Approved source branch monitored by Jenkins

``` text
Developer
   |
   v
main
   |
   v
Pull request: main -> release
   |
   v
Review and approval
   |
   v
Merge
   |
   v
release updated
   |
   v
Jenkins Poll SCM
   |
   v
AWX deployment
```

The Jenkins job is a regular Pipeline job using **Pipeline script from
SCM**, not a Multibranch Pipeline.

## Repository structure

The repository includes the Flask application, container build files,
Jenkins pipeline, AWX playbook, and Kubernetes manifests.

``` text
flask-k8s-project/
├── app.py
├── requirements.txt
├── Dockerfile
├── Jenkinsfile
├── ansible_trigger.yaml
├── configmap.yaml
├── deployment.yaml
├── service.yaml
├── screenshots/
└── README.md
```

Update this tree if additional files are added to the repository.

## Jenkins configuration

### Job settings

  Setting               Configured value
  --------------------- --------------------------------------------------
  Job                   `Flask_app_CICD`
  Job type              Pipeline
  Definition            Pipeline script from SCM
  SCM                   Git
  Repository            `https://github.com/NTAGS/flask-k8s-project.git`
  Branch specifier      `*/release`
  Script path           `Jenkinsfile`
  Git credentials       None; repository is public
  Poll SCM              `H/2 * * * *`
  GitHub hook trigger   Disabled

### Why Poll SCM?

Jenkins is hosted inside a private VirtualBox network. GitHub cannot
directly reach the private Jenkins endpoint through a public webhook URL
in this lab. Poll SCM is used instead.

`H/2 * * * *` asks Jenkins to poll approximately every two minutes, with
the exact minute offset selected by Jenkins.

### Jenkins global environment variables

  Variable                 Example
  ------------------------ --------------------------------
  `DOCKERHUB_IMAGE_REPO`   `poojavidhanam/flask-commerce`
  `AWX_URL`                `http://192.168.56.6:30474`
  `AWX_JOB_TEMPLATE_ID`    `12`
  `K8S_NAMESPACE`          `flask-cicd`
  `K8S_DEPLOYMENT_NAME`    `flask-deployment`
  `K8S_CONTAINER_NAME`     `flask-app`
  `AWX_TIMEOUT_MINUTES`    `30`
  `AWX_POLL_SECONDS`       `10`

The AWX API token is stored in Jenkins Credentials as Secret Text with
ID `awx-api-token`. It is injected at runtime using Jenkins Credentials
binding and must not be committed to source control.

### Jenkins pipeline responsibilities

1.  Validate configuration and required variables.
2.  Check out the `release` branch.
3.  Capture `SOURCE_COMMIT` using the checked-out Git revision.
4.  Derive `IMAGE_TAG` from the commit SHA.
5.  Validate that Git and curl are available on the Jenkins execution
    node.
6.  Construct an AWX launch payload.
7.  POST the payload to the AWX job-template launch API.
8.  Extract the returned AWX job ID.
9.  Poll the AWX job status endpoint.
10. Fail if AWX reports `failed`, `error`, or `canceled`.
11. Print the release summary and clean the Jenkins workspace.

### Commit-based image versioning

The image tag uses the first 12 characters of the full Git commit SHA.

Example:

``` text
poojavidhanam/flask-commerce:462c6961a950
```

This allows the deployed image to be traced back to its source revision.

## AWX configuration

### Inventory: `MyInfra`

  Host    Description                    Enabled
  ------- ------------------------------ ---------
  `vm1`   Deployment and BuildKit host   Yes
  `vm2`   Kubernetes worker              Yes
  `vm3`   MacBook                        No

The playbook targets `vm1`.

### Project: `Flask-app-nocicd`

  Setting                         Value
  ------------------------------- --------------------------------------------------
  Project name                    `Flask-app-nocicd`
  SCM type                        Git
  Repository                      `https://github.com/NTAGS/flask-k8s-project.git`
  Project branch                  `main`
  Execution environment           `AWX EE (latest)`
  Update revision on job launch   Enabled

**Two separate source checkouts are involved:** AWX syncs its project to
obtain the playbook, while the playbook itself checks out the exact
application `source_commit` passed by Jenkins. This ensures the
application image is built from the release commit selected by Jenkins
even though the AWX project tracks `main`.

### Job Template: `flask-app-cicd`

  Setting                 Value
  ----------------------- ------------------------
  Name                    `flask-app-cicd`
  Job Template ID         `12`
  Job type                Run
  Inventory               `MyInfra`
  Project                 `Flask-app-nocicd`
  Playbook                `ansible_trigger.yaml`
  Execution environment   `AWX EE (latest)`
  Privilege escalation    Enabled

### Credentials

-   `vmssh`: SSH connection to VM1 with privilege escalation.
-   `dockerhub-build-credentials`: Docker Hub username and secret token.

The template's default variables are:

``` yaml
namespace: "flask-cicd"
deployment_name: "flask-deployment"
container_name: "flask-app"
```

Jenkins passes the release-specific values as AWX extra variables.

### AWX API interaction

Jenkins launches the template through:

``` text
POST /api/v2/job_templates/12/launch/
```

It then polls:

``` text
GET /api/v2/jobs/<job_id>/
```

The AWX API token is kept in Jenkins Credentials. Do not put the token
in the Jenkinsfile, screenshots, or repository.

## Ansible deployment

The playbook is `ansible_trigger.yaml`. It runs on `vm1` with privilege
escalation and `gather_facts: false`.

### Playbook responsibilities

  -----------------------------------------------------------------------
  Task                                Purpose
  ----------------------------------- -----------------------------------
  Validate release variables          Check required image, commit,
                                      registry and Kubernetes values

  Verify BuildKit service             Confirm the BuildKit daemon is
                                      active

  Checkout exact approved source      Clone the precise revision selected
  commit                              by Jenkins

  Verify application build files      Check `Dockerfile`, `app.py`, and
                                      `requirements.txt`

  Create temporary Docker             Prepare registry authentication
  authentication directory            

  Configure Docker Hub authentication Write temporary Docker auth config

  Build and push approved application Build ARM64 image and push to
  image                               Docker Hub

  Apply Kubernetes manifests          Apply ConfigMap, Deployment, and
                                      Service

  Update Deployment to new image      Set the commit-tagged image on the
                                      container

  Wait for Deployment rollout         Wait up to 300 seconds for rollout

  Display release details             Print image, commit, namespace and
                                      release request

  Remove temporary Docker             Delete temporary registry
  authentication                      credentials

  Remove temporary application source Clean the temporary checkout
  -----------------------------------------------------------------------

### Exact commit checkout

The playbook checks out the commit supplied by Jenkins:

``` yaml
- name: Checkout exact approved source commit on VM1
  ansible.builtin.git:
    repo: "{{ source_repo }}"
    dest: "{{ app_source_dir }}"
    version: "{{ source_commit }}"
    force: true
```

The full commit SHA is validated as a 40-character value before
deployment.

### Required variables

-   `image_repo`
-   `image_tag`
-   `source_commit`
-   `dockerhub_username`
-   `dockerhub_password`
-   `namespace`
-   `deployment_name`
-   `container_name`

### BuildKit invocation

The playbook uses:

``` text
/usr/local/bin/buildctl
```

with the BuildKit socket:

``` text
unix:///run/buildkit/buildkitd.sock
```

The target platform is:

``` text
linux/arm64
```

The output is configured as an image push:

``` text
type=image,name=<image-repository>:<image-tag>,push=true
```

### Kubernetes rollout check

After applying manifests and updating the image, Ansible waits for:

``` bash
kubectl rollout status deployment/flask-deployment \
  -n flask-cicd \
  --timeout=300s
```

A failed rollout causes the playbook and AWX job to fail, which is then
detected by Jenkins.

## BuildKit and Docker Hub

BuildKit is installed on VM1 and managed as a systemd service.

  Setting            Value
  ------------------ --------------------------------
  Version observed   `v0.35.0`
  Binary             `/usr/local/bin/buildctl`
  Socket             `/run/buildkit/buildkitd.sock`
  Service            `buildkit`
  Target platform    `linux/arm64`

Jenkins orchestrates the release; it does not need to build the image
itself. AWX and Ansible run the BuildKit operation on VM1.

### Registry authentication

Ansible creates a temporary authentication directory:

``` text
/run/flask-buildkit-auth
```

The Docker auth file is written with restrictive permissions. The task
uses `no_log: true` to prevent secret values from appearing in Ansible
output. The temporary directory is removed after the deployment tasks
complete.

## Kubernetes deployment

### Namespace and manifests

The application is deployed into:

``` text
flask-cicd
```

The playbook applies:

``` text
configmap.yaml
deployment.yaml
service.yaml
```

It then updates the `flask-app` container in `flask-deployment` to use
the newly built image.

### Observed pod distribution

A successful validation showed:

  Pod                                 Node    Ready   Status
  ----------------------------------- ------- ------- ---------
  `flask-deployment-dcd67557-45xtx`   `vm2`   `1/1`   Running
  `flask-deployment-dcd67557-nrb5d`   `vm2`   `1/1`   Running
  `flask-deployment-dcd67557-tvcs6`   `vm1`   `1/1`   Running

Pod names are generated by Kubernetes and will change after later
rollouts.

### Deployment and Service

  Resource              Observed value
  --------------------- --------------------
  Deployment            `flask-deployment`
  Ready replicas        `3/3`
  Up-to-date replicas   `3`
  Available replicas    `3`
  Service               `flask-service`
  Service type          `NodePort`
  Service port          `80`
  NodePort              `31315`
  Observed ClusterIP    `10.109.29.19`

The ClusterIP is dynamically assigned and may be different in another
cluster.

## Validation commands

Run these commands on VM1 or another host with a working Kubernetes
context.

### Check cluster nodes

``` bash
kubectl get nodes -o wide
```

Expected: VM1 and VM2 should be `Ready`.

### Check application pods

``` bash
kubectl get pods -n flask-cicd -o wide
```

Expected: three pods, each `1/1` and `Running`.

### Check Deployment

``` bash
kubectl get deployment flask-deployment -n flask-cicd
```

Expected:

``` text
NAME               READY   UP-TO-DATE   AVAILABLE
flask-deployment   3/3     3            3
```

### Check Service

``` bash
kubectl get service flask-service -n flask-cicd
```

Expected: NodePort service exposing `80:31315/TCP`.

### Check rollout

``` bash
kubectl rollout status deployment/flask-deployment \
  -n flask-cicd \
  --timeout=300s
```

### Check the deployed image

``` bash
kubectl get deployment flask-deployment \
  -n flask-cicd \
  -o jsonpath='{.spec.template.spec.containers[?(@.name=="flask-app")].image}'

echo
```

The returned image should contain the repository and commit-derived tag
for the deployed release.

### Describe the Deployment

``` bash
kubectl describe deployment flask-deployment -n flask-cicd
```

### Inspect application logs

``` bash
kubectl logs deployment/flask-deployment \
  -n flask-cicd \
  --all-pods=true \
  --tail=100
```

### Test the application

``` bash
curl -i http://192.168.56.5:31315/
```

If the application implements a health endpoint:

``` bash
curl -i http://192.168.56.5:31315/health
```

## Application access

Open:

``` text
http://192.168.56.5:31315
```

The NodePort may also be reachable through VM2:

``` text
http://192.168.56.6:31315
```

Reachability depends on VirtualBox networking and firewall rules. The
Flask application UI is separate from the CI/CD control plane and can be
enhanced without redesigning the pipeline.

## Screenshot guide

Screenshots are valuable evidence for a GitHub portfolio and interview
discussion. Create a folder:

``` bash
mkdir -p screenshots
```

Suggested structure:

``` text
screenshots/
├── 01-architecture.png
├── 02-github-branches.png
├── 03-pull-request-review.png
├── 04-jenkins-job-config.png
├── 05-jenkins-success.png
├── 06-awx-inventory.png
├── 07-awx-project.png
├── 08-awx-job-template.png
├── 09-awx-success.png
├── 10-buildkit-image.png
├── 11-dockerhub-image.png
├── 12-kubernetes-pods.png
├── 13-kubernetes-deployment.png
├── 14-kubernetes-service.png
└── 15-flask-application.png
```

Add screenshots to the repository and use relative Markdown links so
GitHub renders them.

### 1. Architecture

Capture the complete GitHub → Jenkins → AWX → Ansible → BuildKit →
Docker Hub → Kubernetes flow.

![Project architecture](screenshots/01-architecture.png)

### 2. GitHub branches and pull request

Capture `main`, `release`, and a merged pull request.

![GitHub pull request](screenshots/03-pull-request-review.png)

### 3. Jenkins configuration

Capture the Pipeline from SCM settings, repository URL, `*/release`
branch, `Jenkinsfile` path, and Poll SCM schedule.

<img width="2576" height="1192" alt="image" src="https://github.com/user-attachments/assets/a2430c05-907f-4f1c-9d03-38f7bb951597" />

<img width="2544" height="1046" alt="image" src="https://github.com/user-attachments/assets/680b1008-11af-4547-b33e-a55070c5d4eb" />
<img width="2580" height="1188" alt="image" src="https://github.com/user-attachments/assets/00bc33b3-c04e-4184-af4e-1bdf51a84dbe" />
<img width="2570" height="1180" alt="image" src="https://github.com/user-attachments/assets/4ada6b6b-9b1d-40a5-981f-6195d51f00aa" />


(screenshots/04-jenkins-job-config.png)

### 4. Jenkins successful build

Capture console output showing the checked-out commit, AWX launch, AWX
job status, and `Finished: SUCCESS`.
<img width="2624" height="1198" alt="image" src="https://github.com/user-attachments/assets/2a81e009-4ec0-4223-9443-aef9d896663e" />

<img width="2608" height="1056" alt="image" src="https://github.com/user-attachments/assets/5c835dc1-f335-4359-b9a2-ed09db7078f3" />


![Jenkins successful build](screenshots/05-jenkins-success.png)

### 5. AWX inventory

Capture `MyInfra` and the enabled VM1 and VM2 hosts.

<img width="1063" height="460" alt="Screenshot 2026-12-01 at 2 07 22 PM" src="https://github.com/user-attachments/assets/b089b2b2-6cfb-400f-91ed-d5eb3c78d652" />
<img width="2142" height="644" alt="image" src="https://github.com/user-attachments/assets/984d402b-3352-461e-ad73-755f7b0bf839" />
<img width="2178" height="808" alt="image" src="https://github.com/user-attachments/assets/c863bb2c-1f13-4234-9b50-93fb08bf7ff2" />
<img width="2140" height="682" alt="image" src="https://github.com/user-attachments/assets/ce386948-4c02-4543-ad5a-0de31d20581a" />


![AWX inventory](screenshots/06-awx-inventory.png)

### 6. AWX project

Capture `Flask-app-nocicd`, repository URL, branch, and successful
project sync.

<img width="2158" height="708" alt="image" src="https://github.com/user-attachments/assets/1a688fd3-c711-48d7-a50c-b14d0fbc3d7c" />
<img width="2618" height="800" alt="image" src="https://github.com/user-attachments/assets/5bcb8df5-58b4-45e7-995c-2d11f18ca47b" />
<img width="2612" height="572" alt="image" src="https://github.com/user-attachments/assets/7d4c39e8-76d6-484d-a090-704512b8ab75" />
<img width="2618" height="774" alt="image" src="https://github.com/user-attachments/assets/4edf6175-d901-4610-b80e-c71fe54b260b" />
<img width="2112" height="906" alt="image" src="https://github.com/user-attachments/assets/b63ccf1c-9f7e-4481-bf56-76ae48889a64" />


![AWX project](screenshots/07-awx-project.png)

### 7. AWX job template

Capture the `flask-app-cicd` template, inventory, project, playbook,
execution environment, and attached credential names. Do not show secret
values.

<img width="2590" height="1058" alt="image" src="https://github.com/user-attachments/assets/4a6e1a00-3454-4008-8e09-a5eac8c0e071" />
<img width="2612" height="966" alt="image" src="https://github.com/user-attachments/assets/191dbb9b-5762-455a-bedd-72f810e46229" />



![AWX job template](screenshots/08-awx-job-template.png)

### 8. AWX successful job

Capture the successful output showing BuildKit image push, manifest
application, Deployment image update, and rollout.

<img width="2608" height="788" alt="image" src="https://github.com/user-attachments/assets/83c59a40-d19a-46be-b023-7386977ac381" />
<img width="2612" height="938" alt="image" src="https://github.com/user-attachments/assets/25dcb109-2b95-4148-b725-c33b6f18b4c6" />
<img width="2604" height="456" alt="image" src="https://github.com/user-attachments/assets/29614a6b-5f9a-4786-9f07-ba6024b4d9a4" />
<img width="2600" height="1128" alt="image" src="https://github.com/user-attachments/assets/c6c3261e-8dcf-4ff6-bb7a-e202299b8636" />


![AWX successful job](screenshots/09-awx-success.png)

### 9. Docker Hub

Capture the pushed image repository and commit-derived tag. Do not
expose registry credentials.

![Docker Hub image](screenshots/11-dockerhub-image.png)

### 10. Kubernetes pods

Capture the output of `kubectl get pods -n flask-cicd -o wide`.

<img width="1786" height="494" alt="image" src="https://github.com/user-attachments/assets/401e620f-0a15-48a5-8ea8-51bf4fdfe99c" />


![Kubernetes pods](screenshots/12-kubernetes-pods.png)

### 11. Kubernetes Deployment

Capture `kubectl get deployment flask-deployment -n flask-cicd`.

UP-TO-DATE

![Kubernetes Deployment](screenshots/13-kubernetes-deployment.png)

### 12. Kubernetes Service

Capture `kubectl get service -n flask-cicd`.
<img width="924" height="116" alt="image" src="https://github.com/user-attachments/assets/93f64356-dd75-4213-b2e9-0d50592275dd" />

![Kubernetes Service](screenshots/14-kubernetes-service.png)

### 13. Flask application

Capture the application running in a browser.

<img width="2598" height="1200" alt="image" src="https://github.com/user-attachments/assets/312e200b-e781-4e37-920c-1184c806c1c5" />
<img width="2572" height="792" alt="image" src="https://github.com/user-attachments/assets/c43a8d54-34aa-4f84-b918-6a490e5ade45" />

![Flask application](screenshots/15-flask-application.png)

Replace each placeholder with your actual screenshot. GitHub
automatically renders these relative image paths when the images are
committed.

## Security considerations

This is a lab implementation. For production use, strengthen the
following areas:

-   Keep the AWX API token in Jenkins Credentials.
-   Keep Docker Hub credentials in AWX Credentials.
-   Never commit tokens, passwords, private keys, or kubeconfig files.
-   Use Ansible `no_log: true` for tasks that handle secrets.
-   Use restrictive permissions for temporary Docker authentication
    files.
-   Remove temporary credential files after deployment.
-   Use TLS for Jenkins, AWX, and API communication.
-   Restrict network access to management endpoints.
-   Use least-privilege Kubernetes RBAC.
-   Protect `release` with pull request review and repository
    permissions.
-   Rotate credentials periodically.
-   Avoid exposing internal management services publicly.

## Troubleshooting

### Jenkins does not detect a release change

Check that Poll SCM is enabled, the schedule is `H/2 * * * *`, the
branch specifier is `*/release`, and the merge actually updated
`release`. Confirm Jenkins can reach GitHub.

### Jenkins cannot launch AWX

Check `AWX_URL`, template ID `12`, Jenkins credential `awx-api-token`,
token permissions, and network reachability to the AWX NodePort.

### AWX project synchronization fails

Check the Git URL, project branch, execution environment, repository
accessibility, and the AWX project update job output.

### AWX cannot connect to VM1

Check the `vmssh` credential, SSH reachability, inventory host
configuration, privilege escalation, and SSH user permissions.

### BuildKit image build fails

``` bash
sudo systemctl status buildkit
sudo ls -l /run/buildkit/buildkitd.sock
/usr/local/bin/buildctl --version
```

Also verify that the Docker Hub credential is attached to the AWX job
template and is valid.

### Kubernetes rollout fails

``` bash
kubectl get pods -n flask-cicd -o wide
kubectl describe deployment flask-deployment -n flask-cicd
kubectl get events -n flask-cicd --sort-by=.lastTimestamp
```

Inspect logs:

``` bash
kubectl logs deployment/flask-deployment \
  -n flask-cicd \
  --all-pods=true \
  --tail=100
```

### Application is unreachable

``` bash
kubectl get service flask-service -n flask-cicd
kubectl get pods -n flask-cicd -o wide
```

Confirm NodePort `31315` is allowed by the VM firewall and the client
can reach the VirtualBox network.

## What I learned

This project provided hands-on experience with:

-   Release-controlled CI/CD design.
-   GitHub branching and pull request approval workflows.
-   Jenkins Pipeline and SCM polling.
-   Jenkins-to-AWX REST API integration.
-   AWX inventories, projects, job templates, and credentials.
-   Passing structured extra variables to Ansible.
-   Exact Git commit checkout for reproducible releases.
-   ARM64 image builds using BuildKit.
-   Docker Hub image publishing.
-   Ansible automation of Kubernetes deployments.
-   ConfigMaps, Deployments, Services, and rollout validation.
-   Troubleshooting failures across source control, CI, automation,
    image build, and Kubernetes.

## Interview preparation

### Why use both Jenkins and AWX?

Jenkins handles source-change detection, release orchestration, and
pipeline status. AWX provides centralized Ansible execution, inventory
management, credentials, and job execution. This separates CI/CD
orchestration from configuration management.

### Why use a release branch?

It creates a controlled deployment boundary. Development changes are
proposed through pull requests, and only changes merged into `release`
are eligible for deployment.

### How do you ensure the deployed image matches approved code?

Jenkins captures the full Git commit SHA from `release` and passes it to
AWX. Ansible checks out that exact SHA, builds the image, and tags it
using the commit-derived identifier.

### Why use BuildKit?

BuildKit performs the image build on VM1. Jenkins orchestrates the
workflow without needing to run the image build itself on the Jenkins
execution node.

### How does Jenkins know deployment succeeded?

Jenkins polls the AWX job API. AWX reports success only after the
playbook completes, including the Kubernetes rollout wait. Jenkins marks
the pipeline successful only when AWX reports `successful`.

### What happens if deployment fails?

A failed Ansible task or rollout causes the AWX job to fail. Jenkins
detects the terminal AWX failure and marks the pipeline as failed.

### How is the application exposed?

A Kubernetes NodePort Service exposes the Flask application on port
`31315` on the cluster nodes.

## Future enhancements

These are proposed improvements, not functionality claimed as already
implemented:

1.  Connect the Flask dashboard to the Kubernetes API to display all
    pods, Deployments, Services, and nodes.
2.  Integrate Jenkins APIs to display build numbers, status, duration,
    and console links.
3.  Integrate AWX APIs to display job IDs, status, duration, and output
    links.
4.  Maintain release history with image tags and source commit SHAs.
5.  Integrate Prometheus and Grafana for metrics.
6.  Centralize application and Kubernetes logs.
7.  Add deployment success/failure notifications.
8.  Introduce production-grade TLS, access controls, secret rotation,
    and least-privilege RBAC.
9.  Automate rollback to a previously successful image.
10. Evaluate GitOps-based deployment reconciliation.

## Project summary

**GitHub → Jenkins → AWX → Ansible → BuildKit → Docker Hub →
Kubernetes**

This project brings together source control, pull-request-based release
governance, CI/CD orchestration, configuration management, container
image building, and Kubernetes deployment in a repeatable workflow.

The implementation was validated with a successful Jenkins pipeline, a
successful AWX deployment job, and Kubernetes checks showing three
healthy application replicas.

------------------------------------------------------------------------

**Author:** NareshBabu\
**Project:** Flask Kubernetes CI/CD Platform
