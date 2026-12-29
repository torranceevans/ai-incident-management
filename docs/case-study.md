# Case study • A payment timeout with two outcomes

## Problem

An order caller times out. The payment handler then records successful completion.
A responder who sees just one of those events might infer that payment failed or
that the order was successful. Both conclusions go beyond the evidence.
Retrying a real payment under uncertainty could duplicate a charge.

## Investigating the synthetic case

The local demo sends an order to three independent processes. Order waits up to
750 ms for each dependency. Payment can take 1500 ms. The caller returns 504
while the server may complete with 200 later. The system retains both timestamps
and ties them together with a correlation ID. Local request IDs identify each hop.

A deterministic detector groups observations by dependency, symptom and minute.
The investigator compares handler delay with transit delay. A handler duration
above the client deadline favors the former. Without delivery acknowledgments
and durable authorization state, the business outcome remains unknown. The
operator can follow the cited evidence and inspect a reconciliation runbook.
The console cannot retry payment or perform remediation.

## Design and measured evidence

PostgreSQL transactions make replay and state changes testable. pgvector keeps
small-corpus ranking local. A typed model boundary rejects unknown references.
[Paired evaluation](ai-evaluation.md) found the intended runbook in the first
two results for all four labeled queries. Each of the four synthetic faults
produced an alert. One healthy request produced none. Retrieval added source
citations without improving the deterministic mechanism rank.

A fixed window can split related events. Lexical vectors can miss synonyms.
Context uses one representative trace. Valid identifiers do not imply that a
hypothesis is correct. There are no customer outcomes, production traffic or
measured MTTR improvements. Development was AI-assisted under owner direction.
Independent engineering competencies are tracked separately.
