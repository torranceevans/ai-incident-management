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
The verified adapter is deterministic. A direct local model path requires
separate approval and validation.

**Proposed measurement** — On authorized held-out synthetic cases, compare time
to locate the first relevant observation, correct diagnostic decisions, invalid
citations and runbook recall with a baseline workflow. Agree success criteria
before a pilot. Reduced investigation time is a hypothesis to measure.

**Boundaries** — No client data, hosted inference, public exposure, service-level
guarantee or production changes. A client pilot would require separate agreement
on data handling, deployment, identity controls, provider budget and ownership.
No such engagement has been performed.
