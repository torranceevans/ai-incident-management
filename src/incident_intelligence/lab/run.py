"""Run three independent localhost Uvicorn processes with reproducible controls."""

import os
import socket
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic, sleep
from typing import NamedTuple

import httpx

from incident_intelligence.lab.control import control_dir, reset

FACTORIES = {
    "inventory": "incident_intelligence.lab.downstream:create_inventory_app",
    "payment": "incident_intelligence.lab.downstream:create_payment_app",
    "order": "incident_intelligence.lab.order:create_order_app",
}


class Ports(NamedTuple):
    order: int = 8001
    inventory: int = 8002
    payment: int = 8003


def url(port: int) -> str:
    return f"http://127.0.0.1:{port}"


def check_ports(ports: Ports) -> None:
    if len(set(ports)) != 3:
        raise ValueError("Lab ports must be distinct")
    for port in ports:
        with socket.socket() as probe:
            # Match Uvicorn on POSIX so TIME_WAIT does not block a lab restart.
            if os.name == "posix":
                probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            probe.bind(("127.0.0.1", port))


def wait_until_ready(
    processes: dict[str, subprocess.Popen[bytes]], ports: Ports, evidence: Path
) -> None:
    # Three cold Python imports can exceed 15 s on a busy two-core host.
    # This only bounds initial readiness. Order deadlines stay independent.
    end = monotonic() + 60
    with httpx.Client(timeout=0.5, trust_env=False) as client:
        while monotonic() < end:
            ready = True
            for service, process in processes.items():
                if process.poll() is not None:
                    error_log = evidence / f"{service}.stderr"
                    raise RuntimeError(f"{service} stopped; inspect {error_log}")
                try:
                    response = client.get(url(getattr(ports, service)) + "/health")
                    ready = (
                        ready
                        and response.status_code == 200
                        and response.json()
                        == {
                            "status": "ok",
                            "service": service,
                        }
                    )
                except (httpx.HTTPError, ValueError):
                    ready = False
            if ready:
                return
            sleep(0.2)
    raise RuntimeError(f"Lab startup timed out; inspect {evidence}")


@contextmanager
def running_lab(
    ports: Ports, controls: Path, evidence: Path
) -> Iterator[dict[str, subprocess.Popen[bytes]]]:
    """Own only the processes we launch; always clean up on exit or startup failure."""
    check_ports(ports)
    evidence.mkdir(parents=True, exist_ok=False)
    reset(controls)
    environment = os.environ.copy()
    environment.pop("OPENAI_API_KEY", None)
    environment.update(
        {
            "LAB_CONTROL_DIR": str(controls.resolve()),
            "LAB_INVENTORY_URL": url(ports.inventory),
            "LAB_PAYMENT_URL": url(ports.payment),
        }
    )
    processes: dict[str, subprocess.Popen[bytes]] = {}
    try:
        for service, factory in FACTORIES.items():
            with (
                (evidence / f"{service}.jsonl").open("wb") as stdout,
                (evidence / f"{service}.stderr").open("wb") as stderr,
            ):
                processes[service] = subprocess.Popen(
                    [
                        sys.executable,
                        "-m",
                        "uvicorn",
                        factory,
                        "--factory",
                        "--host",
                        "127.0.0.1",
                        "--port",
                        str(getattr(ports, service)),
                        "--no-access-log",
                        "--log-level",
                        "warning",
                        "--timeout-graceful-shutdown",
                        "3",
                    ],
                    env=environment,
                    stdout=stdout,
                    stderr=stderr,
                )
        wait_until_ready(processes, ports, evidence)
        yield processes
    finally:
        for process in processes.values():
            if process.poll() is None:
                process.terminate()
        for process in processes.values():
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def main() -> None:
    evidence = Path(".lab-evidence") / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    ports = Ports()
    try:
        with running_lab(ports, control_dir(), evidence) as processes:
            print(f"Lab ready: {url(ports.order)}/docs; evidence: {evidence}", flush=True)
            print(
                "Ctrl+C stops all three services. Use a second terminal for controls.",
                flush=True,
            )
            while True:
                for service, process in processes.items():
                    if process.poll() is not None:
                        raise RuntimeError(f"{service} exited; inspect {evidence}")
                sleep(0.25)
    except KeyboardInterrupt:
        print("Lab stopped.")


if __name__ == "__main__":
    main()
