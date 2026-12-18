# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-18 10:04

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 25% (1/4) | 100% (1/1) | 100% (4/4) | 3 | 0 | 1.0 | 2.5 |
| vector | vector | 3 | 67% (2/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.6 | 1.8 |
| vector | both | 3 | 67% (2/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 0.9 | 2.6 |
| vector | all | 10 | 50% (5/10) | 100% (7/7) | 100% (10/10) | 3 | 0 | 1.1 | 2.6 |
| graph | graph | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 4.1 | 5.0 |
| graph | vector | 3 | 0% (0/3) | 100% (1/1) | 100% (1/1) | 2 | 0 | 1.9 | 3.5 |
| graph | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 2.6 | 4.7 |
| graph | all | 10 | 70% (7/10) | 100% (8/8) | 100% (8/8) | 2 | 0 | 3.3 | 5.0 |

## Targets

- **vector**: faithfulness 100% (7/7) vs target 90% (met); max latency 2.6 s vs target 30 s (met).
- **graph**: faithfulness 100% (8/8) vs target 90% (met); max latency 5.0 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| g1 | graph | graph | graph | yes |
| g2 | graph | tie | graph | no |
| g3 | graph | graph | graph | yes |
| g4 | graph | graph | graph | yes |
| v1 | vector | vector | vector | yes |
| v2 | vector | neither | vector | no |
| v3 | vector | vector | vector | yes |
| b1 | both | graph | tie | no |
| b2 | both | tie | tie | yes |
| b3 | both | tie | tie | yes |

Expected winner matched on 7 of 10 questions.

## Per question

### g1 (graph): Which projects use the tool that caused the March 2026 payout delay?

Expected: The delay was caused by Kafka. Kafka is used by Employer File Ingestion v2 and Reimbursement Approval Automation.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.82 |
| graph | yes | 1.00 | yes | no | yes | 3.61 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Tool:** Kafka — the March 2026 payout delay was caused by Kafka (consumer group rebalance loop) [Incident:March 2026 payout delay].

**Projects that use Kafka:**
- **Employer File Ingestion v2** [Project:Employer File Ingestion v2 -USES-> Tool:Kafka]
- **Reimbursement Approval Automation** [Project:Reimbursement Approval Automation -USES-> Tool:Kafka] — also the subject of ADR-023, which chose Kafka for publishing approval events [Decision:ADR-023: Publish approval events on Kafka -CHOSE-> Tool:Kafka]

(For context, the services using Kafka are approval-engine and file-ingest [Service:approval-engine -USES-> Tool:Kafka], [Service:file-ingest -USES-> Tool:Kafka], but the facts list no other projects tied to Kafka.)
*Judge*: Every claim about Kafka's role in the March 2026 incident, the two Kafka-using projects, ADR-023, and the Kafka-using services matches the context.

### g2 (graph): Which decisions did Marcus Hale approve, and for which projects?

Expected: ADR-012 (Payout Ledger Rewrite), ADR-018 (Observability Migration) and ADR-021 (SOC 2 Type II Audit 2026).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.50 |
| graph | yes | 1.00 | yes | no | yes | 3.15 |

**vector**: Marcus Hale approved three decisions:

1. **ADR-012 — Database for the payout ledger.** Approved at the 2026-02-10 architecture review, where he chaired the meeting; Payments will start the migration in March [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger]. The passage doesn't name a formal project label for this one beyond the payout ledger database.

2. **ADR-018 — Move observability from Datadog to Grafana.** Accepted 2026-04-22, proposed by Dev Patel, approved by Marcus Hale — Project: **Observability Migration** [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana].

3. **ADR-021 — Vanta for SOC 2 evidence collection.** Accepted 2026-06-03, proposed by Rachel Adams, approved by Marcus Hale — Project: **SOC 2 Type II Audit 2026** [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection]. The decision is to keep using Vanta (as in the 2025 Type I audit) and connect it to cloud accounts and code repositories for automatic evidence collection [adr_021_vanta.md#Decision].

Note: the passages list only these three approvals; there may be other decisions Marcus Hale approved that aren't covered here.
*Judge*: Every claim about the three ADRs, their dates, proposers, approvers, projects, and the ADR-012 outcome is directly supported by the context, and the closing note only flags a limitation.

**graph**: Marcus Hale (VP of Engineering) approved three decisions:

| Decision | Date | Project |
|---|---|---|
| ADR-012: PostgreSQL for the payout ledger | 2026-02-10 | Payout Ledger Rewrite |
| ADR-018: Move observability from Datadog to Grafana | 2026-04-22 | Observability Migration |
| ADR-021: Vanta for SOC 2 evidence collection | 2026-06-03 | SOC 2 Type II Audit 2026 |

Sources: [Marcus Hale], [ADR-012: PostgreSQL for the payout ledger], [ADR-018: Move observability from Datadog to Grafana], [ADR-021: Vanta for SOC 2 evidence collection], [Payout Ledger Rewrite], [Observability Migration], [SOC 2 Type II Audit 2026]

He did not approve ADR-020 (Dual approval for payouts over $5,000) — that was approved by Maya Chen and Rachel Adams.
*Judge*: All approvals, dates, projects, titles, and the ADR-020 approvers match the context exactly.

### g3 (graph): Who manages the teams that own the services affected by incidents in 2026?

Expected: Maya Chen (Payments, payout-service), Sam Whitaker (Integrations, file-ingest and approval-engine) and Tom Reilly (Member Experience, member-web).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.50 |
| graph | yes | 1.00 | yes | no | yes | 4.99 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Incidents and the services they affected:**

- **July 2026 dashboard outage** (SEV-1) → member-web [Incident:July 2026 dashboard outage]
- **March 2026 payout delay** (SEV-2) → approval-engine and payout-service [Incident:March 2026 payout delay]
- **May 2026 employer file rejection** (SEV-3) → file-ingest [Incident:May 2026 employer file rejection]

**Owning teams and their managers:**

| Service | Owning team | Manager |
|---|---|---|
| member-web | Team:Member Experience [Team:Member Experience -OWNS-> Service:member-web] | Tom Reilly [Person:Tom Reilly -MANAGES-> Team:Member Experience] |
| approval-engine | Team:Integrations [Team:Integrations -OWNS-> Service:approval-engine] | Sam Whitaker [Person:Sam Whitaker -MANAGES-> Team:Integrations] |
| payout-service | Team:Payments [Team:Payments -OWNS-> Service:payout-service] | Maya Chen [Person:Maya Chen -MANAGES-> Team:Payments] |
| file-ingest | Team:Integrations [Team:Integrations -OWNS-> Service:file-ingest] | Sam Whitaker |

**Answer:** Three managers — Tom Reilly (Member Experience), Sam Whitaker (Integrations, covering two of the four affected services), and Maya Chen (Payments).

Note: the facts show who manages what, but not whether any of these managers had a role in the incidents themselves.
*Judge*: All incident severities, affected services, team ownership, and manager assignments match the context, and the closing note only flags absent information.

### g4 (graph): Who worked on the 2026 SOC 2 audit and also on a project that uses Kafka?

Expected: Elena Petrova. She worked on the SOC 2 Type II Audit 2026 and led Employer File Ingestion v2, which uses Kafka.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 1.14 |
| graph | yes | 1.00 | yes | no | yes | 4.58 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Elena Petrova** is the only person who fits both.

- She works on the 2026 audit: [Elena Petrova -WORKS_ON-> Project:SOC 2 Type II Audit 2026]
- She works on a Kafka-using project: [Elena Petrova -WORKS_ON-> Project:Employer File Ingestion v2], and [Project:Employer File Ingestion v2 -USES-> Tool:Kafka]

The other people on the 2026 audit don't match: [Maya Chen] works on Payout Ledger Rewrite (PostgreSQL, Terraform), [Nora Lindqvist] works on Observability Migration (Grafana, Terraform), and [Rachel Adams] leads the SOC 2 Type II and Type I audits — none of those projects list Kafka. Note that Aisha Bello and Jordan Brooks do work on Employer File Ingestion v2, but the facts don't connect them to the 2026 audit.
*Judge*: Every claim (Elena's audit and Kafka-project work, the other 2026 audit members' projects and their tools, and Aisha/Jordan's lack of audit ties) is directly supported by the context.

### v1 (vector): Why did the team choose PostgreSQL over DynamoDB for the payout ledger?

Expected: The ledger needs double-entry bookkeeping with multi-row transactions and balance constraints, which DynamoDB's limited transactions don't support well, and PostgreSQL allows reporting in plain SQL instead of a separate export.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.58 |
| graph | no | 0.00 | n/a | yes | n/a | 1.95 |

**vector**: The team chose PostgreSQL for the payout ledger because:

- **Transactions and constraints match ledger requirements** — the ledger needs double-entry bookkeeping where every payout writes entries that must balance, written together or not at all [adr_012_postgresql_payout_ledger.md#Context][adr_012_postgresql_payout_ledger.md#Decision].
- **SQL reporting** removes the custom export Finance depends on, since Finance needs ad hoc reporting across months [adr_012_postgresql_payout_ledger.md#Decision][adr_012_postgresql_payout_ledger.md#Context].
- **The prior DynamoDB approach was problematic** — payouts were tracked in a set of DynamoDB tables that were hard to reconcile [team_payments.md#What we own].

Note that DynamoDB is still used for the session store, which needs no reporting [adr_012_postgresql_payout_ledger.md#Decision].

The decision was formalized in ADR-012, status Accepted, dated 2026-02-10, proposed by Luis Ortega under the Payout Ledger Rewrite project [adr_012_postgresql_payout_ledger.md#ADR-012: PostgreSQL for the payout ledger].
*Judge*: Every claim about the ledger's double-entry needs, SQL reporting, the prior DynamoDB tables, the session store, and ADR-012's metadata is directly stated in the cited context.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### v2 (vector): What caused the July 2026 dashboard outage, and what follow-ups were agreed?

Expected: A Terraform change was applied to production from a two-day-old plan that removed a load balancer listener rule. Follow-ups were applying only plans created in the same pipeline run, a second reviewer for load balancer changes, and a synthetic sign-in check.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.67 | yes | no | yes | 1.82 |
| graph | no | 0.67 | yes | no | yes | 3.49 |

**vector**: **Cause:** The outage was caused by applying an out-of-date Terraform plan to production [incident_2026_07_21_dashboard_outage.md#Root cause].

**Context:** The incident (INC-2026-0721) occurred on 2026-07-21, was rated SEV-1, with Grace Kim as incident commander and Nora Lindqvist responding [incident_2026_07_21_dashboard_outage.md#Incident review: July 2026 dashboard outage (INC-2026-0721)]. member-web was down for 47 minutes, during which members could not sign in or see request status [incident_2026_07_21_dashboard_outage.md#Impact].

**Follow-ups:** Not covered — the passages do not state any agreed follow-up actions or remediation items from the incident review.
*Judge*: Every claim about the cause, incident metadata, and impact matches the context, and the follow-up note only flags absent information.

**graph**: **Cause:** The July 2026 dashboard outage (2026-07-21, SEV-1) was caused by Terraform — specifically a "load balancer change applied to production from a stale plan" [Incident:July 2026 dashboard outage -CAUSED_BY-> Tool:Terraform]. It affected the member-web service [Incident:July 2026 dashboard outage -AFFECTED-> Service:member-web], the member-facing web app owned by the Member Experience team [Service:member-web][Team:Member Experience -OWNS-> Service:member-web]. Grace Kim commanded the incident and Nora Lindqvist responded to it [Person:Grace Kim -COMMANDED-> Incident:July 2026 dashboard outage][Person:Nora Lindqvist -RESPONDED_TO-> Incident:July 2026 dashboard outage].

**Follow-ups:** The facts contain no follow-up actions, remediation items, or decisions resulting from this incident — there are no relationships linking the incident to any ADR, project, or action item. So I can't say what was agreed.
*Judge*: Every claim about the outage's cause, affected service, ownership, responders, and the absence of linked follow-ups matches the context.

### v3 (vector): What problem was the Employer File Ingestion v2 project meant to solve?

Expected: The nightly cron script failed silently, needed manual reruns, let one bad row block a whole file, and made new employer formats take about three weeks to onboard.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.12 |
| graph | no | 0.00 | n/a | yes | n/a | 1.59 |

**vector**: Employer File Ingestion v2 addressed several problems with the old nightly cron script that loaded employer eligibility files [project_employer_file_ingestion_v2.md#Problem]:

- **Silent failures:** When a file failed, nobody noticed until members complained they couldn't apply.
- **Manual recovery:** Retrying a failed load meant running the script by hand.
- **All-or-nothing processing:** A single bad row could block an entire file.
- **Slow format onboarding:** Adding a new employer format took about three weeks.

The results section indicates these were addressed: failed files are now visible within minutes, and onboarding a new format takes about a week [project_employer_file_ingestion_v2.md#Results].
*Judge*: Every listed problem and the stated results are directly supported by the Problem and Results sections of the context.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### b1 (both): Who worked on the most recent SOC 2 audit, and what tools did it use?

Expected: Rachel Adams (lead), Maya Chen, Elena Petrova and Nora Lindqvist; it used Vanta, Terraform and Grafana.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.57 | yes | no | yes | 2.61 |
| graph | yes | 1.00 | yes | no | yes | 4.69 |

**vector**: **Most recent audit:** SOC 2 Type II Audit 2026 — the company's most recent compliance audit, which checks that controls actually worked over a six-month window [project_soc2_type2_2026.md#Summary].

**People named:** The passages don't give a full list of audit participants. The only people identified are those on the audit's ADR: Rachel Adams proposed ADR-021 (Vanta for SOC 2 evidence collection) and Marcus Hale approved it [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection].

**Tools used:**
- **Vanta** — evidence collection, connected to cloud accounts and code repositories so evidence is collected automatically; it had also been used for the 2025 Type I audit [adr_021_vanta.md#Decision] [project_soc2_type2_2026.md#Summary].
- **Terraform** — infrastructure evidence came from its change history [project_soc2_type2_2026.md#Summary].
- **Grafana** — monitoring evidence came from its alert history [project_soc2_type2_2026.md#Summary].

(Note: the earlier 2025 Type I audit used Datadog for monitoring/alerting evidence, not Grafana [project_soc2_type1_2025.md#Summary].)
*Judge*: Every claim about the audit, named individuals, and tools matches the cited context passages.

**graph**: **Most recent audit: SOC 2 Type II Audit 2026** (period 2026-06 to 2026-11, status complete) [SOC 2 Type II Audit 2026] — more recent than SOC 2 Type I Audit 2025 (2025-05 to 2025-09) [SOC 2 Type I Audit 2025].

**People connected to it:**
- Rachel Adams (Compliance Lead) — leads it [Rachel Adams]
- Elena Petrova (Staff Software Engineer) — works on it [Elena Petrova]
- Maya Chen (Engineering Manager) — works on it [Maya Chen]
- Nora Lindqvist (Site Reliability Engineer) — works on it [Nora Lindqvist]

**Tools it used:** Grafana, Terraform, and Vanta [SOC 2 Type II Audit 2026]. Vanta was selected for SOC 2 evidence collection via ADR-021 (proposed by Rachel Adams, approved by Marcus Hale) [ADR-021: Vanta for SOC 2 evidence collection] [Rachel Adams] [Marcus Hale].

Note: the facts don't state each person's role or contribution within the audit, only the connections above.
*Judge*: Every claim about the audit's dates, status, participants, tools, and ADR-021 details matches the context.

### b2 (both): Who leads the Observability Migration?

Expected: Dev Patel.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 0.69 |
| graph | yes | 1.00 | yes | no | yes | 2.55 |

**vector**: Dev Patel leads the Observability Migration [project_observability_migration.md#Project: Observability Migration]. The project is run by the Platform team, with Nora Lindqvist also working on it [project_observability_migration.md#Project: Observability Migration].
*Judge*: All claims about the lead, team, and Nora Lindqvist's involvement match the project context.

**graph**: **Dev Patel** leads the Observability Migration [Dev Patel -LEADS-> Project:Observability Migration]. He is the Platform Lead [Dev Patel: title=Platform Lead] and manages the Platform team [Dev Patel -MANAGES-> Team:Platform], which runs that project [Team:Platform -RUNS-> Project:Observability Migration].

Related context: the migration runs 2026-04 to 2026-11 and is still in progress [Observability Migration: period=2026-04 to 2026-11; status=in progress], replacing Datadog with Grafana [Project:Observability Migration -REPLACES-> Tool:Datadog; -USES-> Tool:Grafana]. Nora Lindqvist also works on it [Nora Lindqvist -WORKS_ON-> Project:Observability Migration], but the facts do not list her as a lead.
*Judge*: Every claim about Dev Patel's role, the Platform team, the migration's timeline and tooling, and Nora Lindqvist's involvement is directly supported by the context.

### b3 (both): Who was the incident commander for the May 2026 employer file incident?

Expected: Jordan Brooks.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 0.95 |
| graph | yes | 1.00 | yes | no | yes | 2.62 |

**vector**: Jordan Brooks was the incident commander for INC-2026-0502, the May 2026 employer file rejection (SEV-3, dated 2026-05-02), with Elena Petrova as a responder [incident_2026_05_02_file_rejection.md#Incident review: May 2026 employer file rejection (INC-2026-0502)].
*Judge*: All details—incident ID, date, severity, commander, and responder—match the context exactly.

**graph**: Jordan Brooks was the incident commander for the May 2026 employer file rejection [Jordan Brooks -COMMANDED-> Incident:May 2026 employer file rejection]. He is a Software Engineer [Jordan Brooks] and responded to the incident [Jordan Brooks -RESPONDED_TO-> Incident:May 2026 employer file rejection].

For context, the incident occurred on 2026-05-02 with severity SEV-3 [May 2026 employer file rejection], affected the file-ingest service [Incident:May 2026 employer file rejection -AFFECTED-> Service:file-ingest], and was caused by Airflow (schema check task skipped after a DAG change) [Incident:May 2026 employer file rejection -CAUSED_BY-> Tool:Airflow]. Elena Petrova also responded to it [Elena Petrova -RESPONDED_TO-> Incident:May 2026 employer file rejection], but the facts do not state her role beyond responding.
*Judge*: Every claim about Jordan Brooks, the incident's date, severity, affected service, cause, and Elena Petrova's response is directly supported by the context.
