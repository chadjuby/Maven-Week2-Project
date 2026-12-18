# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-18 10:04

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 0% (0/4) | n/a | 100% (4/4) | 4 | 0 | 0.7 | 0.8 |
| vector | all | 4 | 0% (0/4) | n/a | 100% (4/4) | 4 | 0 | 0.7 | 0.8 |
| graph | graph | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 3.2 | 3.7 |
| graph | all | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 3.2 | 3.7 |

## Targets

- **vector**: faithfulness n/a vs target 90% (not met); max latency 0.8 s vs target 30 s (met).
- **graph**: faithfulness 100% (4/4) vs target 90% (met); max latency 3.7 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| h1 | graph | graph | graph | yes |
| h2 | graph | graph | graph | yes |
| h3 | graph | graph | graph | yes |
| h4 | graph | graph | tie | no |

Expected winner matched on 3 of 4 questions.

## Per question

### h1 (graph): Who manages each of the teams?

Expected: Maya Chen manages Payments; Sam Whitaker manages Integrations; Tom Reilly manages Member Experience; Dev Patel manages Platform.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.65 |
| graph | yes | 1.00 | yes | no | yes | 3.67 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Team managers (from MANAGES relationships):**

- **Team:Integrations** — Sam Whitaker, Engineering Manager [Sam Whitaker]
- **Team:Payments** — Maya Chen, Engineering Manager [Maya Chen]
- **Team:Platform** — Dev Patel, Platform Lead [Dev Patel]
- **Team:Member Experience** — Tom Reilly, Engineering Manager [Tom Reilly]

These are the only four teams appearing in the facts, and each has exactly one manager listed. The facts do not state any reporting lines above these managers (e.g., whether Marcus Hale, VP of Engineering, manages them).
*Judge*: All manager-team pairs, titles, the claim that only four teams appear, and the absence of stated reporting lines are supported by the context.

### h2 (graph): Which tools do the services use?

Expected: The services use Airflow, Kafka, PostgreSQL and React.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.83 |
| graph | yes | 1.00 | yes | no | yes | 3.06 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Service → tool usage as recorded:

- **approval-engine** ("Decides whether a reimbursement request is approved") — uses **Kafka** [Service:approval-engine -USES-> Tool:Kafka]
- **file-ingest** ("Loads employer eligibility files") — uses **Airflow** [Service:file-ingest -USES-> Tool:Airflow] and **Kafka** [Service:file-ingest -USES-> Tool:Kafka]
- **member-web** ("The member-facing web app") — uses **React** [Service:member-web -USES-> Tool:React]
- **payout-service** ("Sends reimbursement payouts to members and education providers") — uses **PostgreSQL** [Service:payout-service -USES-> Tool:PostgreSQL]

Note: the facts also link tools to projects rather than services (e.g., Terraform is used by Payout Ledger Rewrite, Member Dashboard Redesign, Observability Migration, and SOC 2 Type II Audit 2026), but no service-level Terraform usage is recorded.
*Judge*: All service-tool usages, descriptions, and the Terraform project-level note match the context exactly.

### h3 (graph): Which teams own the services affected by incidents that Nora Lindqvist commanded?

Expected: Nora Lindqvist commanded the March 2026 payout delay, which affected approval-engine and payout-service. Those services are owned by Integrations and Payments.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.74 |
| graph | yes | 1.00 | yes | no | yes | 3.28 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Nora Lindqvist commanded only the March 2026 payout delay [Incident:March 2026 payout delay], which affected two services:

- **approval-engine** — owned by **Team:Integrations** [Service:approval-engine -SENDS_EVENTS_TO-> ...; Team:Integrations -OWNS-> Service:approval-engine]
- **payout-service** — owned by **Team:Payments** [Team:Payments -OWNS-> Service:payout-service]

(Note: Nora also *responded to* the July 2026 dashboard outage, which affected member-web, owned by Team:Member Experience — but she did not command that incident.)
*Judge*: Every claim — Nora's single commanded incident, the two affected services and their owning teams, and her response role in the July outage — matches the context triples.

### h4 (graph): Who manages the team that owns the service affected by the July 2026 dashboard outage?

Expected: The July 2026 dashboard outage affected member-web, which Member Experience owns. Tom Reilly manages that team.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.42 |
| graph | yes | 1.00 | yes | no | yes | 2.75 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: The July 2026 dashboard outage affected the **member-web** service [Incident:July 2026 dashboard outage -AFFECTED-> Service:member-web], which is owned by the **Member Experience** team [Team:Member Experience -OWNS-> Service:member-web]. That team is managed by **Tom Reilly**, Engineering Manager [Person:Tom Reilly -MANAGES-> Team:Member Experience] [Tom Reilly: title=Engineering Manager].
*Judge*: Each claim about the outage's affected service, its owning team, and Tom Reilly's management role and title appears directly in the context.
