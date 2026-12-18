# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-18 16:20

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 25% (1/4) | 100% (2/2) | 100% (4/4) | 2 | 0 | 1.8 | 3.0 |
| vector | vector | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.6 | 2.3 |
| vector | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.1 | 2.1 |
| vector | all | 10 | 70% (7/10) | 100% (8/8) | 100% (10/10) | 2 | 0 | 1.4 | 3.0 |
| graph | graph | 4 | 100% (4/4) | 100% (4/4) | 100% (4/4) | 0 | 0 | 3.9 | 4.8 |
| graph | vector | 3 | 0% (0/3) | 100% (1/1) | 100% (1/1) | 2 | 0 | 1.8 | 3.3 |
| graph | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 2.2 | 4.4 |
| graph | all | 10 | 70% (7/10) | 100% (8/8) | 100% (8/8) | 2 | 0 | 3.1 | 4.8 |

## Targets

- **vector**: faithfulness 100% (8/8) vs target 90% (met); max latency 3.0 s vs target 30 s (met).
- **graph**: faithfulness 100% (8/8) vs target 90% (met); max latency 4.8 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| g1 | graph | graph | graph | yes |
| g2 | graph | tie | graph | no |
| g3 | graph | graph | graph | yes |
| g4 | graph | graph | graph | yes |
| v1 | vector | vector | vector | yes |
| v2 | vector | vector | vector | yes |
| v3 | vector | vector | vector | yes |
| b1 | both | tie | tie | yes |
| b2 | both | tie | tie | yes |
| b3 | both | tie | tie | yes |

Expected winner matched on 9 of 10 questions.

## Per question

### g1 (graph): Which projects use the tool that caused the March 2026 payout delay?

Expected: The delay was caused by Kafka. Kafka is used by Employer File Ingestion v2 and Reimbursement Approval Automation.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.81 |
| graph | yes | 1.00 | yes | no | yes | 3.18 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: The March 2026 payout delay was caused by Kafka, due to a consumer group rebalance loop [March 2026 payout delay].

Projects that use Kafka:
- **Employer File Ingestion v2** [Project:Employer File Ingestion v2]
- **Reimbursement Approval Automation** [Project:Reimbursement Approval Automation]

(For context, the services using Kafka are approval-engine and file-ingest [Service:approval-engine, Service:file-ingest], but the question asked about projects.)
*Judge*: All claims—the Kafka cause of the March 2026 delay, the two Kafka-using projects, and the two Kafka-using services—match the context exactly.

### g2 (graph): Which decisions did Marcus Hale approve, and for which projects?

Expected: ADR-012 (Payout Ledger Rewrite), ADR-018 (Observability Migration) and ADR-021 (SOC 2 Type II Audit 2026).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.74 |
| graph | yes | 1.00 | yes | no | yes | 3.09 |

**vector**: **Decisions Marcus Hale approved (per the passages):**

| Decision | Project |
|---|---|
| ADR-012: Database for the payout ledger — approved at the 2026-02-10 architecture review; Payments to start migration in March [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger] | Not stated in the passages (the ADR concerns the payout ledger) |
| ADR-021: Vanta for SOC 2 evidence collection — Accepted 2026-06-03, proposed by Rachel Adams [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection] | SOC 2 Type II Audit 2026 [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection] |
| ADR-018: Move observability from Datadog to Grafana — Accepted 2026-04-22, proposed by Dev Patel [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana] | Observability Migration [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana] |

