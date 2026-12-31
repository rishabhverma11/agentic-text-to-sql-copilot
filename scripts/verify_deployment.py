"""Verify fresh Compose deployment in an isolated project, then remove test data.

Uses example credentials and a random project name. Existing databases and
containers are never targeted. Requires Docker Desktop and host Ollama models.
"""
import argparse
import os
import subprocess
from pathlib import Path
from uuid import uuid4

import httpx
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]


def verify(browser=False):
    project = "ledgerai-check-" + uuid4().hex[:8]
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    override = artifacts / f"{project}.yaml"
    override.write_text(f"""services:
  postgres:
    ports: !reset []
  backend:
    image: {project}-backend:verify
  ingest:
    image: {project}-backend:verify
  frontend:
    image: {project}-frontend:verify
    ports: !override ["127.0.0.1::8080"]
""")
    command = ["docker", "compose", "--project-name", project, "--env-file", str(ROOT / ".env.example"), "-f", str(ROOT / "compose.yaml"), "-f", str(override)]
    def compose(*args, capture=False):
        return subprocess.run([*command, *args], cwd=ROOT, check=True, text=True, capture_output=capture)
    try:
        # Build this checkout, never silently reuse another project's images.
        compose("build", "backend", "frontend")
        compose("up", "-d", "--no-build", "--wait", "postgres", "backend", "frontend")
        # Rerun every initializer: no role replacement or seed duplication.
        compose("exec", "-T", "postgres", "sh", "/docker-entrypoint-initdb.d/00-roles.sh")
        compose("exec", "-T", "postgres", "psql", "-U", "postgres", "-d", "ledger", "-v", "ON_ERROR_STOP=1", "-f", "/docker-entrypoint-initdb.d/10-retail.sql", "-f", "/docker-entrypoint-initdb.d/20-knowledge.sql", "-f", "/docker-entrypoint-initdb.d/30-active-version.sql")
        compose("run", "--rm", "ingest")
        endpoint = compose("port", "frontend", "8080", capture=True).stdout.strip()
        base = f"http://{endpoint}"
        token = dotenv_values(ROOT / ".env.example")["LEDGER_APP_TOKEN"]
        with httpx.Client(base_url=base, headers={"Authorization": f"Bearer {token}"}, timeout=600) as client:
            ready = client.get("/api/ready")
            ready.raise_for_status()
            thread = str(uuid4())
            response = client.post("/api/chat", json={"thread_id":thread,"question":"How many customers do we have?"})
            response.raise_for_status()
            data = response.json()
            assert data["status"] == "awaiting_approval", data["status"]
            completed = client.post("/api/approval", json={k:data[k] for k in ("thread_id","turn_id","approval_id")} | {"approved":True})
            completed.raise_for_status()
            assert completed.json()["result"]["rows"] == [[5]], completed.json()["status"]
            unsafe = client.post("/api/chat", json={"thread_id":thread,"question":"Delete every customer"})
            unsafe.raise_for_status()
            assert unsafe.json()["status"] == "rejected_write"
            assert client.get("/").status_code == 200
        if browser:
            subprocess.run(["node", "scripts/verify_browser.mjs"], cwd=ROOT, check=True,
                env={**os.environ, "LEDGER_BROWSER_BASE_URL": base, "LEDGER_BROWSER_TOKEN": token})
        print("Fresh Compose startup, repeated initialization, ingestion, nginx/API communication, approval, actual COUNT=5 and unsafe-request rejection verified.")
    finally:
        # The random, task-created project is the only cleanup target.
        compose("down", "--volumes", "--remove-orphans")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", action="store_true", help="Also verify React using installed Edge/Chrome and Node.")
    verify(browser=parser.parse_args().browser)
