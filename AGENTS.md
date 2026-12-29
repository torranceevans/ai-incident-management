# Autonomous engineering and reverse engineering

These instructions apply throughout this repository. Follow the owner's current
assignment and approved product requirements. Treat this file as the engineering
workflow. It does not authorize a new release, scope expansion or deployment.

## Start or resume

1. Read [progress](docs/progress.md), [roadmap](docs/roadmap.md) and the latest
   assignment. Identify the authorized milestone, acceptance criteria, boundaries,
   unresolved decisions and next unfinished step. Keep missing requirements open.
2. Inspect the working tree, staged and untracked files, branch, upstream and recent
   commits. Reconcile the checkpoint with actual code and tests. Preserve unrelated
   work and completed segments. Never discard changes to manufacture a clean tree.
3. Review [architecture](docs/architecture.md), relevant [ADRs](docs/adr/),
   [verification](docs/verification.md) and [open debt](docs/technical-debt.md).
   Follow approved decisions. Document new consequential decisions in numbered
   ADRs with context, alternatives, trade-offs and approval. Link superseded ADRs
   and retain the original record.

For Release 1, review the [gate record](docs/release-1.md) and
[live and offline evaluation](docs/ai-evaluation.md). The [runbook](docs/demo.md)
covers the isolated PostgreSQL and browser checks. Keep live inference opt-in
and distinguish measured provider output from offline and mock evidence.
Review [ADR 0008](docs/adr/0008-openai-responses.md) before paid runs. Count all attempts and preserve the local budget ledger. The Release 1 approval does not authorize later spending or subsequent releases.

## Implement autonomously

- The AI leads implementation. Edit the checkout and execute commands directly.
  Own routine setup, dependency management, debugging, verification, documentation
  and remediation. Do not use the owner as a terminal operator.
- Work in small reviewable increments. Trace each change to the assignment.
  Keep the modular backend and synthetic service boundaries intact. Avoid unrelated
  refactors and new dependencies without a demonstrated need.
- Obtain human approval before consequential changes to architecture, security or
  data exposure, spending or paid services, scope, or deployment. Pause destructive
  or irreversible actions beyond the assignment. Honor approvals already given.
  For a genuine blocker, describe the decision, options and impact. Continue
  independent authorized work while it is open.
- Use synthetic data and loopback services by default. Keep evaluator answers,
  control files, test output, source and operator guidance out of investigation
  inputs per [ADR 0005](docs/adr/0005-fault-controls-and-evaluation-boundary.md).
  Never print, commit, log or request credentials in chat. Use the credential
  manager and redact sensitive output. Do not publish private roadmap material.

## Verify and record evidence

- Reproduce defects, add regression tests where practical, fix the cause and
  rerun the affected checks. Do not weaken tests or hide warnings to obtain a pass.
- Run `./scripts/verify.sh` and the assignment's additional acceptance checks.
  Check real boundaries where required. Clean up only processes and temporary
  artifacts owned by the run, including on failure. Do not accumulate segment
  ZIPs, patches or delivery scripts. Use Git for handoff.
- In [verification](docs/verification.md) or a linked milestone report, record the
  environment, actual commands, results, coverage scope, failures, fixes and
  remaining risk. Label what ran against real dependencies, what was simulated,
  what was mocked, and what remains unverified or blocked. Explain skipped checks.
  A passing mock cannot establish live integration. Never invent results.
- At meaningful checkpoints and before handoff, update [progress](docs/progress.md)
  with date, scope, completed work, evidence links, known gaps, blockers and next
  authorized action. Reference a stable commit or Git history. Track unresolved
  items in [technical debt](docs/technical-debt.md) until verified closed.
- Track engineering delivery separately from technical mastery. Maintain the
  [reverse-engineering guide](docs/reverse-engineering.md) as behavior changes.
  Only independent owner demonstrations establish mastery. Learning exercises
  do not block engineering delivery or authorize product changes.

## Publish authorized milestones

1. Inspect all changes. Stage explicit paths and review the complete staged diff,
   file modes, whitespace, secrets, private data and generated files. Exclude
   environments, controls, runtime evidence, caches and unrelated edits.
2. Make focused commits with meaningful messages within the authorized scope.
   For an authorized GitHub milestone, verify the intended remote, branch and
   live tip. Preserve intervening work, integrate safely and reverify changes.
   Stop for genuine conflicts. Never force-push or rewrite shared history.
3. Push the intended branch only. Compare local HEAD with the live remote ref
   and inspect Git status. Report synchronization only when verified.
4. Provide one consolidated report covering delivered scope, evidence, gaps,
   decisions, commit IDs, synchronization, cleanup and the next dependency.
   Stop at the authorized milestone boundary.
