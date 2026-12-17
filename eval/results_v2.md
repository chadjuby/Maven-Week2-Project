# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-17 12:53

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 25% (1/4) | 100% (2/2) | 100% (4/4) | 2 | 0 | 1.8 | 15.4 |
| vector | vector | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.7 | 2.4 |
| vector | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.1 | 2.2 |
| vector | all | 10 | 70% (7/10) | 100% (8/8) | 100% (10/10) | 2 | 0 | 1.4 | 15.4 |
| graph | graph | 4 | 75% (3/4) | 100% (3/3) | 75% (3/4) | 1 | 0 | 2.8 | 11.3 |
| graph | vector | 3 | 0% (0/3) | 100% (1/1) | 100% (1/1) | 2 | 0 | 1.5 | 3.2 |
| graph | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 2.0 | 3.8 |
| graph | all | 10 | 60% (6/10) | 100% (7/7) | 88% (7/8) | 3 | 0 | 2.8 | 11.3 |

## Targets

- **vector**: faithfulness 100% (8/8) vs target 90% (met); max latency 15.4 s vs target 30 s (met).
- **graph**: faithfulness 100% (7/7) vs target 90% (met); max latency 11.3 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| g1 | graph | graph | graph | yes |
| g2 | graph | tie | graph | no |
| g3 | graph | neither | graph | no |
| g4 | graph | graph | graph | yes |
| v1 | vector | vector | vector | yes |
| v2 | vector | vector | vector | yes |
| v3 | vector | vector | vector | yes |
| b1 | both | tie | tie | yes |
| b2 | both | tie | tie | yes |
| b3 | both | tie | tie | yes |

Expected winner matched on 8 of 10 questions.

## Per question

### g1 (graph): Which projects use the tool that caused the March 2026 payout delay?

Expected: The delay was caused by Kafka. Kafka is used by Employer File Ingestion v2 and Reimbursement Approval Automation.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.82 |
| graph | yes | 1.00 | yes | no | yes | 2.82 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Tool:** Kafka — the March 2026 payout delay was caused by Kafka (consumer group rebalance loop) [March 2026 payout delay].

**Projects that use Kafka:**
- **Employer File Ingestion v2** [Employer File Ingestion v2] — period 2026-02 to 2026-08, status complete
- **Reimbursement Approval Automation** [Reimbursement Approval Automation] — period 2026-03 to 2026-10, status complete

(For context, the projects not listed — Payout Ledger Rewrite uses PostgreSQL, and no tool is recorded for Observability Migration or the SOC 2 Type II Audit 2026.)
*Judge*: All claims about Kafka's role in the March 2026 incident, the Kafka-using projects with their periods and statuses, and the absence of tool links for the other projects match the context.

### g2 (graph): Which decisions did Marcus Hale approve, and for which projects?

Expected: ADR-012 (Payout Ledger Rewrite), ADR-018 (Observability Migration) and ADR-021 (SOC 2 Type II Audit 2026).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.79 |
| graph | yes | 1.00 | yes | no | yes | 2.74 |

**vector**: **Decisions Marcus Hale approved (per the passages):**

| Decision | Project |
|---|---|
| ADR-012: Database for the payout ledger — approved at the 2026-02-10 architecture review; Payments to start migration in March [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger] | Not stated in the passages (the ADR concerns the payout ledger) |
| ADR-021: Vanta for SOC 2 evidence collection — Accepted 2026-06-03, proposed by Rachel Adams [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection] | SOC 2 Type II Audit 2026 [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection] |
| ADR-018: Move observability from Datadog to Grafana — Accepted 2026-04-22, proposed by Dev Patel [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana] | Observability Migration [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana] |

