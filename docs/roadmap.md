# AI Incident Management & Engineering Intelligence
## Revised master roadmap — AI-Led Engineering & Reverse Engineering Mode

Approved product baseline imported 2026-12-28 from
`AI_Incident_Management_Revised_Roadmap.md`. The autonomous Release 1 assignment
authorizes S03–S09, baseline S12, MVP S14 and S15 on foundation `2715ca8`.
S01 and S02 are accepted. [AGENTS.md](../AGENTS.md) governs execution.
Manual segment initiation, operator commands, per-segment delivery bundles and
learning prerequisites are superseded. Releases 2 and 3 remain reserved for
separate authorization. Historical setup notes and repeated chat instructions
are consolidated here. Personal references are generalized for publication.
See [progress](progress.md) for measured delivery and independent mastery.

### 1. Objectives and operating model

Preserve the existing original, production-oriented AI incident investigation platform. Accelerate a credible software engineering and C2C portfolio by separating engineering delivery from technical mastery. AI leads technical design, implementation, testing, auditing, documentation and defect remediation. the owner owns product direction, consequential architectural decisions, validation, and mastery. Do not block delivery on learning exercises. Do not classify a competency as mastered until the owner demonstrates it. Disclose AI assistance and verified personal contributions honestly.

For each milestone: define requirements, architecture and measurable acceptance criteria; implement in one evolving codebase; run relevant tests and inspect integrations/security/error paths; record evidence, gaps and technical debt; teach actual source code and give independent exercises. Seek approval for consequential architecture, significant scope, security/financial decisions; proceed on routine choices. Never claim tests or deployment not performed. All data must be synthetic, original or authorized.

### 2. Preserve and revise

Retain the original architecture and 15 numbered segment chats, Python 3.13, uv, FastAPI, Pydantic, PostgreSQL/pgvector, React/TypeScript, direct LLM APIs, OpenTelemetry/Prometheus/Grafana, synthetic services, deterministic detection, structured outputs, grounded hypotheses, human approval, evaluation and production engineering. Start with a modular Python backend rather than splitting the incident platform itself into many services; the incident lab remains genuinely distributed. Use local Compose for repeatability where feasible. These are proposed implementation choices; major deviations require approval.

Existing progress is recorded in the repository. Preserve the current checkout and confirm dependency files before changes.

Changes: implementation no longer waits for conceptual mastery; UI moves into Release 1; lightweight evaluation and baseline security begin with first AI calls; formal evaluation, comprehensive telemetry, agent tools and deployment mature in subsequent releases. Deliver a usable vertical slice before advanced features.

### 3. Architecture and scope

Synthetic services → telemetry ingestion → deterministic detection & correlation → incident domain/store → context builder + PostgreSQL/pgvector retrieval → structured LLM analysis → evidence, competing hypotheses, unknowns, recommendations → engineering console → human approval / simulation (R2).

Preserve facts as immutable references to ingested evidence; model-generated hypotheses are never verified root causes. Reject fabricated references, treat telemetry and retrieved documents as untrusted inputs, validate IDs and schemas, prevent arbitrary tool execution and data disclosure. Bound retries, latency, input size and model spend. No destructive/production remediation; approved simulation only. Store secrets outside source control. Default to local development and synthetic data; authenticate before exposing remotely. Provider/evaluation costs and any deployment billing require agreement.

### 4. Dependency-ordered delivery roadmap

Segment IDs are stable chat identifiers, not immutable execution order. Split S12, S14 and S15 across releases deliberately.

