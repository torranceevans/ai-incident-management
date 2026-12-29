# C2C solution brief • Incident investigation pilot

**Audience** — Platform engineering, reliability and support leaders evaluating
ways to consolidate investigation evidence across services.

**Pilot question** — Can engineers distinguish an upstream timeout from a
downstream completion and find the relevant diagnostic procedure faster while
maintaining citation quality?

**Demonstration** — Run the local synthetic lab. Trace payment and inventory
events through deterministic incident detection. Inspect cited alternatives,
missing evidence and read-only recommendations in the web console. Compare the
retrieval and no-retrieval results using the same recorded cases.

**Deliverables** — Source and locked setup, evidence schema, rule and lifecycle
examples, curated runbooks, operator workflow, evaluation harness and limits.
The [live evaluation](ai-evaluation.md) compared OpenAI with deterministic
investigations. Both identified the observable mechanism first on all four
final cases. One exploratory no-retrieval run missed the latency signal.
Human review remains essential.

**Proposed measurement** — On authorized held-out synthetic cases, compare time
to locate the first relevant observation, correct diagnostic decisions, invalid
citations and runbook recall with a baseline workflow. Agree success criteria
before a pilot. Reduced investigation time is a hypothesis to measure.

**Boundaries** — The live demonstration sent synthetic observations and original runbook excerpts to OpenAI. No client data, public exposure, service-level
guarantee or production changes. A client pilot would require separate agreement
on data handling, deployment, identity controls, provider budget and ownership.
No such engagement has been performed.
