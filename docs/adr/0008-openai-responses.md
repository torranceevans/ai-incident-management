# ADR 0008 — Bounded live OpenAI investigations

Accepted for Release 1 on 2026-12-29 under explicit authorization for
synthetic data and at most USD 1 estimated spend. This extends
[ADR 0007](0007-investigation.md). It leaves the deterministic path and
local Ollama adapter available. No model files or new Python SDK are required.

## Decision

Use the existing HTTPX client stack and Pydantic analysis schema with the
[Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create)
and [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).
Pin [GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini)
to `gpt-5.4-mini-2026-03-17` for reproducibility, native schema support and
low per-token rates. Request standard service, no reasoning effort, no tools
and `store: false`. This setting does not guarantee zero provider retention.
The fixed HTTPS destination accepts no custom base URL, redirects or environment
proxies. The server alone resolves the secret. The browser receives provider,
model, usage and estimated cost, with a warning before a live request.

The live context includes the earliest trace's completed observations for
the affected dependency, its handler and the order result. Relative completion
order comes from the two observed timestamps. Supply only the first ranked
runbook excerpt. Keep the entire trace for inspection locally. Do not send
UUIDs, evaluator labels, controls, payloads or operator instructions.
The schema limits references to the current dictionaries. Recheck membership,
alternative uniqueness, support conflicts and specific unsupported timing
claims in code. These controls do not prove that prose follows from evidence.

## Limits and failure handling

- Bound evidence at 3,500 bytes and the full serialized request at 12,000
  bytes. Budget for 16,000 input tokens including framing headroom. This is
  a conservative estimate, not an exact tokenizer. Cap generation at 1,600
  tokens and decoded replies at 65,536 bytes.
- One 45 s network deadline covers both attempts, with a 40 s HTTP timeout.
  Regenerate once on invalid analysis or citations without replaying invalid
  text. No retry on HTTP rejection, refused output, timeout or invalid
  envelope. Never silently substitute a different provider. A failure leaves
  the previous successful report intact.
- At USD 0.75 per million uncached input tokens and USD 4.50 per million
  output tokens the per-attempt planning bound is USD 0.0192. Reserve USD
  0.025 before dispatch. Each retry has its own reservation. Count all
  attempts, even if usage is unavailable. The stricter 32-attempt limit
  reserves up to USD 0.80. The monetary ceiling is independently checked.
- Use a local SQLite file under the operator's private state directory.
  An immediate transaction serializes reservations across processes, clones
  and disposable test databases for that account. Only timestamps and usage
  counters are stored. PostgreSQL remains the incident store. An in-memory
  counter would reset on restart. A counter inside the demo database would
  reset on every evaluation.
- These controls assume a trusted OS account, intact local ledger and listed
  rates. They cannot constrain other API clients, other hosts or direct
  changes to local state. There is no automatic reset. Review actual usage,
  pricing and authorization before provisioning another budget. See the
  [evaluation](../ai-evaluation.md) for recorded use.
