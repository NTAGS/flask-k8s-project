
from flask import Flask, jsonify, render_template_string
import socket
import os
import time
from datetime import datetime, timezone

app = Flask(__name__)

# --------------------------------------------------
# Application configuration
# --------------------------------------------------

APP_NAME = "Kubernetes Platform"
APP_VERSION = os.getenv("APP_VERSION", "v2")
APP_ENVIRONMENT = os.getenv("APP_ENVIRONMENT", "Kubernetes")
GREETING_MESSAGE = os.getenv(
    "GREETING_MESSAGE",
    "Welcome to your Kubernetes Platform Dashboard"
)

POD_NAME = socket.gethostname()
POD_IP = os.getenv("POD_IP", "Not configured")
NODE_NAME = os.getenv("NODE_NAME", "Not configured")
NAMESPACE = os.getenv("POD_NAMESPACE", "flask-cicd")
DEPLOYMENT_NAME = os.getenv("DEPLOYMENT_NAME", "flask-deployment")
SERVICE_NAME = os.getenv("SERVICE_NAME", "flask-service")

START_TIME = time.time()


# --------------------------------------------------
# Live backend status API
# --------------------------------------------------

@app.route("/api/status")
def api_status():
    """Return current application and pod information."""

    return jsonify({
        "status": "Healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": APP_ENVIRONMENT,
        "pod_name": POD_NAME,
        "pod_ip": POD_IP,
        "node_name": NODE_NAME,
        "namespace": NAMESPACE,
        "deployment": DEPLOYMENT_NAME,
        "service": SERVICE_NAME,
        "uptime_seconds": int(time.time() - START_TIME),
        "server_time": datetime.now(timezone.utc).isoformat()
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200


# --------------------------------------------------
# Dashboard UI
# --------------------------------------------------

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Kubernetes Platform Dashboard</title>

<style>
:root {
    --primary: #2563eb;
    --primary-light: #eff6ff;
    --text: #172033;
    --muted: #64748b;
    --border: #e5eaf1;
    --background: #ffffff;
    --sidebar: #ffffff;
    --green: #16a34a;
    --red: #dc2626;
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                 Arial, sans-serif;
    background: var(--background);
    color: var(--text);
}

/* Top header */

.header {
    height: 66px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 26px;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    background: #fff;
    z-index: 100;
}

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    font-size: 18px;
    font-weight: 700;
}

.brand-icon {
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--primary-light);
    color: var(--primary);
    display: grid;
    place-items: center;
    font-size: 20px;
}

.header-right {
    display: flex;
    align-items: center;
    gap: 18px;
}

.clock {
    color: var(--muted);
    font-size: 13px;
}

.icon-button {
    border: 1px solid var(--border);
    background: white;
    border-radius: 8px;
    padding: 8px 12px;
    cursor: pointer;
    color: #475569;
    font-size: 18px;
}

.icon-button:hover {
    background: #f8fafc;
}

/* Three-dot dropdown */

.menu-container {
    position: relative;
}

.dropdown {
    display: none;
    position: absolute;
    right: 0;
    top: 44px;
    width: 190px;
    background: white;
    border: 1px solid var(--border);
    border-radius: 10px;
    box-shadow: 0 8px 25px rgba(15, 23, 42, .10);
    padding: 6px;
    z-index: 200;
}

.dropdown.show {
    display: block;
}

.dropdown button {
    width: 100%;
    text-align: left;
    padding: 11px;
    border: none;
    background: white;
    border-radius: 6px;
    cursor: pointer;
    color: var(--text);
    font-size: 13px;
}

.dropdown button:hover {
    background: #f1f5f9;
}

/* Sidebar */

.sidebar {
    width: 250px;
    position: fixed;
    left: 0;
    top: 66px;
    bottom: 0;
    border-right: 1px solid var(--border);
    background: var(--sidebar);
    padding: 22px 14px;
    overflow-y: auto;
}

.sidebar-label {
    font-size: 10px;
    font-weight: 700;
    color: #94a3b8;
    letter-spacing: 1.2px;
    padding: 8px 12px;
    margin-top: 8px;
}

