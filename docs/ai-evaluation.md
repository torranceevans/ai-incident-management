# Release 1 AI evaluation

## Live acceptance • December 29, 2026

**Four of four synthetic faults produced a saved live investigation.** The
healthy order returned 201 and produced no incident or paid investigation.
All four summaries agreed with the supplied observations on HTTP status
and timing. The first hypothesis identified the observable mechanism in
all four cases. This was a review against the labeled fixture and actual
trace. It does not establish the hidden implementation cause.

### Final browser run

The React console triggered all four requests to the live Responses API.
Each validated on the first attempt and cited the matching runbook. The same
persisted incidents were analyzed again using the deterministic investigator.
Times measure the backend analysis including retrieval, credential lookup
for live calls and report construction. They exclude browser and database
write time. One sample per condition is insufficient for a benchmark.

| Case | Offline ms | Live ms | Live input / output tokens | Estimated USD |
|---|---:|---:|---:|---:|
| Inventory 503 | 19.70 | 3,501.29 | 956 / 327 | 0.00218850 |
| Payment timeout | 21.44 | 4,960.45 | 958 / 326 | 0.00218550 |
| Invalid payment response | 25.38 | 3,406.00 | 956 / 312 | 0.00212100 |
| Slow inventory | 38.12 | 2,036.88 | 957 / 313 | 0.00212625 |
| **Total live** | | | **3,827 / 1,278** | **0.00862125** |

### Review of outputs

- **Availability.** Inventory returned 503 in 6.08 ms. The caller recorded
  a 503 dependency failure and returned 502. The proposed transport mapping
  alternative explicitly cites the handler's own 503 as counterevidence.
  The recommended checks compare health and deployment history with traces.
- **Timeout.** Payment exceeded the 750 ms caller deadline. Order returned
  504 in 770.19 ms and payment later completed 200 in 1,503.70 ms. The
  report proposed correlating timestamps and comparing handler durations.
  The caller deadline and slow handler explanations overlap. The second
  supplies limited additional discrimination. Delivery remains unknown.
- **Contract.** A 200 handler result at 1.84 ms preceded an invalid-response
  event and 502. The report distinguished schema mismatch from parsing or
  transport corruption and proposed version and parser checks. Describing
  the call as successful is valid only at the HTTP layer. No payload or
  business outcome was verified.
- **Latency.** Inventory took 254.14 ms within a 269.53 ms dependency span.
  Order returned 201. The report suggested separating query execution and
  scheduling from transport delay. The small timing gap weakens the transport
  hypothesis.

All 12 live fact references and all support, contradiction and runbook IDs
resolved. No unsupported status or duration was found in the four final
summaries. Each report included two hypotheses, uncertainty and two read-only
recommendations. Eight recommendations were reviewed for relevance and
actionability. Several require logs or metrics outside the lab. No action ran.
A valid citation cannot establish semantic entailment. This was an AI-assisted
review, without blinded human grading.

Both offline and live paths ranked the known observable symptom first on
all four final traces. The offline engine uses templates keyed by the detected
symptom. Live output added contextual checks and variable alternative quality
at higher latency and cost. No superiority or production impact was established.

### Paired experiments and defects

The [paid harness](../evaluation/live.py) compares offline and live reports
with and without retrieval on the same incidents. The last paired experiment
before the final timing guard produced eight live and eight offline reports.
All 16 passed structural checks and rejected an injected E99 support ID.
All four live retrieval reports cited the intended runbook. The leading
mechanism matched in three of four live reports without retrieval and
four of four with retrieval by inspection. Without retrieval, the model
misclassified the 254.77 ms inventory handler as normal because it finished
under the deadline. Neither alternative identified the latency alert. The
retrieval report recognized it. One changed result on familiar fixtures
cannot establish a general improvement. Analysis durations in ms
were as follows.

| Case | Live without retrieval | Live with retrieval |
|---|---:|---:|
| Inventory 503 | 2,344.47 | 2,404.51 |
| Payment timeout | 2,006.21 | 3,308.72 |
| Invalid payment response | 2,097.29 | 2,719.48 |
| Slow inventory | 2,918.97 | 2,432.63 |