**Missing / not covered:** ADR-020 (the dual-approval rule arising from the SOC 2 finding) is mentioned, but the passages do not say who approved it [project_soc2_type2_2026.md#Findings]. The passages also don't list any other decisions Marcus Hale approved beyond these.
*Judge*: Every claim about the ADRs, dates, proposers, approvers, and projects matches the context, and the noted gaps are accurate.

**graph**: Marcus Hale (VP of Engineering) approved all three decisions on record:

| Decision | Date | Project |
|---|---|---|
| ADR-012: PostgreSQL for the payout ledger | 2026-02-10 | Payout Ledger Rewrite [ADR-012: PostgreSQL for the payout ledger -FOR_PROJECT-> Project:Payout Ledger Rewrite] |
| ADR-018: Move observability from Datadog to Grafana | 2026-04-22 | Observability Migration [ADR-018: Move observability from Datadog to Grafana -FOR_PROJECT-> Project:Observability Migration] |
| ADR-021: Vanta for SOC 2 evidence collection | 2026-06-03 | SOC 2 Type II Audit 2026 [ADR-021: Vanta for SOC 2 evidence collection -FOR_PROJECT-> Project:SOC 2 Type II Audit 2026] |

Approvals: [Person:Marcus Hale -APPROVED-> Decision:ADR-012: PostgreSQL for the payout ledger], [Person:Marcus Hale -APPROVED-> Decision:ADR-018: Move observability from Datadog to Grafana], [Person:Marcus Hale -APPROVED-> Decision:ADR-021: Vanta for SOC 2 evidence collection].

The facts do not state why he approved them.
*Judge*: All claims about Marcus Hale's title, approvals, decision dates, and associated projects match the context, and the closing remark only notes absent information.

### g3 (graph): Who manages the teams that own the services affected by incidents in 2026?

Expected: Maya Chen (Payments, payout-service), Sam Whitaker (Integrations, file-ingest and approval-engine) and Tom Reilly (Member Experience, member-web).

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 0.67 |
| graph | no | 0.00 | n/a | yes | no | 2.81 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### g4 (graph): Who worked on the 2026 SOC 2 audit and also on a project that uses Kafka?

Expected: Elena Petrova. She worked on the SOC 2 Type II Audit 2026 and led Employer File Ingestion v2, which uses Kafka.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no (manual) | 1.00 | yes | no | yes | 15.39 |
| graph | yes | 1.00 | yes | no | yes | 11.34 |

**vector**: **No overlap can be established from these passages.**

- The 2026 SOC 2 Type II audit team was Rachel Adams (lead, Compliance), Maya Chen (payments controls), Elena Petrova (data intake controls), and Nora Lindqvist (infrastructure and monitoring controls) [project_soc2_type2_2026.md#Project: SOC 2 Type II Audit 2026].
- The project that uses Kafka is Reimbursement Approval Automation, where each decision is published as an event on Kafka (ADR-023); the only person named on it is Priya, who joined from Payments to build the payout-service side [project_reimbursement_approval_automation.md#What we built].

Priya is not listed among the SOC 2 audit participants, and none of the four audit participants are named on the Kafka project. The passages do not state who else worked on the reimbursement project, so a full answer isn't possible from this material.

One indirect link: the dual-approval rule for payouts over $5,000 (ADR-020) came out of the 2026 SOC 2 audit and was implemented in the reimbursement/payout flow [project_reimbursement_approval_automation.md#What we built] [adr_020_dual_approval.md#Context] — but no individual is credited for that work.
*Judge*: Every claim about the audit team, the Kafka project, Priya's role, and the ADR-020 dual-approval link is directly supported by the cited passages, and the answer correctly notes what the context does not state.

**graph**: **Elena Petrova** (Staff Software Engineer, Team:Integrations).

- She works on the 2026 audit: [Elena Petrova -WORKS_ON-> Project:SOC 2 Type II Audit 2026]
- She also works on [Project:Employer File Ingestion v2], which [Project:Employer File Ingestion v2 -USES-> Tool:Kafka]

Other people on the 2026 SOC 2 audit — Maya Chen, Nora Lindqvist, and Rachel Adams — are not recorded as working on either Kafka-using project (Employer File Ingestion v2 or Reimbursement Approval Automation). Conversely, Aisha Bello and Jordan Brooks work on both Kafka projects but are not listed on the 2026 audit.
*Judge*: Every claim about Elena Petrova's role/team, her project memberships, Kafka usage, and the absence of the other named people from those projects matches the context triples.

### v1 (vector): Why did the team choose PostgreSQL over DynamoDB for the payout ledger?

Expected: The ledger needs double-entry bookkeeping with multi-row transactions and balance constraints, which DynamoDB's limited transactions don't support well, and PostgreSQL allows reporting in plain SQL instead of a separate export.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 2.38 |
| graph | no | 0.00 | n/a | yes | n/a | 1.40 |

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
| vector | yes | 1.00 | yes | no | yes | 1.69 |
| graph | no | 0.67 | yes | no | yes | 3.21 |

**vector**: **Cause:** A Terraform change to the new dashboard's load balancer was applied to production using a plan that was two days old. Because the plan was stale, it removed a listener rule that had been added in the meantime, so traffic stopped reaching member-web [incident_2026_07_21_dashboard_outage.md#What happened]. The incident review summarizes the root cause as applying an out-of-date Terraform plan to production [incident_2026_07_21_dashboard_outage.md#Root cause].

**Incident details:** INC-2026-0721, 2026-07-21, SEV-1, incident commander Grace Kim, responder Nora Lindqvist [incident_2026_07_21_dashboard_outage.md#Incident review: July 2026 dashboard outage (INC-2026-0721)].

**Follow-ups (all marked done):**
- Production applies must use a plan created in the same pipeline run.
- Require a second reviewer for load balancer changes.
- Add a synthetic sign-in check that pages on failure [incident_2026_07_21_dashboard_outage.md#Follow-ups].

**Context:** The outage followed the launch of the Member Dashboard Redesign, which had reduced status questions to support by about a third [project_member_dashboard_redesign.md#Results].
*Judge*: Every claim about the cause, incident metadata, follow-ups, and the redesign results matches the cited context passages.

**graph**: **Cause:** The July 2026 dashboard outage (2026-07-21, SEV-1) was caused by Terraform — specifically, a load balancer change applied to production from a stale plan [July 2026 dashboard outage][Terraform]. The outage affected the member-web service, the member-facing web app [member-web].

**Follow-ups:** The facts contain no record of any agreed follow-ups, action items, or remediation for this incident — there are no relationships linking the incident to corrective actions, tickets, or owners beyond command/response.

Related context that is present, though not described as follow-ups: Grace Kim (Senior Software Engineer, Member Experience) commanded the incident and leads the Member Dashboard Redesign project, which changes member-web and uses Terraform [Grace Kim][Member Dashboard Redesign]; Nora Lindqvist (Site Reliability Engineer, Platform) responded to the incident and works on the Observability Migration, which also uses Terraform [Nora Lindqvist][Observability Migration]. The facts do not state any causal or follow-up link between these and the incident.
*Judge*: Every claim about the incident, its cause, affected service, and the people/projects and their attributes matches the context, and the absence of follow-ups is stated as a gap rather than a claim.

### v3 (vector): What problem was the Employer File Ingestion v2 project meant to solve?

Expected: The nightly cron script failed silently, needed manual reruns, let one bad row block a whole file, and made new employer formats take about three weeks to onboard.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.14 |
| graph | no | 0.00 | n/a | yes | n/a | 1.50 |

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
| vector | yes | 1.00 | yes | no | yes | 2.21 |
| graph | yes | 1.00 | yes | no | yes | 3.78 |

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

**graph**: **Most recent SOC 2 audit: SOC 2 Type II Audit 2026** (period 2026-06 to 2026-11, status complete) — later than SOC 2 Type I Audit 2025 (2025-05 to 2025-09).

**People involved:**
- Rachel Adams (Compliance Lead) — leads it [Rachel Adams]
- Elena Petrova (Staff Software Engineer) — works on it [Elena Petrova]
- Maya Chen (Engineering Manager) — works on it [Maya Chen]
- Nora Lindqvist (Site Reliability Engineer) — works on it [Nora Lindqvist]

**Tools used:** Grafana, Terraform, and Vanta [Project:SOC 2 Type II Audit 2026]

Related decisions: ADR-021 (Vanta for SOC 2 evidence collection, proposed by Rachel Adams, approved by Marcus Hale) was made for this audit, and ADR-020 (dual approval for payouts over $5,000, proposed by Aisha Bello, approved by Maya Chen and Rachel Adams) resulted from it.
*Judge*: Every claim about the audit's dates, status, people, tools, and related ADRs matches the context triples and attributes.

### b2 (both): Who leads the Observability Migration?

Expected: Dev Patel.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 0.79 |
| graph | yes | 1.00 | yes | no | yes | 2.02 |

**vector**: Dev Patel leads the Observability Migration [project_observability_migration.md#Project: Observability Migration]. The Platform team is responsible for it, with Nora Lindqvist also working on it [project_observability_migration.md#Project: Observability Migration].
*Judge*: All claims about the lead, team, and Nora Lindqvist's involvement match the project context.

**graph**: Dev Patel leads the Observability Migration [Dev Patel -LEADS-> Project:Observability Migration]. He is the Platform Lead [Dev Patel: title=Platform Lead], manages the Platform team [Dev Patel -MANAGES-> Team:Platform], and that team runs the project [Team:Platform -RUNS-> Project:Observability Migration].

Related context: the project runs 2026-04 to 2026-11 and is in progress [Observability Migration: period=2026-04 to 2026-11; Observability Migration: status=in progress], and Nora Lindqvist (Site Reliability Engineer) also works on it [Nora Lindqvist -WORKS_ON-> Project:Observability Migration].
*Judge*: Every claim about Dev Patel's role, the Platform team, project dates/status, and Nora Lindqvist's involvement is directly stated in the context.

### b3 (both): Who was the incident commander for the May 2026 employer file incident?

Expected: Jordan Brooks.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.08 |
| graph | yes | 1.00 | yes | no | yes | 2.01 |

**vector**: The incident commander for the May 2026 employer file rejection (INC-2026-0502) was **Jordan Brooks** [incident_2026_05_02_file_rejection.md#Incident review: May 2026 employer file rejection (INC-2026-0502)]. Elena Petrova was the responder on that incident [incident_2026_05_02_file_rejection.md#Incident review: May 2026 employer file rejection (INC-2026-0502)].
*Judge*: Both the incident commander (Jordan Brooks) and responder (Elena Petrova) for INC-2026-0502 match the context exactly.

**graph**: Jordan Brooks was the incident commander for the May 2026 employer file rejection incident [Jordan Brooks -COMMANDED-> Incident:May 2026 employer file rejection].

Additional context: the incident occurred on 2026-05-02 with severity SEV-3 [May 2026 employer file rejection], affected the file-ingest service, and was caused by Airflow (schema check task skipped after a DAG change) [Incident:May 2026 employer file rejection]. Elena Petrova also responded to it [Elena Petrova -RESPONDED_TO-> Incident:May 2026 employer file rejection], but the facts do not state her role beyond that.
*Judge*: Every claim about Jordan Brooks's command role, the incident's date, severity, affected service, cause, and Elena Petrova's response is directly supported by the context.
