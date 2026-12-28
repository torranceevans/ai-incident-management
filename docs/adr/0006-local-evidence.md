# ADR 0006 — Local ingestion and transactional incident history

Release 1 applies the approved PostgreSQL and modular backend decisions.
Project-owned PostgreSQL uses a private Unix socket with owner-only filesystem
permissions. The system cluster stays separate. SQL migrations run in filename
order in individual transactions and must be safe to repeat. Production roles,
migration rollback, backup and remote access are outside this local demonstration.

The operator selects a completed lab directory. Accept only three regular JSONL
files, at most 2 MiB each, 4096 bytes per event, 1000 correlations per run and
12 spans per trace. Reject unsupported shapes and partial lines. UTC timestamps
come from the sources. Duration metrics have five possible keys per trace.
These derived observations omit full OpenTelemetry instrumentation.

A failed dependency takes precedence over successful dependency latency of
at least 200 ms. Classify failures high and latency medium. This threshold fits
the lab's 250 ms delay and may misclassify a busy host. Coalesce by dependency,
symptom and UTC minute while active. Minute boundaries can split a burst.
Serialize duplicate deliveries by correlation ID. Persist each trace, incident
and initial timeline entry together. Replays with changed evidence are errors.
Keep observations and transition history append-only. Lock an incident row for
open → investigating → resolved. Reopening requires a new incident.
Detail returns the first 20 correlations. The list shows the 100 newest incidents.

A streaming collector and sliding windows would require watermark and out-of-order
policies. The finite completed-run boundary keeps retries and evaluation reproducible.
Review this choice before continuous ingestion.