.nav-group {
    margin-bottom: 5px;
}

.nav-topic {
    width: 100%;
    border: none;
    background: transparent;
    padding: 11px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    cursor: pointer;
    border-radius: 7px;
    font-size: 13px;
    color: #334155;
    font-weight: 600;
}

.nav-topic:hover {
    background: #f8fafc;
}

.nav-topic .arrow {
    color: #94a3b8;
    transition: transform .2s;
}

.nav-topic.open .arrow {
    transform: rotate(90deg);
}

.submenu {
    display: none;
    padding: 3px 0 5px 14px;
}

.submenu.open {
    display: block;
}

.nav-link {
    display: block;
    width: 100%;
    padding: 9px 12px;
    margin: 2px 0;
    border: none;
    border-radius: 6px;
    text-align: left;
    background: transparent;
    color: #64748b;
    font-size: 12px;
    cursor: pointer;
}

.nav-link:hover {
    background: #f8fafc;
    color: var(--primary);
}

.nav-link.active {
    color: var(--primary);
    background: var(--primary-light);
    font-weight: 650;
}

/* Main content */

.main {
    margin-left: 250px;
    padding: 100px 34px 40px;
    min-height: 100vh;
}

.page {
    display: none;
}

.page.active {
    display: block;
}

.page-heading {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 20px;
    margin-bottom: 25px;
}

.page-heading h1 {
    font-size: 25px;
    font-weight: 700;
    margin-bottom: 7px;
}

.page-heading p {
    color: var(--muted);
    font-size: 13px;
}

.primary-button {
    border: none;
    border-radius: 7px;
    padding: 10px 15px;
    color: white;
    background: var(--primary);
    cursor: pointer;
    font-size: 12px;
}

.primary-button:hover {
    background: #1d4ed8;
}

/* Status banner */

.status-banner {
    border: 1px solid #bbf7d0;
    background: #f0fdf4;
    padding: 15px 18px;
    border-radius: 9px;
    margin-bottom: 22px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}

.status-left {
    display: flex;
    align-items: center;
    gap: 11px;
}

.status-dot {
    width: 9px;
    height: 9px;
    background: var(--green);
    border-radius: 50%;
}

.status-title {
    font-size: 13px;
    font-weight: 650;
    color: #166534;
}

.status-description {
    color: #4b8060;
    font-size: 11px;
    margin-top: 3px;
}

.status-updated {
    color: #64748b;
    font-size: 11px;
}

/* Information cards */

.cards {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 15px;
    margin-bottom: 25px;
}

.card {
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 19px;
    background: white;
}

.card-label {
    color: var(--muted);
    font-size: 12px;
    margin-bottom: 13px;
}

.card-value {
    font-size: 21px;
    font-weight: 700;
    overflow-wrap: anywhere;
}

.card-note {
    color: #94a3b8;
    font-size: 11px;
    margin-top: 8px;
}

/* Content panels */

.panel {
    border: 1px solid var(--border);
    border-radius: 10px;
    background: white;
    margin-bottom: 22px;
}

.panel-header {
    padding: 17px 20px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.panel-header h2 {
    font-size: 14px;
}

.panel-body {
    padding: 20px;
}

.info-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 20px;
}

.info-item label {
    display: block;
    font-size: 11px;
    color: var(--muted);
    margin-bottom: 7px;
}

.info-item div {
    font-size: 13px;
    font-weight: 600;
    overflow-wrap: anywhere;
}

.table-wrap {
    overflow-x: auto;
}

table {
    border-collapse: collapse;
    width: 100%;
    font-size: 12px;
}

th, td {
    padding: 14px 18px;
    text-align: left;
    border-bottom: 1px solid #eef1f5;
    white-space: nowrap;
}

th {
    color: var(--muted);
    font-weight: 600;
    background: #fafbfd;
}

.pill {
    display: inline-block;
    padding: 5px 9px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 650;
    background: #dcfce7;
    color: #15803d;
}

.muted {
    color: var(--muted);
}

.pipeline {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}

.pipeline-step {
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 15px;
    min-width: 125px;
    text-align: center;
    font-size: 12px;
}

