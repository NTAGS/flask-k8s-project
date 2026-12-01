
from flask import Flask, render_template_string
import socket
import os

app = Flask(__name__)

# Read configuration injected through Kubernetes ConfigMap
APP_VERSION = os.environ.get("APP_VERSION", "local-dev")
GREETING_MESSAGE = os.environ.get("GREETING_MESSAGE", "Hello, world!")
APP_ENVIRONMENT = os.environ.get("APP_ENVIRONMENT", "Kubernetes")
APP_NAME = "Flask Kubernetes Platform"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Flask Kubernetes Dashboard</title>

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI",
                         sans-serif;
            background: #0b1120;
            color: #e5e7eb;
            min-height: 100vh;
        }

        header {
            background: #111c31;
            padding: 22px 7%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid #263449;
        }

        .brand {
            font-size: 21px;
            font-weight: 700;
            color: #ffffff;
        }

        .brand span {
            color: #38bdf8;
        }

        .status {
            color: #4ade80;
            font-size: 13px;
            font-weight: 600;
        }

        .container {
            max-width: 1150px;
            margin: 55px auto;
            padding: 0 25px;
        }

        .hero {
            margin-bottom: 38px;
        }

        .hero h1 {
            font-size: clamp(28px, 5vw, 42px);
            margin-bottom: 12px;
            color: #ffffff;
        }

        .hero h1 span {
            color: #38bdf8;
        }

        .hero p {
            color: #94a3b8;
            font-size: 16px;
            line-height: 1.7;
        }

        .welcome {
            background: linear-gradient(120deg, #172d4d, #123b5b);
            border: 1px solid #285477;
            border-radius: 16px;
            padding: 28px;
            margin-bottom: 30px;
        }

        .welcome h2 {
            color: #7dd3fc;
            margin-bottom: 10px;
        }

        .welcome p {
            color: #dbeafe;
            line-height: 1.7;
        }

        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
        }

        .card {
            background: #151f32;
            border: 1px solid #29384f;
            border-radius: 14px;
            padding: 25px;
            transition: transform 0.2s, border-color 0.2s;
        }

        .card:hover {
            transform: translateY(-4px);
            border-color: #38bdf8;
        }

        .card .icon {
            font-size: 25px;
            margin-bottom: 18px;
        }

        .card h3 {
            color: #94a3b8;
            font-size: 14px;
            font-weight: 500;
            margin-bottom: 12px;
        }

        .card .value {
            color: #ffffff;
            font-size: 18px;
            font-weight: 650;
            overflow-wrap: anywhere;
        }

        .healthy {
            color: #4ade80 !important;
        }

        footer {
            text-align: center;
            padding: 35px 15px;
            margin-top: 55px;
            border-top: 1px solid #263449;
            color: #64748b;
            font-size: 13px;
        }

        @media (max-width: 600px) {
            header {
                padding: 18px 20px;
            }

            .container {
                margin-top: 35px;
            }
        }
    </style>
</head>

<body>

<header>
    <div class="brand">☸ <span>Kubernetes</span> Platform</div>
    <div class="status">● APPLICATION RUNNING</div>
</header>

<main class="container">

    <section class="hero">
        <h1>Flask <span>Application Dashboard</span></h1>
        <p>
            Welcome to the containerized application running on
            your Kubernetes cluster.
        </p>
    </section>

    <section class="welcome">
        <h2>{{ greeting }}</h2>
        <p>
            Created by <strong>SureshBabu</strong>.
            This application demonstrates container deployment,
            Kubernetes orchestration and automated CI/CD.
        </p>
    </section>

    <section class="cards">

        <div class="card">
            <div class="icon">🚀</div>
            <h3>Application Status</h3>
            <div class="value healthy">Healthy</div>
        </div>

        <div class="card">
            <div class="icon">☸️</div>
            <h3>Kubernetes Pod</h3>
            <div class="value">{{ hostname }}</div>
        </div>

        <div class="card">
            <div class="icon">📦</div>
            <h3>Application Version</h3>
            <div class="value">{{ version }}</div>
        </div>

        <div class="card">
            <div class="icon">🌐</div>
            <h3>Environment</h3>
            <div class="value">{{ environment }}</div>
        </div>

    </section>

</main>

<footer>
    Flask Kubernetes Platform | Powered by Docker, BuildKit,
    Ansible, AWX and Kubernetes
</footer>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(
        HTML_TEMPLATE,
        hostname=socket.gethostname(),
        version=APP_VERSION,
        greeting=GREETING_MESSAGE,
        environment=APP_ENVIRONMENT
    )


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
