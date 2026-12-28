# Roadmap and authorization

**Awaiting the owner-approved master roadmap and autonomous Release 1 assignment.**
Neither is present in this repository. The engineering foundation is a workflow
milestone. It adds no product scope. Segment 03 has not started.

## Confirmed baseline

| Segment | Accepted scope | Evidence |
|---|---|---|
| S01 | Python backend foundation, configuration, structured logging and liveness | [Verification](verification.md), commits `ca443c3` and `2edff93` |
| S02 | Distributed synthetic lab, local faults, recovery and correlated evidence | [Verification](s02-verification.md), commit `2580936a3328c744a0e08bfbab73f26a7fa52184` |

[Architecture](architecture.md) and [decisions](adr/) retain forward-looking
references to telemetry and persistence. They do not define a complete release
plan. Scenario IDs in the [lab catalog](incident-lab.md) identify test cases
independently of project segment numbering.

## Master roadmap import

When the owner supplies the approved material, record the source, version or date
and approval context here. Preserve exact identifiers, ordering and requirements.
Keep private source material out of this public repository. Link a publishable
source or record its approved reference. Flag conflicts with existing decisions
and leave unspecified fields open for clarification.

| Release and segment ID | Approved outcome and exclusions | Dependencies and order | Acceptance criteria and evidence | Approval or source reference |
|---|---|---|---|---|

Populate the table only from approved material. Reconcile it with the separate
Release 1 assignment before implementing any new segment. Maintain delivery
status and the next session checkpoint in [progress](progress.md).