.pipeline-step strong {
    display: block;
    margin-bottom: 7px;
}

.pipeline-arrow {
    color: #94a3b8;
}

.empty-state {
    color: var(--muted);
    font-size: 13px;
    padding: 10px 0;
}

footer {
    color: #94a3b8;
    font-size: 11px;
    padding: 25px 0 5px;
    text-align: center;
}

@media (max-width: 1050px) {
    .cards {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 700px) {
    .sidebar {
        width: 205px;
    }

    .main {
        margin-left: 205px;
        padding: 90px 18px 30px;
    }

    .clock {
        display: none;
    }

    .header {
        padding: 0 15px;
    }

    .info-grid {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 520px) {
    .sidebar {
        position: static;
        width: 100%;
        margin-top: 66px;
        border-right: none;
        border-bottom: 1px solid var(--border);
        max-height: 240px;
    }

    .main {
        margin-left: 0;
        padding-top: 25px;
    }

    .header {
        position: absolute;
    }

    .cards {
        grid-template-columns: 1fr;
    }

    .page-heading {
        flex-direction: column;
    }
}
</style>
</head>

<body>

<!-- TOP HEADER -->

<header class="header">
    <div class="brand">
        <div class="brand-icon">☸</div>
        <span>Kubernetes Platform</span>
    </div>

    <div class="header-right">
        <span class="clock" id="clock">Loading time...</span>

        <div class="menu-container">
            <button class="icon-button" id="menuButton"
                    onclick="toggleMenu()" title="More options">
                ⋮
            </button>

            <div class="dropdown" id="topMenu">
                <button onclick="refreshDashboard()">↻ Refresh Dashboard</button>
                <button onclick="toggleFullScreen()">⛶ Full Screen</button>
                <button onclick="showPage('about', null)">ⓘ About</button>
            </div>
        </div>
    </div>
</header>


<!-- LEFT NAVIGATION -->

<aside class="sidebar">

    <div class="sidebar-label">WORKSPACE</div>

    <div class="nav-group">
        <button class="nav-topic open" onclick="toggleGroup(this)">
            <span>▦ Dashboard</span>
            <span class="arrow">›</span>
        </button>

        <div class="submenu open">
            <button class="nav-link active"
                    onclick="showPage('overview', this)">
                Overview
            </button>
            <button class="nav-link"
                    onclick="showPage('activity', this)">
                Activity
            </button>
        </div>
    </div>

    <div class="sidebar-label">INFRASTRUCTURE</div>

    <div class="nav-group">
        <button class="nav-topic" onclick="toggleGroup(this)">
            <span>☸ Kubernetes</span>
            <span class="arrow">›</span>
        </button>

        <div class="submenu">
            <button class="nav-link" onclick="showPage('pods', this)">
                Pods
            </button>
            <button class="nav-link" onclick="showPage('deployments', this)">
                Deployments
            </button>
            <button class="nav-link" onclick="showPage('services', this)">
                Services
            </button>
            <button class="nav-link" onclick="showPage('nodes', this)">
                Nodes
            </button>
        </div>
    </div>

    <div class="sidebar-label">DELIVERY</div>

    <div class="nav-group">
        <button class="nav-topic" onclick="toggleGroup(this)">
            <span>⇄ CI/CD</span>
            <span class="arrow">›</span>
        </button>

        <div class="submenu">
            <button class="nav-link" onclick="showPage('pipeline', this)">
                Pipeline
            </button>
            <button class="nav-link" onclick="showPage('releases', this)">
                Release History
            </button>
        </div>
    </div>

    <div class="sidebar-label">ADMINISTRATION</div>

    <div class="nav-group">
        <button class="nav-topic" onclick="toggleGroup(this)">
            <span>⚙ Configuration</span>
            <span class="arrow">›</span>
        </button>

        <div class="submenu">
            <button class="nav-link" onclick="showPage('settings', this)">
                Application Settings
            </button>
            <button class="nav-link" onclick="showPage('environment', this)">
                Environment
            </button>
        </div>
    </div>

    <div class="nav-group">
        <button class="nav-topic" onclick="toggleGroup(this)">
            <span>ⓘ Support</span>
            <span class="arrow">›</span>
        </button>

        <div class="submenu">
            <button class="nav-link" onclick="showPage('health', this)">
                Health Check
            </button>
            <button class="nav-link" onclick="showPage('about', this)">
                About
            </button>
        </div>
    </div>

</aside>


<!-- MAIN CONTENT -->

<main class="main">

    <!-- OVERVIEW -->

    <section class="page active" id="overview">

        <div class="page-heading">
            <div>
                <h1>Dashboard Overview</h1>
                <p>Monitor your application and Kubernetes deployment.</p>
            </div>

            <button class="primary-button"
                    onclick="refreshDashboard()">
                ↻ Refresh
            </button>
        </div>

        <div class="status-banner">
            <div class="status-left">
                <span class="status-dot" id="statusDot"></span>
                <div>
                    <div class="status-title" id="statusTitle">
                        Checking application...
                    </div>
                    <div class="status-description" id="statusDescription">
                        Contacting application health endpoint
                    </div>
                </div>
            </div>

            <span class="status-updated" id="lastUpdated">
                Last updated: --
            </span>
        </div>

        <div class="cards">

            <div class="card">
                <div class="card-label">Application Status</div>
                <div class="card-value healthy" id="appStatus">--</div>
                <div class="card-note">Live application health check</div>
            </div>

            <div class="card">
                <div class="card-label">Application Version</div>
                <div class="card-value" id="appVersion">--</div>
                <div class="card-note">Current running version</div>
            </div>

            <div class="card">
                <div class="card-label">Kubernetes Pod</div>
                <div class="card-value" id="podName">--</div>
                <div class="card-note">Serving this browser request</div>
            </div>

            <div class="card">
                <div class="card-label">Environment</div>
                <div class="card-value" id="environment">--</div>
                <div class="card-note">Application environment</div>
            </div>

        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Application Details</h2>
                <span class="pill">Live data</span>
            </div>

            <div class="panel-body">
                <div class="info-grid">

                    <div class="info-item">
                        <label>Application</label>
                        <div id="appName">--</div>
                    </div>

                    <div class="info-item">
                        <label>Kubernetes Namespace</label>
                        <div id="namespace">--</div>
                    </div>

                    <div class="info-item">
                        <label>Deployment</label>
                        <div id="deployment">--</div>
                    </div>

                    <div class="info-item">
                        <label>Service</label>
                        <div id="service">--</div>
                    </div>

                    <div class="info-item">
                        <label>Pod IP</label>
                        <div id="podIP">--</div>
                    </div>

                    <div class="info-item">
                        <label>Worker Node</label>
                        <div id="nodeName">--</div>
                    </div>

                    <div class="info-item">
                        <label>Application Uptime</label>
                        <div id="uptime">--</div>
                    </div>

                    <div class="info-item">
                        <label>Server Time (UTC)</label>
                        <div id="serverTime">--</div>
                    </div>

                </div>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>CI/CD Deployment Flow</h2>
                <span class="muted">Project architecture</span>
            </div>

            <div class="panel-body">
                <div class="pipeline">
                    <div class="pipeline-step">
                        <strong>GitHub</strong>
                        Source Code
                    </div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step">
                        <strong>Jenkins</strong>
                        CI/CD
                    </div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step">
                        <strong>AWX</strong>
                        Ansible
                    </div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step">
                        <strong>BuildKit</strong>
                        Image Build
                    </div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step">
                        <strong>Kubernetes</strong>
                        Deployment
                    </div>
                </div>
            </div>
        </div>

    </section>


    <!-- ACTIVITY -->

    <section class="page" id="activity">
        <div class="page-heading">
            <div>
                <h1>Application Activity</h1>
                <p>Recent dashboard health-check activity.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Live Health Checks</h2>
                <span class="pill">Automatic polling</span>
            </div>
            <div class="panel-body">
                <div id="activityLog" class="empty-state">
                    Waiting for the first health check...
                </div>
            </div>
        </div>
    </section>


    <!-- PODS -->

    <section class="page" id="pods">
        <div class="page-heading">
            <div>
                <h1>Pods</h1>
                <p>Information about the pod serving this request.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Current Application Pod</h2>
            </div>
            <div class="table-wrap">
                <table>
                    <thead>
                        <tr>
                            <th>Pod Name</th>
                            <th>Namespace</th>
                            <th>Pod IP</th>
                            <th>Node</th>
                            <th>Application Health</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td id="podTableName">--</td>
                            <td id="podTableNamespace">--</td>
                            <td id="podTableIP">--</td>
                            <td id="podTableNode">--</td>
                            <td><span class="pill" id="podTableStatus">Checking</span></td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>

        <p class="empty-state">
            This view shows the pod handling the current request.
            It does not yet query every pod in the Kubernetes cluster.
        </p>
    </section>


    <!-- DEPLOYMENTS -->

    <section class="page" id="deployments">
        <div class="page-heading">
            <div>
                <h1>Deployments</h1>
                <p>Application deployment configuration.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Application Deployment</h2>
            </div>
            <div class="panel-body">
                <div class="info-grid">
                    <div class="info-item">
                        <label>Deployment Name</label>
                        <div id="deploymentPage">--</div>
                    </div>
                    <div class="info-item">
                        <label>Namespace</label>
                        <div id="deploymentNamespace">--</div>
                    </div>
                    <div class="info-item">
                        <label>Application Version</label>
                        <div id="deploymentVersion">--</div>
                    </div>
                    <div class="info-item">
                        <label>Current Pod</label>
                        <div id="deploymentPod">--</div>
                    </div>
                </div>
            </div>
        </div>

        <p class="empty-state">
            Deployment replica counts and rollout history will be
            connected to the Kubernetes API in the next integration step.
        </p>
    </section>


    <!-- SERVICES -->

    <section class="page" id="services">
        <div class="page-heading">
            <div>
                <h1>Services</h1>
                <p>Application service information.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Application Service</h2>
            </div>
            <div class="panel-body">
                <div class="info-grid">
                    <div class="info-item">
                        <label>Service Name</label>
                        <div id="servicePage">--</div>
                    </div>
                    <div class="info-item">
                        <label>Namespace</label>
                        <div id="serviceNamespace">--</div>
                    </div>
                    <div class="info-item">
                        <label>Service Type</label>
                        <div>NodePort (configured in Kubernetes)</div>
                    </div>
                </div>
            </div>
        </div>
    </section>


    <!-- NODES -->

    <section class="page" id="nodes">
        <div class="page-heading">
            <div>
                <h1>Nodes</h1>
                <p>Worker node information for the current application pod.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Pod Hosting Node</h2>
            </div>
            <div class="panel-body">
                <div class="info-item">
                    <label>Node Name</label>
                    <div id="nodePage">--</div>
                </div>
            </div>
        </div>
        <p class="empty-state">
            Full cluster node status requires Kubernetes API access.
        </p>
    </section>


    <!-- PIPELINE -->

    <section class="page" id="pipeline">
        <div class="page-heading">
            <div>
                <h1>CI/CD Pipeline</h1>
                <p>Automated application delivery workflow.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Release Workflow</h2>
            </div>
            <div class="panel-body">
                <div class="pipeline">
                    <div class="pipeline-step"><strong>GitHub</strong>Code Repository</div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step"><strong>Jenkins</strong>Pipeline</div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step"><strong>AWX</strong>Job Template</div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step"><strong>BuildKit</strong>Image Build</div>
                    <span class="pipeline-arrow">→</span>
                    <div class="pipeline-step"><strong>Kubernetes</strong>Rollout</div>
                </div>
            </div>
        </div>

        <p class="empty-state">
            This is the configured workflow, not a live Jenkins build feed.
            We can integrate Jenkins and AWX APIs next.
        </p>
    </section>


    <!-- RELEASES -->

    <section class="page" id="releases">
        <div class="page-heading">
            <div>
                <h1>Release History</h1>
                <p>Current application release information.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Running Release</h2>
            </div>
            <div class="panel-body">
                <div class="info-item">
                    <label>Application Version</label>
                    <div id="releaseVersion">--</div>
                </div>
            </div>
        </div>
        <p class="empty-state">
            Historical release records will be connected to the CI/CD
            pipeline in a future integration.
        </p>
    </section>


    <!-- SETTINGS -->

    <section class="page" id="settings">
        <div class="page-heading">
            <div>
                <h1>Application Settings</h1>
                <p>Runtime application configuration.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header"><h2>Runtime Settings</h2></div>
            <div class="panel-body info-grid">
                <div class="info-item">
                    <label>Application Name</label>
                    <div id="settingsName">--</div>
                </div>
                <div class="info-item">
                    <label>Application Version</label>
                    <div id="settingsVersion">--</div>
                </div>
                <div class="info-item">
                    <label>Environment</label>
                    <div id="settingsEnvironment">--</div>
                </div>
                <div class="info-item">
                    <label>Namespace</label>
                    <div id="settingsNamespace">--</div>
                </div>
            </div>
        </div>
    </section>


    <!-- ENVIRONMENT -->

    <section class="page" id="environment">
        <div class="page-heading">
            <div>
                <h1>Environment</h1>
                <p>Environment information injected into the container.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header"><h2>Runtime Environment</h2></div>
            <div class="panel-body info-grid">
                <div class="info-item">
                    <label>Environment</label>
                    <div id="environmentPage">--</div>
                </div>
                <div class="info-item">
                    <label>Namespace</label>
                    <div id="environmentNamespace">--</div>
                </div>
                <div class="info-item">
                    <label>Pod Name</label>
                    <div id="environmentPod">--</div>
                </div>
                <div class="info-item">
                    <label>Node Name</label>
                    <div id="environmentNode">--</div>
                </div>
            </div>
        </div>
    </section>


    <!-- HEALTH -->

    <section class="page" id="health">
        <div class="page-heading">
            <div>
                <h1>Health Check</h1>
                <p>Live health status from the Flask backend.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header">
                <h2>Application Health Endpoint</h2>
                <span class="pill" id="healthPageStatus">Checking</span>
            </div>
            <div class="panel-body">
                <div class="info-item">
                    <label>Endpoint</label>
                    <div>/health</div>
                </div>
                <br>
                <div class="info-item">
                    <label>API</label>
                    <div>/api/status</div>
                </div>
            </div>
        </div>
    </section>


    <!-- ABOUT -->

    <section class="page" id="about">
        <div class="page-heading">
            <div>
                <h1>About</h1>
                <p>Application information.</p>
            </div>
        </div>

        <div class="panel">
            <div class="panel-header"><h2>Kubernetes Platform Dashboard</h2></div>
            <div class="panel-body">
                <p class="muted">
                    A Flask-based application demonstrating containerized
                    workloads, Kubernetes deployment, and automated
                    CI/CD using GitHub, Jenkins, AWX, Ansible and BuildKit.
                </p>
                <br>
                <div class="info-item">
                    <label>Created by</label>
                    <div>NareshBabu</div>
                </div>
            </div>
        </div>
    </section>


    <footer>
        Kubernetes Platform Dashboard · Flask Application
    </footer>

</main>


<script>

// --------------------------------------------------
// Navigation
// --------------------------------------------------

function toggleGroup(button) {
    button.classList.toggle("open");

    const submenu = button.nextElementSibling;
    submenu.classList.toggle("open");
}

function showPage(pageId, clickedLink) {
    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    const selectedPage = document.getElementById(pageId);

    if (selectedPage) {
        selectedPage.classList.add("active");
    }

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
    });

    if (clickedLink) {
        clickedLink.classList.add("active");
    }

    document.getElementById("topMenu").classList.remove("show");
}