| Order | Segment | Release 1 deliverable and acceptance gate |
| --- | --- | --- |
| 1 | S01 Python & Engineering Foundation | Audit existing setup; scaffold/extend typed Python API, configuration, health, lint, pytest, lockfile, documentation; tests and clean setup run. |
| 2 | S02 Synthetic Distributed System & Incident Lab | Small multi-service app, healthy control and at least three reproducible synthetic fault scenarios; known causes and expected evidence outside model context. |
| 3 | S03 Observability & Telemetry Engineering | Structured log ingestion, correlation IDs, bounded metric and trace evidence, source timestamps; demonstrate cross-service correlation; full dashboards mature in R2. |
| 4 | S04 Incident Domain & Lifecycle | PostgreSQL migration, typed models and API for incidents, severity, evidence, timeline and valid state transitions; persistence and invalid transition tests. |
| 5 | S05 Incident Detection & Alert Correlation | Deterministic rules, windows, deduplication, severity; known scenarios detected, healthy control not mislabeled, detection latency recorded. |
| 6 | S06 Direct LLM Integration & Structured AI | Direct provider adapter, schema-valid summaries, facts/unknowns, redaction, timeouts, bounded retries and audit metadata; offline fake adapter explicitly marked, live provider smoke test if authorized. |
| 7 | S07 Engineering Knowledge Retrieval | Original runbooks, chunks, embeddings and pgvector retrieval; labeled queries and retrieval Recall@K measured; never send secrets to embedding services. |
| 8 | S08 RAG Incident Investigation | Relevant retrieved context, citations and token budget; retrieval vs no-retrieval baseline compared using known cases. |
| 9 | S09 Evidence-Based Root Cause Intelligence | Evidence-backed competing hypotheses, missing/contradicting evidence, uncertainty and next actions; reject unknown evidence IDs; rank known cause when evidence supports it. |
| Ongoing + gate | S12 AI Evaluation & Reliability (baseline) | Fixtures, reproducible tests, grounding checks, known-cause ranking, retrieval, latency and any observed usage; document results and failures, not invented percentages. |
| 10 | S14 Engineering Intelligence Console (MVP) | Functional dashboard, incident detail, evidence, hypotheses and recommendations, runbook sources, investigation trigger, explicit loading/errors and status. |
| Ongoing + gate | S15 Productionization & Portfolio (MVP) | Local reproducible setup, secret management, safe inputs, documented demo, automated tests, CI smoke checks where feasible, architecture, limitations, interview/case study/C2C package. |

**Release 1 showcase gate:** From clean setup, another engineer can run the system, trigger a known synthetic failure, see a detected incident, inspect correlated evidence, run an investigation, see cited hypotheses and next diagnostic steps in the UI, and inspect a repeatable test/evaluation report. A healthy control and multiple failure scenarios must pass integration checks. Evaluation thresholds should be defined before running; suggested initial gate: deterministic detection for all three labeled scenarios and no alert for healthy control; no invalid evidence identifiers accepted; known cause appears in top three hypotheses in the labeled cases with sufficient evidence; measure retrieval, latency and unsupported claims on a documented fixture set. Small synthetic datasets are not proof of real-world generalization. Mock/deterministic fallback and live provider results must be labeled separately. Live AI claims require live verification. No public access without required authentication and deployment safeguards.

| Order | Segment | Release 2: Advanced Applied AI Engineering |
| --- | --- | --- |
| 11 | S10 Tool-Using AI Investigation | Allowlisted read-only tools, explicit state machine, validated parameters, bounded loops, tool errors/timeouts and invocation audit. |
| 12 | S11 Historical Incident Intelligence | Similar resolved incidents, comparison, runbook/history retrieval, postmortem drafting and provenance; historical analogies not evidence of causation. |
| 13 | S12 AI Evaluation & Reliability (advanced) | Expand labeled dataset, compare prompt/model/retrieval changes, failure injection, regression thresholds, cost/latency/groundedness reports and reproducible evaluation harness. |
| 14 | S13 Human-Controlled Remediation | Authorized approval workflow, idempotent simulated actions, audit trail, rejection/rollback paths and simulations only. |
| 15 | S03/S07/S08/S14 extensions | Full justified OpenTelemetry/Prometheus/Grafana integration, richer telemetry/retrieval, investigation timeline, knowledge and evaluation views; validate integration. |

Release 2 gate: reproducible multi-step investigation with tool failure handling; correct historical retrieval in labeled cases; human authorization enforced; no unauthorized execution; evaluation results and reliability limitations documented.

