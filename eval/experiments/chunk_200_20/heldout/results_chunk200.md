# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-18 17:27

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 0% (0/4) | 100% (1/1) | 100% (4/4) | 3 | 0 | 1.1 | 2.3 |
| vector | all | 4 | 0% (0/4) | 100% (1/1) | 100% (4/4) | 3 | 0 | 1.1 | 2.3 |
| graph | graph | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 2.8 | 3.4 |
| graph | all | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 2.8 | 3.4 |

## Targets

- **vector**: faithfulness 100% (1/1) vs target 90% (met); max latency 2.3 s vs target 30 s (met).
- **graph**: faithfulness 100% (4/4) vs target 90% (met); max latency 3.4 s vs target 30 s (met).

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
| vector | no | 0.50 | yes | no | yes | 1.46 |
| graph | yes | 1.00 | yes | no | yes | 3.42 |

**vector**: **Managers listed in the passages:**

- **Integrations team** — Sam Whitaker [team_integrations.md#Integrations team]
- **Member Experience team** — Tom Reilly [team_member_experience.md#Member Experience team]

**Missing:** The passages reference a **Payments** team (its product manager, Aisha Bello, is shared with Integrations), but no Payments manager is named [team_integrations.md#Integrations team].
*Judge*: Both named managers and the shared-PM detail match the context, and the note about the unnamed Payments manager is an accurate observation of absence.

**graph**: - **Integrations** — managed by Sam Whitaker [Sam Whitaker]
- **Member Experience** — managed by Tom Reilly [Tom Reilly]
- **Payments** — managed by Maya Chen [Maya Chen]
- **Platform** — managed by Dev Patel [Dev Patel]

Note: the facts also show Aisha Bello supporting both Integrations and Payments in a product manager role, but no "manages" relationship is recorded for her [Aisha Bello].
*Judge*: Each team-manager pairing and the note about Aisha Bello's SUPPORTS-only relationship match the context exactly.

### h2 (graph): Which tools do the services use?

Expected: The services use Airflow, Kafka, PostgreSQL and React.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 2.28 |
| graph | yes | 1.00 | yes | no | yes | 2.76 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Service → tool usage as recorded:

- **approval-engine** — Kafka [approval-engine]
- **file-ingest** — Airflow, Kafka [file-ingest]
- **member-web** — React [member-web]
- **payout-service** — PostgreSQL [payout-service]

Note: the facts also record tool usage at the project level (e.g. Terraform for Payout Ledger Rewrite, Member Dashboard Redesign, Observability Migration and SOC 2 Type II Audit 2026), but no other service-to-tool links are given.
*Judge*: All service-to-tool links and the project-level Terraform usages match the context exactly, and the note about no other service links is accurate.

### h3 (graph): Which teams own the services affected by incidents that Nora Lindqvist commanded?

Expected: Nora Lindqvist commanded the March 2026 payout delay, which affected approval-engine and payout-service. Those services are owned by Integrations and Payments.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.73 |
| graph | yes | 1.00 | yes | no | yes | 2.92 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Nora Lindqvist commanded only the March 2026 payout delay [Nora Lindqvist], which affected two services [March 2026 payout delay]:

- **approval-engine** — owned by Team:Integrations [Team:Integrations]
- **payout-service** — owned by Team:Payments [Team:Payments]

(Note: she responded to the July 2026 dashboard outage, but did not command it [Nora Lindqvist].)
*Judge*: Every claim — Nora's sole command of the March 2026 payout delay, its two affected services and their owning teams, and her responder (not commander) role in the July outage — matches the context.

### h4 (graph): Who manages the team that owns the service affected by the July 2026 dashboard outage?

Expected: The July 2026 dashboard outage affected member-web, which Member Experience owns. Tom Reilly manages that team.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.42 |
| graph | yes | 1.00 | yes | no | yes | 2.64 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: The July 2026 dashboard outage affected the **member-web** service [July 2026 dashboard outage], which is owned by the **Member Experience** team [Team:Member Experience]. That team is managed by **Tom Reilly**, an Engineering Manager [Tom Reilly].
*Judge*: Each claim — the outage affecting member-web, Member Experience owning it, and Tom Reilly managing that team as an Engineering Manager — is directly stated in the context.
