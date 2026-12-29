"""Generate synthetic requests with real workers, then ingest only service observations."""

import socket
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, sleep
from uuid import UUID

import httpx

from incident_intelligence.detection import ingest
from incident_intelligence.knowledge import index_books
from incident_intelligence.lab.control import reset, set_mode
from incident_intelligence.lab.run import Ports, running_lab, url
from incident_intelligence.telemetry import Trace, read_run


def scenarios() -> Iterator[tuple[int, Trace]]:
    with TemporaryDirectory() as tmp:
        controls, evidence = Path(tmp) / "control", Path(tmp) / "logs"
        with ExitStack() as stack:
            sockets = [stack.enter_context(socket.socket()) for _ in range(3)]
            for sock in sockets:
                sock.bind(("127.0.0.1", 0))
            ports = Ports(*(sock.getsockname()[1] for sock in sockets))
        results = []
        with (
            running_lab(ports, controls, evidence),
            httpx.Client(trust_env=False, timeout=5) as client,
        ):
            for service, mode in [
                ("inventory", "healthy"),
                ("inventory", "unavailable"),
                ("payment", "timeout"),
                ("payment", "malformed"),
                ("inventory", "slow"),
            ]:
                reset(controls)
                set_mode(controls, service, mode)
                response = client.post(
                    url(ports.order) + "/orders", json={"sku": "LAB-WIDGET", "quantity": 2}
                )
                results.append((response.status_code, UUID(response.headers["X-Correlation-ID"])))
            # Allow the late payment handler to emit its completion before closing.
            sleep(1)
        traces = {trace.cid: trace for trace in read_run(evidence)}
        for status, cid in results:
            yield status, traces[cid]


def main() -> None:
    index_books()
    for status, trace in scenarios():
        start = perf_counter()
        key = ingest(trace)
        print(
            "HTTP",
            status,
            "correlation",
            trace.cid,
            "incident",
            key,
            "ingest ms",
            round((perf_counter() - start) * 1000, 2),
        )


if __name__ == "__main__":
    main()