| Order | Segment | Release 3: Production Engineering & Enterprise Readiness |
| --- | --- | --- |
| 16 | S15 Productionization & Portfolio (advanced) | Prioritized auth/RBAC, migrations/recovery, CI/CD, container setup, infrastructure, monitored deployment, rate limits, AI security tests, performance/cost/latency budgets, recovery drill. Use cloud/Kubernetes only if justified and approved. |
| 17 | Cross-segment hardening | Verify deployment, load, security, model/provider outages, degradation, recovery and final end-to-end regressions; revise documentation and case study from actual results. |

Release 3 gate: deployment in agreed environment; documented security and reliability controls, measured operational behavior and recovery; unresolved production-readiness risks explicitly listed. Do not equate an architecture demonstration with enterprise certification.

### 5. Parallel technical mastery

| Component / segment | Mastery outcome | Independent evidence |
| --- | --- | --- |
| S01 | Python modules, uv/venv, typing, Pydantic, FastAPI and pytest | Add and test an endpoint; explain lifecycle. |
| S02–S03 | Distributed failure, HTTP, timeout/retry, correlation, logs/metrics/traces | Trigger a new error and trace it across services. |
| S04–S05 | PostgreSQL, schemas, transactions, API contracts, state transitions, detection/alert rules | Add a valid rule and test deduplication and invalid transitions. |
| S06 | Direct model requests, tokens, schemas, provider failures | Change a response model and test invalid output/timeouts. |
| S07–S08 | Embeddings, vector similarity, chunking, retrieval ranking, context and RAG | Modify chunking or query strategy; compare retrieval and grounded outputs. |
| S09 | Evidence attribution, uncertainty, competing hypotheses and evaluation | Investigate an unseen case; explain evidence and missing inputs. |
| S10–S11 | Tool schema, execution and state, historical knowledge | Add an approved read-only tool with permission and error tests. |
| S12 | Evaluation datasets, baseline/regression, cost and latency | Create a new case and compare two prompt or retrieval variants. |
| S13 | Human approval, permissions, auditability, safe/idempotent actions | Prove a rejected or duplicate remediation cannot execute. |
| S14 | React, TypeScript, API data flow, loading/error/accessibility | Add an incident filter or an evidence panel. |
| S15 | Containers, CI/CD, secret handling, production reliability, security and system design | Reproduce deployment; troubleshoot a failure; defend architecture choices. |

For every walkthrough: use actual files/classes/functions/config/tests; follow data and runtime control flow; explain rationale, alternatives, errors, tests and improvements. Then one independent exercise at a time, hints before answers, assess understanding. Delivery is not gated on mastery, but interview readiness should reflect demonstrated skills.

Track independently:
- **Engineering delivery:** segment, implementation status, test status, verification evidence, environment, known limitations, next work.
- **Technical mastery:** specific competency, walkthrough date, exercise, demonstrated evidence, status (not started / introduced / practiced / demonstrated).
- **Verification labels:** planned, implemented, tested (specified scope), integration verified, simulated, unverified. Record commands, exit codes and environment.
- **Decision/debt logs:** decision, alternatives, rationale, consequence, owner, follow-up.

### 6. Planning estimates (not promises)

Assumptions: AI coding tools can access the existing repo or a sanitized snapshot, run Python and frontend tests, install approved dependencies and use a local database/containers; review and feedback are timely. Provider credentials are optional for offline work, but live model verification needs authorized access and budget. Timeline excludes procurement, lengthy environment troubleshooting, delayed decisions and hiring outcomes. Engineering hours include AI-led implementation, auditing, tests, fixes, integration and review; learning hours represent the owner's own effort.

| Milestone | Engineering delivery effort | Illustrative calendar at 4–5 effective hours/workday |
| --- | --- | --- |
| Release 1 | 30–50 hours | 1.5–2.5 weeks |
| Release 2 | 30–55 additional hours | 1.5–3 weeks |
| Release 3 | 40–80 additional hours | 2–4 weeks |
| Full product | 100–185 hours | roughly 5–10 weeks, subject to dependencies |

