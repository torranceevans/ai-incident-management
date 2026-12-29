import os
import socket
import subprocess
import sys
from pathlib import Path
from time import monotonic, sleep

import httpx
from fastapi.testclient import TestClient

from incident_intelligence.demo import main as seed
from incident_intelligence.main import create_app

ROOT = Path(__file__).resolve().parents[2]


def test_browser() -> None:
    assert os.getenv("INCIDENT_TEST_DB") == "1"
    seed()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        origin = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "incident_intelligence.main:create_app",
                "--factory",
                "--fd",
                str(sock.fileno()),
                "--no-access-log",
                "--log-level",
                "warning",
            ],
            pass_fds=(sock.fileno(),),
            stdout=subprocess.DEVNULL,
        )
        try:
            until = monotonic() + 20
            with httpx.Client(timeout=1, trust_env=False) as client:
                while monotonic() < until:
                    try:
                        if client.get(origin + "/health").status_code == 200:
                            break
                    except httpx.HTTPError:
                        sleep(0.1)
                else:
                    raise RuntimeError("API not ready")
            subprocess.run(
                ["node", "browser.mjs", origin], cwd=ROOT / "console", check=True, timeout=100
            )
        finally:
            server.terminate()
            try:
                server.wait(timeout=8)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()


def test_public_boundary() -> None:
    with TestClient(create_app()) as client:
        assert client.get("/health", headers={"Host": "untrusted.invalid"}).status_code == 400
        assert (
            client.post(
                "/api/incidents", json={}, headers={"Origin": "https://untrusted.invalid"}
            ).status_code
            == 403
        )
        assert client.post("/api/incidents", content=b"x" * 3000).status_code == 413
        assert client.post("/api/incidents", content="text").status_code == 403
        assert client.get("/evaluation/s02/ground_truth.json").status_code == 404
