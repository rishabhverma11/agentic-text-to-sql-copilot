"""Check the optional gateway locally. No cloud, host ports or real app data.

Requires Docker and the configured Caddy/Python images. HTTP smoke checks do
not verify public DNS, certificates, renewal or a cloud provider's firewall.
"""
import json
import os
from pathlib import Path
import subprocess
import time
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
LABEL = "copilot.gateway-verification"


def docker(*args, env=None):
    result = subprocess.run(["docker", *args], cwd=ROOT, env=env,
        check=True, capture_output=True, text=True)
    return result.stdout.strip()


def check_config():
    env = {**os.environ, "DEMO_DOMAIN": "copilot.example.com", "LEDGER_RATE_LIMIT": "7"}
    config = json.loads(docker("compose", "--env-file", ".env.example",
        "-f", "compose.yaml", "-f", "compose.local.yaml", "-f", "compose.public.yaml",
        "config", "--format", "json", env=env))
    services = config["services"]
    for name in ("postgres", "ollama", "backend", "frontend", "model-setup", "ingest"):
        assert not services[name].get("ports"), f"Unexpected host port: {name}"
    assert {int(port["published"]) for port in services["gateway"]["ports"]} == {80, 443}
    assert services["backend"]["environment"]["OLLAMA_URL"] == "http://ollama:11434"
    assert services["backend"]["environment"]["LEDGER_RATE_LIMIT"] == "7"
    assert "KNOWLEDGE_WRITE_URL" not in services["backend"]["environment"]
    assert services["backend"]["depends_on"]["ingest"]["condition"] == "service_completed_successfully"
    assert services["ingest"]["depends_on"]["model-setup"]["condition"] == "service_completed_successfully"
    print("PASS merged ports, internal model URL, environment controls and ingestion dependencies")
    return services["gateway"]["image"]


SERVER = """
from http.server import BaseHTTPRequestHandler, HTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        allowed = self.headers.get('Authorization') == 'Bearer gateway-test-fixture'
        self.send_response(200 if allowed else 401)
        self.end_headers()
        self.wfile.write(b'fixture proxy passed' if allowed else b'unauthorized')
    def log_message(self, *args):
        pass
HTTPServer(('0.0.0.0', 8080), Handler).serve_forever()
"""


def request_from_frontend(frontend, expected, *, authenticated=True, spoof=False):
    code = f"""
import urllib.request, urllib.error
headers = {{'Host': 'localhost'}}
if {authenticated!r}: headers['Authorization'] = 'Bearer gateway-test-fixture'
if {spoof!r}: headers['X-Forwarded-For'] = '127.0.0.1'
try:
    response = urllib.request.urlopen(urllib.request.Request('http://gateway/', headers=headers), timeout=5)
    status = response.status
except urllib.error.HTTPError as error:
    status = error.code
assert status == {expected}, status
"""
    docker("exec", frontend, "python", "-c", code)


def wait_for_gateway(gateway):
    for _ in range(30):
        try:
            docker("exec", gateway, "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:2019/config/")
            return
        except subprocess.CalledProcessError:
            time.sleep(0.2)
    raise RuntimeError("Local test gateway did not become healthy.")


def remove_container(name, run_id):
    existing = docker("ps", "-aq", "--filter", f"name=^{name}$")
    if existing:
        details = json.loads(docker("inspect", name))[0]
        assert details["Config"]["Labels"].get(LABEL) == run_id
        docker("rm", "-f", "-v", name)


def main():
    image = check_config()
    docker("run", "--rm", "-e", "DEMO_DOMAIN=copilot.example.com",
        "-e", "DEMO_ALLOWED_CIDRS=127.0.0.1/32 ::1/128",
        "--mount", f"type=bind,source={ROOT / 'deploy/Caddyfile'},target=/etc/caddy/Caddyfile,readonly",
        image, "caddy", "validate", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile")
    print("PASS public-hostname Caddy configuration validation (no certificate request)")
    run_id = uuid4().hex[:12]
    network = f"copilot-gateway-{run_id}"
    frontend, gateway = f"{network}-frontend", f"{network}-gateway"
    docker("network", "create", "--label", f"{LABEL}={run_id}", network)
    try:
        docker("run", "-d", "--name", frontend, "--label", f"{LABEL}={run_id}",
            "--network", network, "--network-alias", "frontend", "python:3.12-alpine",
            "python", "-c", SERVER)
        details = json.loads(docker("inspect", frontend))[0]
        frontend_ip = details["NetworkSettings"]["Networks"][network]["IPAddress"]
        for allowed in ("127.0.0.1/32", f"{frontend_ip}/32"):
            docker("run", "-d", "--name", gateway, "--label", f"{LABEL}={run_id}",
                "--network", network, "--network-alias", "gateway",
                "-e", "DEMO_DOMAIN=http://localhost", "-e", f"DEMO_ALLOWED_CIDRS={allowed}",
                "--mount", f"type=bind,source={ROOT / 'deploy/Caddyfile'},target=/etc/caddy/Caddyfile,readonly", image)
            wait_for_gateway(gateway)
            if allowed == "127.0.0.1/32":
                request_from_frontend(frontend, 403)
                request_from_frontend(frontend, 403, spoof=True)
                print("PASS denied peer remains 403 even with forged X-Forwarded-For")
            else:
                request_from_frontend(frontend, 200)
                request_from_frontend(frontend, 401, authenticated=False)
                print("PASS allowed peer proxies successfully and preserves Bearer authentication")
            details = json.loads(docker("inspect", gateway))[0]
            assert not details["HostConfig"].get("PortBindings")
            remove_container(gateway, run_id)
    finally:
        for name in (gateway, frontend):
            remove_container(name, run_id)
        details = json.loads(docker("network", "inspect", network))[0]
        assert details["Labels"].get(LABEL) == run_id
        docker("network", "rm", network)
    print("PASS cleaned only labeled temporary containers/network; no host ports or app data used")


if __name__ == "__main__":
    main()