Technical mastery estimates: R1 fundamentals and walkthroughs 30–45 hours; R2 applied AI/agents/evaluation 25–40 additional hours; R3 production engineering 20–35 additional hours; total 75–120 hours. At one hour per weekday, roughly 6–9 weeks for R1 mastery and 15–24 weeks for full mastery; practice can overlap delivery. Job outreach can start now; project-backed showcase can begin when R1 passes its gate. For interviews and client technical diligence, complete the relevant walkthroughs and exercises before claiming mastery. Update estimates after repository audit and first working vertical slice.

### 7. Career/consulting handoff

After R1 gate, prepare GitHub README, clean setup, architecture diagram and reproducible incident demo, concise case study (business problem, solution, tradeoffs and limitations), resume/project descriptions, an interview guide from actual source, and a C2C demonstration/value proposition for production reliability, faster contextual investigation and operational knowledge retrieval. Any quantified claim must be measured under described conditions. Do not promise reduced client MTTR or production impact without evidence; position those as business hypotheses to validate. Be transparent about AI-assisted development. Start prospecting without waiting for R2/R3; tailor technical claims to what the owner can independently explain.

### 8. Required living documentation

README, repository map, architecture and AI workflow diagrams, ADRs, API schemas, database migrations/schema, setup/deployment instructions, tests, evaluation report, technical debt, known limitations, delivery and mastery trackers. Keep diagrams and docs synchronized with observed implementation.

### 9. Segment specifications and independent exercises

The shared engineering workflow is defined in AGENTS.md and sections 1 and 5. Apply it to each specification below using one evolving codebase. Segment numbers are stable.

#### S01 — Python & Engineering Foundation

Release placement: Release 1 first.

Audit existing Python 3.13/uv/venv setup and preserve all completed work. Extend the existing repo with a typed FastAPI service, settings, structured logging, health, lockfile, pytest, lint, Git hygiene, README and ADRs. Verify a clean setup and passing tests. Teach Python packaging, validation, API lifecycle and testing from the actual source; independent exercise: add a tested endpoint.

#### S02 — Synthetic Distributed System & Incident Lab

Release placement: Release 1.

Build a small genuinely distributed original multi-service system, healthy control and at least three reproducible faults with known causes, expected symptoms, observable evidence and trigger/reset commands. Keep ground truth separate from model inputs. Test cross-service behavior and failures. Teach service boundaries, HTTP, latency, timeout and retry tradeoffs; independent exercise: add a fault and explain its propagation.

#### S03 — Observability & Telemetry Engineering

Release placement: Release 1 baseline; Release 2 expansion.

Instrument synthetic services with structured logs, correlation IDs and bounded metrics/traces. Provide ingestion and cross-service evidence correlation; in Release 2 extend justified OpenTelemetry, Prometheus and Grafana coverage. Test timestamp handling, correlation, cardinality and failure behavior. Teach the real telemetry path; independent exercise: trace and diagnose a failed request.

#### S04 — Incident Domain & Lifecycle

Release placement: Release 1.

Build the deterministic incident domain using PostgreSQL migrations, typed models, API contracts, severity, evidence references, history, valid lifecycle transitions and transactional invariants. Test persistence, invalid transitions, and audit history. Teach API/domain boundaries, schemas and transactions; independent exercise: add a tested lifecycle or evidence invariant.

#### S05 — Incident Detection & Alert Correlation

Release placement: Release 1.

Build deterministic rules, windows, correlation, deduplication and severity classification before AI. Test at least three fault scenarios and a healthy control; measure detection latency and false positives on the labeled fixtures. Teach threshold and precision/recall tradeoffs; independent exercise: add a tested detection rule.

#### S06 — Direct LLM Integration & Structured AI

Release placement: Release 1.

Implement direct LLM adapter (no agent framework initially), structured Pydantic outputs, facts vs unknowns, redaction, retries, timeouts, provider error handling, usage/latency tracking and deterministic test adapter. Ask before paid calls; verify live provider if authorized, label mocks distinctly. Teach messages, schemas, token budgets, errors and validation; independent exercise: extend and test an output schema.

