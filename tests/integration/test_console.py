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
    run_browser(paid=False)


def run_browser(*, paid: bool) -> None:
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
            command = ["node", "browser.mjs", origin]
            if paid:
                command.append("--paid")
            browser_env = os.environ.copy()
            browser_env.pop("OPENAI_API_KEY", None)
            # Live mode runs four sequential requests with a 45 s deadline each.
            subprocess.run(
                command,
                cwd=ROOT / "console",
                check=True,
                timeout=280 if paid else 100,
                env=browser_env,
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


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    if sys.argv[1:] != ["--paid"]:
        raise SystemExit("Direct browser verification requires explicit --paid")
    os.environ["INCIDENT_PROVIDER"] = "live"
    with TemporaryDirectory() as work:
        os.environ["INCIDENT_DB_DIR"] = work + "/db"
        script = ROOT / "scripts/db.sh"
        try:
            subprocess.run([script, "start"], check=True)
            run_browser(paid=True)
            from incident_intelligence.incidents import detail, listing
            from incident_intelligence.investigate import analyze, latest, prepare
            from incident_intelligence.provider import validate

            for entry in listing():
                incident = detail(entry.id)
                stored = latest(entry.id)
                assert stored and stored.audit.provider == "openai"
                _observations, _sources, context = prepare(incident, True, live=True)
                validate(stored.analysis, context)
                baseline = analyze(incident)
                print("Case", entry.symptom, context.model_dump_json())
                print("Baseline", baseline.elapsed_ms, baseline.analysis.model_dump_json())
                print("OpenAI", stored.elapsed_ms, stored.analysis.model_dump_json())
        finally:
            subprocess.run([script, "stop"], check=True)
