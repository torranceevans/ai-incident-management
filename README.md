# AI Incident Management & Engineering Intelligence

An order returns **504**. Payment later records **200**. Did the customer pay?
This local investigation console connects the two service records, surfaces what
remains unknown and links competing explanations to evidence and runbooks.

![Synthetic payment timeout investigation showing service observations, alternatives and citations](docs/console.png)

**Release 1 · verified synthetic showcase.** OpenAI is the primary
live provider. The four synthetic faults were investigated through Chromium
using GPT-5.4 mini and the Responses API. The default demo runs offline
without credentials. The clean regression run passed 67 tests with 91% Python
statement coverage. Ollama remains optional and mock-tested. No remediation
is executed.

## Try the incident workflow

Use a regular user on Linux with Git, Bash, util-linux, Python 3.13.5, uv,
PostgreSQL 17 server/client with pgvector, Node.js 20, npm and Chromium headless
shell. See the [demo and operational runbook](docs/demo.md) for prerequisites,
recovery and shutdown. From a short checkout path with both provider variables unset:

```bash
./scripts/verify.sh
./scripts/db.sh start
uv run --locked python -m incident_intelligence.demo
INCIDENT_PROVIDER=offline uv run --locked uvicorn incident_intelligence.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the console](http://127.0.0.1:8000/), select **Payment · Timeout** and
choose **Run investigation**. Follow a citation, acknowledge the incident, reload
and resolve it. Stop the API with Ctrl+C and the database with `./scripts/db.sh stop`.
The database retains synthetic records between runs.

[API docs](http://127.0.0.1:8000/docs) are available in development.
`GET /health` returns status, service, version and an X-Request-ID header.
It checks process liveness only. Environment variables override optional
`.env` settings from [.env.example](.env.example). Never commit credentials.
No authentication or TLS is provided. Keep all services on loopback.

Optional [OpenAI credential setup](docs/demo.md#optional-openai-credential-setup)
supports masked desktop keyring entry or backend-only `OPENAI_API_KEY`.
For authorized live use, start the API with `INCIDENT_PROVIDER=live`.
Each investigation then sends a filtered synthetic trace and a curated
runbook excerpt to OpenAI. [Review limits before enabling billing](docs/adr/0008-openai-responses.md).

## How the evidence travels

| Stage | Implementation |
|---|---|
| Generate | Three Uvicorn workers exchange real HTTP requests. [Manual lab controls](docs/incident-lab.md) reproduce outages, delays and malformed responses. |
| Correlate | Validate completed JSONL traces, group by correlation ID and detect dependency failures or latency. |
| Persist | PostgreSQL transactions deduplicate replays and retain observations, state transitions and investigation reports. |
| Investigate | Retrieve original runbooks using lexical vectors and pgvector. Validate structured explanations against allowed evidence and source IDs. |
| Review | FastAPI serves a React and TypeScript console with timelines, linked evidence, uncertainty and diagnostic recommendations. |

In the [evaluation](docs/ai-evaluation.md), the detector raised four alerts
for four faults and none for the healthy order. All four final live reports
identified the observable mechanism first and linked 12 fact references to
real synthetic records. Offline templates matched that ranking. Earlier
model outputs included a false timing claim and a missed latency signal.
The evaluation documents how these surfaced and what remains uncertain.

## Project guide

- [Architecture and data flow](docs/architecture.md) · [Decisions](docs/adr/) · [Roadmap](docs/roadmap.md)
- [Engineering validation](docs/release-1.md) · [Verification procedure](docs/verification.md) · [Technical debt](docs/technical-debt.md)
- [Case study](docs/case-study.md) · [C2C solution brief](docs/consulting.md) · [Interview, resume and LinkedIn materials](docs/interview.md)
- [Reverse engineering](docs/reverse-engineering.md) · [Delivery and mastery](docs/progress.md) · [Engineering instructions](AGENTS.md)

AI-assisted development under owner direction. Independent mastery is tracked separately.