// --------------------------------------------------
// Three-dot menu
// --------------------------------------------------

function toggleMenu() {
    document.getElementById("topMenu").classList.toggle("show");
}

document.addEventListener("click", function(event) {
    const menu = document.querySelector(".menu-container");

    if (!menu.contains(event.target)) {
        document.getElementById("topMenu").classList.remove("show");
    }
});


// --------------------------------------------------
// Header clock
// --------------------------------------------------

function updateClock() {
    document.getElementById("clock").textContent =
        new Date().toLocaleString();
}

setInterval(updateClock, 1000);
updateClock();


// --------------------------------------------------
// Full screen
// --------------------------------------------------

function toggleFullScreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen?.();
    } else {
        document.exitFullscreen?.();
    }

    document.getElementById("topMenu").classList.remove("show");
}


// --------------------------------------------------
// Activity history
// --------------------------------------------------

let activityEntries = [];

function addActivity(message, successful) {
    const now = new Date().toLocaleTimeString();

    activityEntries.unshift({
        time: now,
        message: message,
        successful: successful
    });

    activityEntries = activityEntries.slice(0, 10);

    const log = document.getElementById("activityLog");
    log.innerHTML = "";

    activityEntries.forEach(entry => {
        const row = document.createElement("div");
        row.style.padding = "12px 0";
        row.style.borderBottom = "1px solid #eef1f5";

        const status = document.createElement("strong");
        status.textContent = entry.successful ? "● Healthy  " : "● Error  ";
        status.style.color = entry.successful ? "#16a34a" : "#dc2626";

        const messageText = document.createElement("span");
        messageText.textContent = entry.message + " — " + entry.time;
        messageText.style.color = "#475569";

        row.appendChild(status);
        row.appendChild(messageText);
        log.appendChild(row);
    });
}


