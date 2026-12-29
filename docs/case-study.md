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

## What the live review changed

An early answer treated a fast response as late. A second attributed a
deadline to the handler without evidence. We narrowed the live context to
relevant completed events and added explicit relative ordering plus targeted
validation. In the final browser run, order stopped waiting at 752.54 ms
and returned 504 after 770.19 ms. Payment completed 200 in 1,503.70 ms.

GPT-5.4 mini cited the three corresponding records and suggested checking
the deadline and latency distribution. Its two explanations overlapped.
A responder still needs separate evidence of delivery and reconciliation.
The deterministic baseline was faster and ranked the same symptom first.
No measured reduction in investigation time follows from this example.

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
