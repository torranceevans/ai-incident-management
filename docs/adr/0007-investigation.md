# ADR 0007 — Bound the evidence before generating hypotheses

The approved direct provider, PostgreSQL/pgvector and React boundaries remain in
place. The local demonstration defaults to a deterministic adapter because no live
inference authorization or credentials accompany the release. An explicitly
configured local Ollama chat endpoint is asked to satisfy the same schema.
No cloud API, automatic downloads, action tools or model spending are needed.
See [Ollama chat protocol](https://docs.ollama.com/api/chat).

The corpus consists of four original documents selected by filename. Eight
paragraphs inherit their titles and paragraph numbers. Local 512-dimensional
feature hashing over distinct tokens avoids embedding network calls. Exact pgvector cosine search
returns up to two different sources with token overlap. Collisions, vocabulary
mismatch and stale indexes are limitations. The reader checks content against
the local corpus at retrieval. A remote embedding model could improve semantic
recall but adds cost and a data transfer boundary.

Use the first recorded occurrence of an incident. Build a dictionary of spans
and a separate dictionary of runbook excerpts. Labels such as E1 and K1 apply
only within that report. Facts are references to immutable spans. Every support,
contradiction and runbook citation must resolve before persistence. Summaries
and diagnoses are interpretations. The validator cannot establish entailment.
The offline path uses symptom templates. Retrieval adds references and a check,
without changing the mechanism chosen by those templates.

The provider sends a fixed system instruction and delimited JSON data. Bound
serialized evidence to 3500 bytes, configure 8192 model context tokens and cap
generation at 900. These are input byte limits and requested runtime limits,
not exact tokenizer predictions. Abort after 45 seconds and retry once only
on 429 or 503. Limit response bytes, validate structured output and fail
closed on invalid IDs. No silent substitution for a failed provider. Limit
model choice to a local operator setting. Operator approval of local weights,
licensing and actual runtime isolation remains required before enabling it.

FastAPI serves the built console on the same origin. Browser requests cannot
choose prompts, run arbitrary tools, set provider endpoints or supply evidence
paths. The local operator selects a run on disk. The service is unauthenticated
and must remain on loopback. Separate infrastructure, agents and remediation
are reserved for later authorization.