Early requests revealed an invalid reply, an unknown ID, overlapping support
and contradiction IDs and invalid recommendation text. The boundary rejected
these answers. Added request-specific ID enums, explicit instructions and a
single budgeted regeneration for invalid analysis. A broader projection
allowed unrelated services and request starts as purported counterevidence.
The narrower projection limits the live model to relevant completed events
and the highest-ranked excerpt.

Semantic review then found a fast reply described as late without retrieval
and an unsupported handler deadline with retrieval. Added explicit event
ordering and targeted timing checks, with regression tests. Rechecked the
shipping retrieval workflow through the browser. The no-retrieval arm was
not remeasured after that change. Remaining risks include ambiguous hypotheses,
unobserved mechanisms and false positives or negatives in pattern checks.

### Total assignment usage

All requests used the snapshot and standard rates in
[ADR 0008](adr/0008-openai-responses.md). The estimates use the provider's
reported input, cached and output counts. Cached input was zero. The local
ledger retained all attempts across restarts, including rejected outputs.

| Phase | Requests | Input | Output | Estimated USD |
|---|---:|---:|---:|---:|
| Initial trials and partially completed runs | 10 | 7,776 | 4,508 | 0.02611800 |
| First complete paired run | 8 | 7,439 | 3,400 | 0.02087925 |
| First browser smoke | 1 | 997 | 452 | 0.00278175 |
| Narrower paired run | 8 | 6,867 | 2,600 | 0.01685025 |
| Final browser evaluation | 4 | 3,827 | 1,278 | 0.00862125 |
| **Total** | **31** | **26,906** | **12,238** | **0.07525050** |

No missing usage records. This is a rate-based estimate, not a provider
invoice. The 31 non-refundable local reservations total USD 0.775.
One request slot remained on this workstation. No further spending is
authorized by this report.

## Original deterministic baseline

Run `./scripts/verify.sh` and inspect the EVALUATION line. Thresholds were
recorded in [release verification](release-1.md) before evaluation. Fixtures
come from five real synthetic orders on three loopback services, one each.
The [harness](../tests/integration/test_evaluation.py) owns the answer key.
The investigator receives the first persisted trace of an incident and up to
two vetted chunks. Labels, controls and code stay outside its inputs.

## First paired run • December 28, 2026 (local time)

| Scenario | Alert | Ingest ms | Baseline ms | With retrieval ms | Mechanism rank without / with |
|---|---|---:|---:|---:|---|
| Healthy | No | 46.52 | — | — | — |
| Inventory unavailable | Yes | 22.08 | 3.93 | 37.81 | 1 / 1 |
| Payment timeout | Yes | 46.83 | 0.99 | 57.60 | 1 / 1 |
| Invalid payment response | Yes | 65.23 | 8.81 | 72.74 | 1 / 1 |
| Inventory slowdown | Yes | 112.76 | 0.98 | 52.86 | 1 / 1 |

Ingest time measures classification through PostgreSQL commit on an already
parsed trace. Analysis time includes optional retrieval and local report generation.
It excludes provider network time, rendering and report persistence. Both were
measured under coverage. Values are individual observations, not benchmarks.

- Four alerts for four labeled faults, zero for one healthy order. Duplicate
  delivery returned the same ID. Each of four independent labeled queries
  returned the target document in the first two results (Recall@2 4/4).
- All eight deterministic reports validated. Each retrieved report cited the
  expected source, while the four baselines used none. Retrieval supplied a
  diagnostic reference and increased elapsed time. It produced no ranking gain.
- All 16 fact references pointed to original observations. There were zero
  unsupported fact identifiers. Eight injected false support references were
  rejected. Unit checks cover false fact, contradiction and runbook references.
- Rank uses evaluator-only keyword checks for the observable mechanism. The
  offline adapter maps detected symptoms to reviewed candidate explanations.
  This is a consistency test on familiar cases. It cannot establish causation,
  validate every free-text assertion, or measure generalization to new incidents.
- No live model, external embedding service, tools or paid calls were used in this original offline run.
  Live grounding, token counts, provider latency and cost remain unmeasured.
  Mock transport tests cover the HTTP contract and failure handling only.