#### S07 — Engineering Knowledge Retrieval

Release placement: Release 1 baseline; Release 2 expansion.

Build original runbook ingestion, chunking, embeddings, metadata and pgvector retrieval. Evaluate labeled retrieval queries independently before generation, measure Recall@K and avoid exposing sensitive data. Teach vector similarity, metadata and retrieval ranking; independent exercise: change chunking or query strategy and compare results.

#### S08 — RAG Incident Investigation

Release placement: Release 1 baseline; Release 2 expansion.

Integrate telemetry and retrieved runbook context with the direct model; implement citations, context/token budgeting, missing-context handling and untrusted-document defenses. Compare with no-retrieval baseline and record limitations. Teach context selection, RAG grounding and failure modes; independent exercise: compare alternative context selection.

#### S09 — Evidence-Based Root Cause Intelligence

Release placement: Release 1.

Implement structured competing hypotheses, supporting/contradicting/missing evidence, explicit uncertainty, proposed validation and recommended actions. Validate every evidence ID against source records; never equate a plausible hypothesis with confirmed root cause. Evaluate cause ranking against labeled synthetic cases and unsupported claims. Teach source-based reasoning and uncertainty; independent exercise: investigate an unseen case.

#### S10 — Tool-Using AI Investigation

Release placement: Release 2.

Implement explicit bounded multi-step tool calling using allowlisted read-only log/metric/trace/runbook/history tools, parameter validation, state, timeouts and invocation audit. Test denied, malformed and failed tools. No arbitrary execution; no orchestration framework unless justified. Teach execution loops and tool permissions; independent exercise: add a read-only tool with error tests.

#### S11 — Historical Incident Intelligence

Release placement: Release 2.

Build historical incident retrieval, related case comparison, postmortem drafting and provenance. Evaluate retrieval on labeled recurring incidents, distinguish analogy from evidence and handle stale knowledge. Teach semantic retrieval and incident knowledge lifecycle; independent exercise: add and test a historical comparison case.

#### S12 — AI Evaluation & Reliability

Release placement: Release 1 baseline throughout S06–S09, then Release 2 advanced.

Start evaluation before model acceptance. Build repeatable labeled cases and harness for retrieval Recall@K, schema validity, grounding, invalid citations, cause rank, unsupported claims, tool outcomes, latency and observed usage/cost. Compare baselines and changes, report sample size and scope, separate mocks from live results. Teach regression and evaluation limitations; independent exercise: add a labeled case and compare variants.

#### S13 — Human-Controlled Remediation

Release placement: Release 2.

Build approved simulation-only remediation with explicit human authorization, permission checks, safe action allowlist, idempotency, audit, denial and rollback/recovery behavior. Verify unapproved actions cannot execute. No real production-impacting execution. Teach blast radius and safe workflow design; independent exercise: test denied or duplicate remediation.

#### S14 — Engineering Intelligence Console

Release placement: Release 1 MVP immediately after S09; Release 2 expansion.

Build React/TypeScript console consuming the existing API: incidents, evidence, hypotheses, runbooks, recommendations, investigation trigger, loading/error and status handling; expand timeline/history/eval/approval views in Release 2. Avoid duplicate business rules; test user flow and accessibility. Teach component/data flow and API contracts; independent exercise: implement a filter or evidence panel.

#### S15 — Productionization & Portfolio

Release placement: Release 1 minimum safeguards and portfolio gate; Release 3 full hardening.

Enable reproducible local deployment, secrets and safe inputs, automated checks, evidence-based README, diagrams, demo, case study, interview and consulting artifacts once MVP passes. Later implement justified auth/RBAC, CI/CD, infrastructure, deployment, recovery, security/prompt-injection tests, rate limits, performance and cost monitoring. Ask before public or paid deployment. Teach containerization, reliability and tradeoffs; independent exercise: reproduce deployment and diagnose a failure.

### 10. Current execution

Resume from the [session checkpoint](progress.md). Import no evaluator or control
data into model inputs. Continue through the authorized Release 1 milestones,
keeping live provider verification separate. Preserve all remaining release gates.