// --------------------------------------------------
// Live application status
// --------------------------------------------------

function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent =
            value === null || value === undefined || value === ""
                ? "Not configured"
                : value;
    }
}

function formatUptime(seconds) {
    const days = Math.floor(seconds / 86400);
    const hours = Math.floor((seconds % 86400) / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;

    return `${days}d ${hours}h ${minutes}m ${secs}s`;
}

async function refreshDashboard() {
    const statusTitle = document.getElementById("statusTitle");
    const statusDescription = document.getElementById("statusDescription");
    const statusDot = document.getElementById("statusDot");

    try {
        const response = await fetch("/api/status", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Health API returned HTTP " + response.status);
        }

        const data = await response.json();

        setText("appStatus", data.status);
        setText("appVersion", data.version);
        setText("podName", data.pod_name);
        setText("environment", data.environment);

        setText("appName", data.application);
        setText("namespace", data.namespace);
        setText("deployment", data.deployment);
        setText("service", data.service);
        setText("podIP", data.pod_ip);
        setText("nodeName", data.node_name);
        setText("uptime", formatUptime(data.uptime_seconds));
        setText("serverTime", data.server_time);

        setText("podTableName", data.pod_name);
        setText("podTableNamespace", data.namespace);
        setText("podTableIP", data.pod_ip);
        setText("podTableNode", data.node_name);
        setText("podTableStatus", data.status);

        setText("deploymentPage", data.deployment);
        setText("deploymentNamespace", data.namespace);
        setText("deploymentVersion", data.version);
        setText("deploymentPod", data.pod_name);

        setText("servicePage", data.service);
        setText("serviceNamespace", data.namespace);

        setText("nodePage", data.node_name);
        setText("releaseVersion", data.version);

        setText("settingsName", data.application);
        setText("settingsVersion", data.version);
        setText("settingsEnvironment", data.environment);
        setText("settingsNamespace", data.namespace);

        setText("environmentPage", data.environment);
        setText("environmentNamespace", data.namespace);
        setText("environmentPod", data.pod_name);
        setText("environmentNode", data.node_name);

        setText("healthPageStatus", data.status);

        statusTitle.textContent = "Application is healthy";
        statusDescription.textContent =
            "The Flask backend is responding successfully.";

        statusDot.style.background = "#16a34a";

        document.getElementById("lastUpdated").textContent =
            "Last updated: " + new Date().toLocaleTimeString();

        addActivity(
            "Application health check successful",
            true
        );

    } catch (error) {
        setText("appStatus", "Unavailable");
        setText("healthPageStatus", "Unavailable");

        statusTitle.textContent = "Application health check failed";
        statusDescription.textContent = error.message;

        statusDot.style.background = "#dc2626";

        addActivity(
            "Application health check failed: " + error.message,
            false
        );
    }
}


// Initial load and automatic refresh every five seconds

refreshDashboard();

setInterval(refreshDashboard, 5000);

</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
