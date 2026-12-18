# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-18 10:02

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 0% (0/4) | n/a | 100% (4/4) | 4 | 0 | 0.6 | 0.9 |
| vector | all | 4 | 0% (0/4) | n/a | 100% (4/4) | 4 | 0 | 0.6 | 0.9 |
| graph | graph | 4 | 50% (2/4) | 50% (1/2) | 50% (2/4) | 2 | 0 | 2.3 | 3.5 |
| graph | all | 4 | 50% (2/4) | 50% (1/2) | 50% (2/4) | 2 | 0 | 2.3 | 3.5 |

## Targets

- **vector**: faithfulness n/a vs target 90% (not met); max latency 0.9 s vs target 30 s (met).
- **graph**: faithfulness 50% (1/2) vs target 90% (not met); max latency 3.5 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| h1 | graph | graph | graph | yes |
| h2 | graph | graph | graph | yes |
| h3 | graph | neither | graph | no |
| h4 | graph | neither | tie | no |

Expected winner matched on 2 of 4 questions.

## Per question

### h1 (graph): Who manages each of the teams?

Expected: Maya Chen manages Payments; Sam Whitaker manages Integrations; Tom Reilly manages Member Experience; Dev Patel manages Platform.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.62 |
| graph | yes | 1.00 | yes | no | yes | 3.49 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: | Team | Manager | Manager's title |
|---|---|---|
| Integrations | Sam Whitaker [Sam Whitaker] | Engineering Manager [Sam Whitaker] |
| Member Experience | Tom Reilly [Tom Reilly] | Engineering Manager [Tom Reilly] |
| Payments | Maya Chen [Maya Chen] | Engineering Manager [Maya Chen] |
| Platform | Dev Patel [Dev Patel] | Platform Lead [Dev Patel] |

These are the only MANAGES relationships in the facts, and they cover all four teams listed (Integrations, Member Experience, Payments, Platform).
*Judge*: Each manager, team, and title matches the context, and those four MANAGES edges are indeed the only ones present.

### h2 (graph): Which tools do the services use?

Expected: The services use Airflow, Kafka, PostgreSQL and React.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.87 |
| graph | yes | 1.00 | no | no | yes | 2.57 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Service → tool usage:**

- **approval-engine** — Kafka [Service:approval-engine -USES-> Tool:Kafka]
- **file-ingest** — Airflow, Kafka [Service:file-ingest -USES-> Tool:Airflow; Service:file-ingest -USES-> Tool:Kafka]
- **member-web** — React [Service:member-web -USES-> Tool:React]
- **payout-service** — PostgreSQL [Service:payout-service -USES-> Tool:PostgreSQL]

Note: Terraform appears in the facts only at the project level (Member Dashboard Redesign, Payout Ledger Rewrite), not attached to any service [Project:Member Dashboard Redesign -USES-> Tool:Terraform; Project:Payout Ledger Rewrite -USES-> Tool:Terraform].
*Judge*: The note claims Terraform appears only at the project level, but the context also links the July 2026 dashboard outage to Terraform.

### h3 (graph): Which teams own the services affected by incidents that Nora Lindqvist commanded?

Expected: Nora Lindqvist commanded the March 2026 payout delay, which affected approval-engine and payout-service. Those services are owned by Integrations and Payments.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.64 |
| graph | no | 0.00 | n/a | yes | no | 1.55 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### h4 (graph): Who manages the team that owns the service affected by the July 2026 dashboard outage?

Expected: The July 2026 dashboard outage affected member-web, which Member Experience owns. Tom Reilly manages that team.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.42 |
| graph | no | 0.00 | n/a | yes | no | 1.96 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.
