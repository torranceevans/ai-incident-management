# Interview and portfolio materials

## Technical interview prompts

| Question | Evidence to explain | Trade-off to defend |
|---|---|---|
| How can 504 and 200 both be accurate? | Trace `call_dependency` in lab/order.py and the payment handler in lab/downstream.py. | A timeout bounds waiting. It cannot cancel another process or establish delivery. |
| How does replay work? | Walk through `ingest`, the advisory lock, unique correlation and partial unique index. | A second identical trace is idempotent. A changed trace is rejected. A fixed minute can split a burst. |
| Can two operators advance the same incident? | Examine the row lock in `transition` and the history insert in the same transaction. | The second request must still satisfy the current transition rule. No application identity is tracked. |
| Why pgvector for four runbooks? | Show `embed`, title and paragraph metadata, cosine ranking and the distinct-source filter. | It exercises an approved boundary with no network calls. Lexical collisions and vocabulary gaps remain. |
| What does a valid citation establish? | Show `prepare`, `validate` and a fabricated reference test. | Membership is verified. Semantic support requires separate assessment. |
| How is model failure visible? | Trace timeout, retry, output validation and the HTTP 502 path. | A failed run preserves the last successful report. No silent mode substitution. |
| What did you personally implement? | Start with [progress](progress.md) and actual demonstrations. | Disclose AI assistance. Distinguish independent contributions from generated work. |

## Resume project entry

**AI Incident Management & Engineering Intelligence — AI-assisted portfolio project**

- Directed a synthetic incident investigation project integrating Python, FastAPI,
  PostgreSQL, pgvector, React and TypeScript. Linked correlated service records to
  competing explanations and read-only diagnostic guidance.
- Established a reproducible lab and evaluation workflow. Four labeled faults
  triggered alerts and the healthy control remained clear in the documented
  offline evaluation. No production customer impact was measured.

## LinkedIn project description

I directed an AI-assisted engineering project exploring how responders can reason
about conflicting service outcomes. In the demo, an order times out while payment
later records success. The console lets you inspect both events, compare possible
causes, and follow citations to supporting records and runbook excerpts. The
reproducible benchmark uses synthetic traffic and deterministic analysis. Live
model quality remains unverified. My learning track focuses on independently
explaining and extending the implementation.

These drafts describe the project. Tailor individual claims to demonstrated
skills before sharing. No profile changes or outreach are part of the release.