**Missing / not covered:** ADR-020 (the dual-approval rule arising from the SOC 2 finding) is mentioned, but the passages do not say who approved it [project_soc2_type2_2026.md#Findings]. The passages also don't list any other decisions Marcus Hale approved beyond these.
*Judge*: Every claim about the ADRs, dates, proposers, approvers, and projects matches the context, and the noted gaps are accurate.

**graph**: Marcus Hale (VP of Engineering) approved three decisions:

- **ADR-012: PostgreSQL for the payout ledger** (2026-02-10) — for the **Payout Ledger Rewrite** project [ADR-012: PostgreSQL for the payout ledger]
- **ADR-018: Move observability from Datadog to Grafana** (2026-04-22) — for the **Observability Migration** project [ADR-018: Move observability from Datadog to Grafana]
- **ADR-021: Vanta for SOC 2 evidence collection** (2026-06-03) — for the **SOC 2 Type II Audit 2026** project [ADR-021: Vanta for SOC 2 evidence collection]

He is not recorded as approving ADR-020: Dual approval for payouts over $5,000 (Reimbursement Approval Automation), which was approved by Maya Chen and Rachel Adams.
*Judge*: All approvals, dates, project associations, titles, and the ADR-020 approvers match the context exactly.

### g3 (graph): Who manages the teams that own the services affected by incidents in 2026?

Expected: Maya Chen (Payments, payout-service), Sam Whitaker (Integrations, file-ingest and approval-engine) and Tom Reilly (Member Experience, member-web).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.70 |
| graph | yes | 1.00 | yes | no | yes | 4.71 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Services affected by 2026 incidents and their owning teams**

- July 2026 dashboard outage (SEV-1) affected member-web [July 2026 dashboard outage], owned by Team:Member Experience [Team:Member Experience]
- March 2026 payout delay (SEV-2) affected approval-engine and payout-service [March 2026 payout delay]; approval-engine and file-ingest are owned by Team:Integrations [Team:Integrations], payout-service by Team:Payments [Team:Payments]
- May 2026 employer file rejection (SEV-3) affected file-ingest [May 2026 employer file rejection], owned by Team:Integrations [Team:Integrations]

**Managers of those teams**

- Team:Member Experience — Tom Reilly [Tom Reilly]
- Team:Integrations — Sam Whitaker [Sam Whitaker]
- Team:Payments — Maya Chen [Maya Chen]

So the three managers are Tom Reilly, Sam Whitaker and Maya Chen. (Dev Patel manages Team:Platform, but Platform owns none of the incident-affected services.)
*Judge*: Every incident, service, ownership, and manager claim matches the context, and the note about Platform owning no affected services is consistent with the absence of any such ownership edge.

### g4 (graph): Who worked on the 2026 SOC 2 audit and also on a project that uses Kafka?

Expected: Elena Petrova. She worked on the SOC 2 Type II Audit 2026 and led Employer File Ingestion v2, which uses Kafka.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no (manual) | 1.00 | yes | no | yes | 3.02 |
| graph | yes | 1.00 | yes | no | yes | 4.75 |

**vector**: **No overlap can be established from these passages.**

- The 2026 SOC 2 Type II audit team was Rachel Adams (lead, Compliance), Maya Chen (payments controls), Elena Petrova (data intake controls), and Nora Lindqvist (infrastructure and monitoring controls) [project_soc2_type2_2026.md#Project: SOC 2 Type II Audit 2026].
- The project that uses Kafka is Reimbursement Approval Automation, where each decision is published as an event on Kafka (ADR-023); the only person named on it is Priya, who joined from Payments to build the payout-service side [project_reimbursement_approval_automation.md#What we built].

Priya is not listed among the SOC 2 audit participants, and none of the four audit participants are named on the Kafka project. The passages do not state who else worked on the reimbursement project, so a shared person can't be confirmed.

One indirect link: the dual-approval rule for payouts over $5,000 (ADR-020) came out of the 2026 SOC 2 audit and was implemented in the reimbursement/payout flow [project_reimbursement_approval_automation.md#What we built] [adr_020_dual_approval.md#Context] — but no individual is credited for that work.
*Judge*: Every claim about the audit team, the Kafka project, Priya, and the ADR-020 dual-approval link is directly supported by the cited passages, and the answer correctly notes what the context does not state.

**graph**: **Elena Petrova** is the only person who fits both conditions.

- She works on **SOC 2 Type II Audit 2026** [Elena Petrova] and on **Employer File Ingestion v2** [Elena Petrova], a project that uses **Kafka** [Employer File Ingestion v2].

Other people on the 2026 audit do not qualify:
- **Maya Chen** works on the audit and on Payout Ledger Rewrite, which uses PostgreSQL, not Kafka [Maya Chen] [Payout Ledger Rewrite].
- **Nora Lindqvist** works on the audit and on Observability Migration, which uses Grafana and Terraform, not Kafka [Nora Lindqvist] [Observability Migration].
- **Rachel Adams** leads the audit but has no listed work on any Kafka-using project [Rachel Adams].

Note: the audit project itself is not recorded as using Kafka — it uses Grafana, Terraform and Vanta [SOC 2 Type II Audit 2026].
*Judge*: Every claim about who works on the 2026 audit, their project assignments, and which tools those projects use matches the context, and Elena Petrova is indeed the only qualifying person.

### v1 (vector): Why did the team choose PostgreSQL over DynamoDB for the payout ledger?

Expected: The ledger needs double-entry bookkeeping with multi-row transactions and balance constraints, which DynamoDB's limited transactions don't support well, and PostgreSQL allows reporting in plain SQL instead of a separate export.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.34 |
| graph | no | 0.00 | n/a | yes | n/a | 1.79 |

**vector**: **Reasons for choosing PostgreSQL (ADR-012):**

- **Correctness/consistency:** PostgreSQL offers full multi-row transactions and constraints that enforce balance at the database level, which matches how a ledger must behave [adr_012_postgresql_payout_ledger.md#Decision][adr_012_postgresql_payout_ledger.md#Options].
- **Reporting:** Plain SQL reporting removes the custom export job to a warehouse that Finance depends on; with DynamoDB, reporting required that separate export [adr_012_postgresql_payout_ledger.md#Options][adr_012_postgresql_payout_ledger.md#Decision][meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger].
- **DynamoDB's limitations:** Its transactions are limited in size and number of items [adr_012_postgresql_payout_ledger.md#Options], and the existing set of DynamoDB payout tables was hard to reconcile [team_payments.md#What we own].

**Trade-off discussed:** PostgreSQL on the managed service costs a little more than the current DynamoDB tables, but that is offset by removing the export job Finance relies on [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger].

**Outcome:** Marcus Hale approved ADR-012, with Payments starting the migration in March; Maya confirmed Payments can own the schema migrations [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger]. DynamoDB remains in use for the session store, which needs no reporting [adr_012_postgresql_payout_ledger.md#Decision].
*Judge*: Every claim about PostgreSQL's advantages, DynamoDB's limits, the cost trade-off, and the ADR-012 outcome is directly stated in the cited context.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### v2 (vector): What caused the July 2026 dashboard outage, and what follow-ups were agreed?

Expected: A Terraform change was applied to production from a two-day-old plan that removed a load balancer listener rule. Follow-ups were applying only plans created in the same pipeline run, a second reviewer for load balancer changes, and a synthetic sign-in check.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.64 |
| graph | no | 0.67 | yes | no | yes | 3.30 |

**vector**: **Cause:** A Terraform change to the new dashboard's load balancer was applied to production using a plan that was two days old. Because the plan was stale, it removed a listener rule that had been added in the meantime, so traffic stopped reaching member-web [incident_2026_07_21_dashboard_outage.md#What happened]. The incident review summarizes the root cause as applying an out-of-date Terraform plan to production [incident_2026_07_21_dashboard_outage.md#Root cause].

**Incident details:** INC-2026-0721, 2026-07-21, SEV-1, incident commander Grace Kim, responder Nora Lindqvist [incident_2026_07_21_dashboard_outage.md#Incident review: July 2026 dashboard outage (INC-2026-0721)].

**Follow-ups (all marked done):**
- Production applies must use a plan created in the same pipeline run.
- Require a second reviewer for load balancer changes.
- Add a synthetic sign-in check that pages on failure [incident_2026_07_21_dashboard_outage.md#Follow-ups].

**Context:** The outage followed the launch of the Member Dashboard Redesign, which had reduced status questions to support by about a third [project_member_dashboard_redesign.md#Results].
*Judge*: Every claim about the cause, incident metadata, follow-ups, and the redesign results matches the cited context passages.

**graph**: **Cause:** The July 2026 dashboard outage (2026-07-21, SEV-1) was caused by Terraform — specifically a load balancer change applied to production from a stale plan [July 2026 dashboard outage]. It affected the member-web service [July 2026 dashboard outage], the member-facing web app [member-web].

**Follow-ups:** The facts contain no record of follow-up actions, decisions, or remediation items agreed after this incident — there are no relationships linking the outage to any decision, project, or action item. The only people connected to it are Grace Kim, who commanded it, and Nora Lindqvist, who responded to it [July 2026 dashboard outage].
*Judge*: Every claim — the outage's date, severity, Terraform cause with stale-plan detail, affected member-web service and its description, the incident's only linked people, and the absence of recorded follow-ups — matches the context.

### v3 (vector): What problem was the Employer File Ingestion v2 project meant to solve?

Expected: The nightly cron script failed silently, needed manual reruns, let one bad row block a whole file, and made new employer formats take about three weeks to onboard.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.14 |
| graph | no | 0.00 | n/a | yes | n/a | 1.64 |

**vector**: Employer File Ingestion v2 addressed several problems with the old nightly cron-based loading of employer eligibility files [project_employer_file_ingestion_v2.md#Problem]:

- **No visibility into failures:** When a file failed, nobody knew until members complained that they couldn't apply.
- **Manual recovery:** Retrying meant running the script by hand.
- **All-or-nothing processing:** A single bad row could block an entire file.
- **Slow onboarding:** Adding a new employer format took about three weeks.

The project's results indicate these were largely resolved — failed files are now visible within minutes and new format onboarding takes about a week [project_employer_file_ingestion_v2.md#Results].
*Judge*: Each listed problem and the stated results match the context, and the hedged conclusion about resolution is consistent with the described build.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### b1 (both): Who worked on the most recent SOC 2 audit, and what tools did it use?

Expected: Rachel Adams (lead), Maya Chen, Elena Petrova and Nora Lindqvist; it used Vanta, Terraform and Grafana.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.13 |
| graph | yes | 1.00 | yes | no | yes | 4.40 |

**vector**: **Most recent audit: SOC 2 Type II Audit 2026** (June–November 2026, status: Complete) [project_soc2_type2_2026.md#Project: SOC 2 Type II Audit 2026]

**People:**
- Lead: Rachel Adams (Compliance) [project_soc2_type2_2026.md#Project: SOC 2 Type II Audit 2026]
- Engineering owners: Maya Chen (payments controls), Elena Petrova (data intake controls), Nora Lindqvist (infrastructure and monitoring controls) [project_soc2_type2_2026.md#Project: SOC 2 Type II Audit 2026]

**Tools:**
- Vanta for evidence collection, per ADR-021 — kept from the 2025 Type I audit and connected to cloud accounts and code repositories so evidence is collected automatically [project_soc2_type2_2026.md#Summary] [adr_021_vanta.md#Decision]
- Terraform change history for infrastructure evidence [project_soc2_type2_2026.md#Summary]
- Grafana alert history for monitoring evidence [project_soc2_type2_2026.md#Summary]

Note: the earlier Type I audit (2025) used Datadog for monitoring/alerting evidence, but that is not the most recent audit [project_soc2_type1_2025.md#Summary].
*Judge*: Every claim about the 2026 Type II audit, its people, tools, and the 2025 Type I Datadog detail is directly stated in the cited context.

**graph**: **Most recent audit: SOC 2 Type II Audit 2026** (period 2026-06 to 2026-11, status complete) — more recent than SOC 2 Type I Audit 2025 (2025-05 to 2025-09) [SOC 2 Type II Audit 2026][SOC 2 Type I Audit 2025].

**People involved:**
- Rachel Adams — leads it [Rachel Adams]
- Elena Petrova — works on it [Elena Petrova]
- Maya Chen — works on it [Maya Chen]
- Nora Lindqvist — works on it [Nora Lindqvist]

**Tools used:** Grafana, Terraform, and Vanta [SOC 2 Type II Audit 2026]. Vanta was chosen for SOC 2 evidence collection via ADR-021, proposed by Rachel Adams and approved by Marcus Hale [ADR-021: Vanta for SOC 2 evidence collection].

Related: ADR-020 (dual approval for payouts over $5,000) resulted from this audit [ADR-020: Dual approval for payouts over $5,000].
*Judge*: Every claim about the audit's dates, status, people, tools, ADR-021 authorship/approval, and ADR-020's origin is directly supported by the context.

### b2 (both): Who leads the Observability Migration?

Expected: Dev Patel.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 0.71 |
| graph | yes | 1.00 | yes | no | yes | 2.19 |

**vector**: Dev Patel leads the Observability Migration [project_observability_migration.md#Project: Observability Migration]. The Platform team is responsible for it, with Nora Lindqvist also working on it [project_observability_migration.md#Project: Observability Migration].
*Judge*: All claims about the lead, team, and Nora Lindqvist's involvement match the project context.

**graph**: Dev Patel leads the Observability Migration [Dev Patel], and is the Platform Lead [Dev Patel] managing the Platform team, which runs that project [Dev Patel][Team:Platform].

Others work on the project without leading it: Nora Lindqvist [Nora Lindqvist].
*Judge*: All claims about Dev Patel's leadership, title, team management, and Nora Lindqvist's participation match the context.

### b3 (both): Who was the incident commander for the May 2026 employer file incident?

Expected: Jordan Brooks.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.05 |
| graph | yes | 1.00 | yes | no | yes | 2.25 |

**vector**: The incident commander for the May 2026 employer file rejection (INC-2026-0502) was **Jordan Brooks** [incident_2026_05_02_file_rejection.md#Incident review: May 2026 employer file rejection (INC-2026-0502)]. Elena Petrova was the responder on that incident [incident_2026_05_02_file_rejection.md#Incident review: May 2026 employer file rejection (INC-2026-0502)].
*Judge*: Both the incident commander (Jordan Brooks) and responder (Elena Petrova) for INC-2026-0502 match the context exactly.

**graph**: Jordan Brooks was the incident commander for the May 2026 employer file rejection [Jordan Brooks]. He is a Software Engineer [Jordan Brooks], and the incident occurred on 2026-05-02 with severity SEV-3 [May 2026 employer file rejection]. The incident affected the file-ingest service and was caused by Airflow, specifically a schema check task skipped after a DAG change [May 2026 employer file rejection].
*Judge*: Every claim about Jordan Brooks's role and title, the incident's date and severity, and its affected service and cause appears in the context.
