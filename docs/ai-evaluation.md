# Offline evaluation • Release 1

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
- No live model, external embedding service, tools or paid calls were used.
  Live grounding, token counts, provider latency and cost remain unmeasured.
  Mock transport tests cover the HTTP contract and failure handling only.
