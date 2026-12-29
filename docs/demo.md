# Demonstration and operational runbook

## Clean local setup

Use a Git checkout on Linux as a regular user. The tested Debian 13 environment
has Bash, Git, util-linux, Python 3.13.5, uv 0.13.15, PostgreSQL 17 server
and client tools (including pg_config), postgresql-17-pgvector, Node.js 20,
npm 9 and chromium-headless-shell. Set CHROMIUM_PATH to an equivalent installed
Chromium executable if needed. Use a short absolute checkout path for Unix
sockets. Initial dependency installation requires registry access or caches.
No API keys, personal data, customer logs or external inference are needed.

```bash
./scripts/verify.sh
./scripts/db.sh start
uv run --locked python -m incident_intelligence.demo
INCIDENT_PROVIDER=offline uv run --locked uvicorn incident_intelligence.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

The verifier synchronizes Python, installs locked npm packages, builds the UI
and exercises a disposable database. The second command starts a separate
persistent project cluster and reapplies idempotent migrations. The demo indexes
the approved corpus and sends one healthy and four faulty orders over loopback.
Its three service processes stop before the command returns. Only the API and
private database stay running for browsing. Use a fresh database for independent
counts. Reruns preserve prior incidents and may group repeats in the same minute.

## Optional OpenAI credential setup

The offline workflow needs no OpenAI key. Saving one leaves the deterministic
and Ollama paths unchanged. This is credential preparation only. No OpenAI
requests, permission checks or billing operations run.

On this Debian desktop, the setup command uses `zenity` for masked
entry and `libsecret-tools` with a running Secret Service keyring. From the
checkout after locked setup, use these commands for rotation and a local check.

```bash
.venv/bin/python -I -m incident_intelligence.core.openai_key store
.venv/bin/python -I -m incident_intelligence.core.openai_key check
```

Enter the key only in the desktop prompt. Saving replaces the project entry
in the current user's keyring. The check verifies local availability and
format only. The keyring can be accessed by other trusted processes running
as the same desktop user. Remove the entry through the desktop keyring manager
when retiring it. Revoke compromised credentials with the provider.

For externally managed environments, inject `OPENAI_API_KEY` into the backend
process only. An explicit environment value takes precedence over a local
`.env` value, followed by the desktop keyring on explicit credential lookup.
An invalid override fails the check. Prefer the keyring to plaintext storage.
Never put keys in command arguments, shell history, chat, frontend settings,
logs, Git or the tracked `.env.example` file.

## Live mode and budget

OpenAI is the primary live provider. After explicit spending authorization
and credential setup, use the same API launch command with
`INCIDENT_PROVIDER=live` instead of `offline`. The console shows a charge
warning before an investigation. Check the model label, tokens, estimate
and links in the saved report. Switching modes never changes an existing
report. Starting the server alone makes no model call. The console sends
a request only when an operator initiates an investigation.

Keep the workstation and its local clients trusted. Only use the supplied
synthetic data. Read [ADR 0008](adr/0008-openai-responses.md) before sending
any evidence. The shared, per-user ledger is
`~/.local/state/ai-incident-management/openai-r1.sqlite3`. It survives demo
resets. Each request reserves USD 0.025 including failures. A report takes
one request or two if the first analysis fails validation. The limit is
32 attempts with no automatic reset. Stop on 429 and review the ledger
and provider usage with the owner before any new spending allocation.
Never clear the ledger to bypass a limit.

For separately approved paid verification on a provisioned checkout, the
following commands use disposable databases. The first requests eight
live reports plus eight deterministic baselines. The second requests four
live reports through Chromium. Both require remaining budget for retries
and print synthetic evaluation details. The release workstation has only
one unused reservation after acceptance, insufficient for another full run.

```bash
.venv/bin/python -I evaluation/live.py --paid
.venv/bin/python -I tests/integration/test_console.py --paid
```

## A five-minute investigation

1. Open http://127.0.0.1:8000/ and compare the terminal results. The healthy
   order returned 201 without an incident. Slow inventory also returned 201,
   yet exceeded the lab's dependency duration threshold.
2. Filter by timeout. Select the payment timeout and expand the observed
   requests. Contrast the order 504 with the late payment 200 under one trace.
   Explain why that 200 does not prove client receipt.
3. Run an investigation. Confirm **Offline · deterministic** for the free demo or the OpenAI model for live mode. Compare two
   unconfirmed hypotheses and follow a supporting evidence link. Inspect the
   missing inputs, read-only checks and cited runbook section. Distinguish
   source observations from generated explanations.
4. Acknowledge, reload, check the saved report and resolve the incident.
   This changes incident state only. No remediation executes.
5. Compare the schema failure with a service outage, then inspect
   [evaluation results](ai-evaluation.md) and the verifier's EVALUATION line.

## Operating and recovering

- Stop the foreground API with Ctrl+C. Run `./scripts/db.sh stop` to stop the
  project database. The ignored .incident-db directory retains synthetic data.
  Never point the scripts at a business or system database.
- For manual control use the [lab guide](incident-lab.md). Stop the lab before
  importing. Run `uv run --locked python -m incident_intelligence.detection .lab-evidence/RUN`
  with its actual run directory. Run `uv run --locked python -m incident_intelligence.knowledge`
  to rebuild the curated index. Refresh the console after ingestion.
- A rejected run may contain an incomplete line, oversized file, unsupported
  event or conflicting replay. Preserve it for debugging. Capture a new run.
  Each correlation commits independently. Replaying identical records is safe.
- If startup fails, check PostgreSQL binary and extension versions, private
  directory permissions, Unix socket path length and project server log.
  A 200 on /health checks the API process only. Check /api/incidents separately.
  No backup or restore guarantee is offered.
- A 409 means an invalid lifecycle action. Refresh before retrying. For a 502
  investigation failure, check the approved corpus and provider availability.
  The most recent successful report remains available. No automatic fallback.
- Leave INCIDENT_LOCAL_MODEL unset for the verified demonstration. Only after
  authorization, use `INCIDENT_PROVIDER=ollama` with `INCIDENT_LOCAL_MODEL`
  naming an installed local model. The Ollama adapter uses 127.0.0.1:11434 only. Do not use cloud-backed
  models. Record an actual live smoke and evaluate its output separately.
- The verifier may be used directly as a CI smoke command on a provisioned
  Linux runner. No hosted workflow or public deployment was executed.
