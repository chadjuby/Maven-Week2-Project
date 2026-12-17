# Evaluation results

Chat model: `Strata-Qwen4` · Embedding model: `nomic-embed-text` · Generated 2026-12-17 12:20

Faithfulness is judged by the same chat model that wrote the answers, so it may be lenient about its own claims. Refusals are not judged and are left out of the faithfulness rate. `n/a` retrieval hits (no key fact is a graph node) are left out of the hit rate.

## Summary

| System | Group | Questions | Accuracy | Faithfulness | Retrieval hit | Refusals | Errors | Median s | Max s |
|---|---|---|---|---|---|---|---|---|---|
| vector | graph | 4 | 25% (1/4) | 100% (1/1) | 75% (3/4) | 3 | 0 | 1.8 | 2.9 |
| vector | vector | 3 | 67% (2/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 1.9 | 2.7 |
| vector | both | 3 | 0% (0/3) | 100% (1/1) | 33% (1/3) | 2 | 0 | 1.1 | 2.6 |
| vector | all | 10 | 30% (3/10) | 100% (5/5) | 70% (7/10) | 5 | 0 | 1.8 | 2.9 |
| graph | graph | 4 | 75% (3/4) | 100% (3/3) | 75% (3/4) | 1 | 0 | 2.9 | 4.0 |
| graph | vector | 3 | 0% (0/3) | 100% (1/1) | 100% (1/1) | 2 | 0 | 1.5 | 3.1 |
| graph | both | 3 | 100% (3/3) | 100% (3/3) | 100% (3/3) | 0 | 0 | 2.0 | 3.7 |
| graph | all | 10 | 60% (6/10) | 100% (7/7) | 88% (7/8) | 3 | 0 | 2.8 | 4.0 |

## Targets

- **vector**: faithfulness 100% (5/5) vs target 90% (met); max latency 2.9 s vs target 30 s (met).
- **graph**: faithfulness 100% (7/7) vs target 90% (met); max latency 4.0 s vs target 30 s (met).

## Winner per question

| Question | Group | Winner | Expected | Match |
|---|---|---|---|---|
| g1 | graph | graph | graph | yes |
| g2 | graph | tie | graph | no |
| g3 | graph | neither | graph | no |
| g4 | graph | graph | graph | yes |
| v1 | vector | vector | vector | yes |
| v2 | vector | neither | vector | no |
| v3 | vector | vector | vector | yes |
| b1 | both | graph | tie | no |
| b2 | both | graph | tie | no |
| b3 | both | graph | tie | no |

Expected winner matched on 4 of 10 questions.

## Per question

### g1 (graph): Which projects use the tool that caused the March 2026 payout delay?

Expected: The delay was caused by Kafka. Kafka is used by Employer File Ingestion v2 and Reimbursement Approval Automation.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | yes | 2.93 |
| graph | yes | 1.00 | yes | no | yes | 2.79 |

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
| vector | yes | 1.00 | yes | no | yes | 2.28 |
| graph | yes | 1.00 | yes | no | yes | 2.79 |

**vector**: Marcus Hale approved three decisions:

1. **ADR-012: Database for the payout ledger** — approved at the 2026-02-10 architecture review, with Payments starting the migration in March [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger]. No project name is given for this one in the passages.
2. **ADR-018: Move observability from Datadog to Grafana** — Accepted 2026-04-22, proposed by Dev Patel, project: Observability Migration [adr_018_datadog_to_grafana.md#ADR-018: Move observability from Datadog to Grafana].
3. **ADR-021: Vanta for SOC 2 evidence collection** — Accepted 2026-06-03, proposed by Rachel Adams, project: SOC 2 Type II Audit 2026 [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection]. The decision is to keep using Vanta (as in the 2025 Type I audit) and connect it to cloud accounts and code repositories for automatic evidence collection [adr_021_vanta.md#Decision].

Note: the passages don't indicate whether Marcus Hale approved any other ADRs beyond these three.
*Judge*: Every claim about the three ADRs, their dates, proposers, approvers, projects, and the Vanta decision matches the provided passages, and the caveat about other ADRs is accurate.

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
| vector | no | 0.00 | n/a | yes | yes | 0.70 |
| graph | no | 0.00 | n/a | yes | no | 2.91 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### g4 (graph): Who worked on the 2026 SOC 2 audit and also on a project that uses Kafka?

Expected: Elena Petrova. She worked on the SOC 2 Type II Audit 2026 and led Employer File Ingestion v2, which uses Kafka.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | no | 1.39 |
| graph | yes | 1.00 | yes | no | yes | 4.04 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: **Elena Petrova** (Staff Software Engineer, Team:Integrations).

- She works on the 2026 audit: [Elena Petrova -WORKS_ON-> Project:SOC 2 Type II Audit 2026]
- She also works on [Project:Employer File Ingestion v2], which [Project:Employer File Ingestion v2 -USES-> Tool:Kafka]

Other people on the 2026 SOC 2 audit — Maya Chen, Nora Lindqvist, and Rachel Adams — are not recorded as working on either Kafka-using project (Employer File Ingestion v2 or Reimbursement Approval Automation). Conversely, Aisha Bello and Jordan Brooks work on both Kafka projects but are not listed on the 2026 audit.
*Judge*: Every claim about Elena Petrova's role/team, her project memberships, Kafka usage, and the absence of the other named people from those projects matches the context triples.

### v1 (vector): Why did the team choose PostgreSQL over DynamoDB for the payout ledger?

Expected: The ledger needs double-entry bookkeeping with multi-row transactions and balance constraints, which DynamoDB's limited transactions don't support well, and PostgreSQL allows reporting in plain SQL instead of a separate export.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.88 |
| graph | no | 0.00 | n/a | yes | n/a | 1.38 |

**vector**: **Reasons for choosing PostgreSQL (ADR-012):**

- **Fit for ledger behavior:** Transactions and constraints match how a ledger must behave [adr_012_postgresql_payout_ledger.md#Decision].
- **Reporting:** SQL reporting removes the custom export job Finance depended on to reconcile a month of payouts [adr_012_postgresql_payout_ledger.md#Decision] [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger].
- **Problems with the old DynamoDB setup:** Payout records were spread across several DynamoDB tables that were hard to reconcile; fixing a bad payout meant editing records by hand, and auditors wanted a ledger where every payout has a matching entry and nothing is overwritten [project_payout_ledger_rewrite.md#Problem] [team_payments.md#What we own].

**Trade-off acknowledged:** PostgreSQL on the managed service costs a little more than the current DynamoDB tables, but it removes the export job Finance relies on [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger].

**Outcome:** Marcus Hale approved ADR-012, with Payments starting the migration in March; Maya confirmed Payments can own schema migrations [meeting_2026_02_10_architecture_review.md#1. ADR-012: Database for the payout ledger].

Note: DynamoDB is still used for the session store, which needs no reporting [adr_012_postgresql_payout_ledger.md#Decision]. The passages don't cover any other alternatives considered beyond DynamoDB and PostgreSQL.
*Judge*: Every claim about the ledger rationale, DynamoDB problems, cost trade-off, and ADR-012 outcome is directly supported by the cited passages, and the closing remark only notes an absence.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### v2 (vector): What caused the July 2026 dashboard outage, and what follow-ups were agreed?

Expected: A Terraform change was applied to production from a two-day-old plan that removed a load balancer listener rule. Follow-ups were applying only plans created in the same pipeline run, a second reviewer for load balancer changes, and a synthetic sign-in check.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.67 | yes | no | yes | 2.70 |
| graph | no | 0.67 | yes | no | yes | 3.14 |

**vector**: **Cause:** A Terraform change to the new dashboard's load balancer was applied to production from a plan that was two days old. Because the plan was stale, it removed a listener rule that had been added in the meantime, so traffic stopped reaching member-web [incident_2026_07_21_dashboard_outage.md#What happened].

**Follow-ups:** Not covered. The passages describe only what happened during the outage; no remediation items, owners, or action items are stated. The only related note is that the outage followed the dashboard redesign launch, after which status questions to support dropped by about a third [project_member_dashboard_redesign.md#Results] — that passage points to the incident review for details but does not list follow-ups.

Note: the SOC 2 Type 1 2025 outcome mentions that production changes were not always linked to a ticket [project_soc2_type1_2025.md#Outcome], but the passages do not connect this to the July 2026 incident or present it as an agreed follow-up.
*Judge*: Every claim about the outage cause, the redesign results, and the SOC 2 observation is directly supported by the cited passages, and the rest are statements of absence.

**graph**: **Cause:** The July 2026 dashboard outage (2026-07-21, SEV-1) was caused by Terraform — specifically, a load balancer change applied to production from a stale plan [July 2026 dashboard outage][Terraform]. The outage affected the member-web service, the member-facing web app [member-web].

**Follow-ups:** The facts contain no record of any agreed follow-ups, action items, or remediation for this incident — there are no relationships linking the incident to corrective actions, tickets, or owners beyond command/response.

Related context that is present, though not described as follow-ups: Grace Kim (Senior Software Engineer, Member Experience) commanded the incident and leads the Member Dashboard Redesign project, which changes member-web and uses Terraform [Grace Kim][Member Dashboard Redesign]; Nora Lindqvist (Site Reliability Engineer, Platform) responded to the incident and works on the Observability Migration, which also uses Terraform [Nora Lindqvist][Observability Migration]. The facts do not state any causal or follow-up link between these and the incident.
*Judge*: Every claim about the incident, its cause, affected service, and the people/projects and their attributes matches the context, and the absence of follow-ups is stated as a gap rather than a claim.

### v3 (vector): What problem was the Employer File Ingestion v2 project meant to solve?

Expected: The nightly cron script failed silently, needed manual reruns, let one bad row block a whole file, and made new employer formats take about three weeks to onboard.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | yes | 1.00 | yes | no | yes | 1.63 |
| graph | no | 0.00 | n/a | yes | n/a | 1.51 |

**vector**: The project addressed the failures of the old nightly cron script that loaded employer eligibility files:

- **No failure visibility** — when a file failed, nobody knew until members complained they couldn't apply [project_employer_file_ingestion_v2.md#Problem].
- **Manual recovery** — retrying meant running the script by hand [project_employer_file_ingestion_v2.md#Problem].
- **No fault isolation** — a single bad row could block an entire file [project_employer_file_ingestion_v2.md#Problem].
- **Slow onboarding** — adding a new employer format took about three weeks [project_employer_file_ingestion_v2.md#Problem].
- **All-or-nothing reruns** — because files go through several steps, the cron script reran everything whenever one step failed [adr_015_airflow_file_orchestration.md#Context].

The chosen approach was Airflow for employer file orchestration (ADR-015, accepted 2026-03-04, proposed by Elena Petrova, approved by Sam Whitaker) [adr_015_airflow_file_orchestration.md#ADR-015: Airflow for employer file orchestration].

The passages don't state explicit success criteria or goals for the project beyond these problems.
*Judge*: Every listed problem and the ADR metadata are directly stated in the cited passages, and the closing remark only notes an absence.

**graph**: I couldn't find this in the knowledge graph.
*Judge*: Refused: no claims to check.

### b1 (both): Who worked on the most recent SOC 2 audit, and what tools did it use?

Expected: Rachel Adams (lead), Maya Chen, Elena Petrova and Nora Lindqvist; it used Vanta, Terraform and Grafana.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.57 | yes | no | yes | 2.56 |
| graph | yes | 1.00 | yes | no | yes | 3.71 |

**vector**: **Most recent audit:** the SOC 2 Type II Audit 2026, which checks that controls actually worked over a six-month window [project_soc2_type2_2026.md#Summary].

**People named:** Rachel Adams proposed ADR-021 (Vanta for SOC 2 evidence collection) and Marcus Hale approved it, dated 2026-06-03 [adr_021_vanta.md#ADR-021: Vanta for SOC 2 evidence collection]. The passages do not list a fuller team roster for the audit.

**Tools used:**
- **Vanta** — evidence collection, kept from the 2025 Type I audit and connected to cloud accounts and code repositories so evidence is collected automatically [adr_021_vanta.md#Decision] [project_soc2_type2_2026.md#Summary]
- **Terraform** — infrastructure evidence via change history [project_soc2_type2_2026.md#Summary]
- **Grafana** — monitoring evidence via alert history [project_soc2_type2_2026.md#Summary]

(For contrast, the earlier 2025 Type I audit used Vanta for evidence and Datadog for monitoring/alerting evidence [project_soc2_type1_2025.md#Summary].)
*Judge*: Every claim about the audit type, window, ADR-021 proposers/approver, and the tools (Vanta, Terraform, Grafana, Datadog) matches the cited passages.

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
| vector | no | 0.00 | n/a | yes | no | 1.06 |
| graph | yes | 1.00 | yes | no | yes | 2.02 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Dev Patel leads the Observability Migration [Dev Patel -LEADS-> Project:Observability Migration]. He is the Platform Lead [Dev Patel: title=Platform Lead], manages the Platform team [Dev Patel -MANAGES-> Team:Platform], and that team runs the project [Team:Platform -RUNS-> Project:Observability Migration].

Related context: the project runs 2026-04 to 2026-11 and is in progress [Observability Migration: period=2026-04 to 2026-11; Observability Migration: status=in progress], and Nora Lindqvist (Site Reliability Engineer) also works on it [Nora Lindqvist -WORKS_ON-> Project:Observability Migration].
*Judge*: Every claim about Dev Patel's role, the Platform team, project dates/status, and Nora Lindqvist's involvement is directly stated in the context.

### b3 (both): Who was the incident commander for the May 2026 employer file incident?

Expected: Jordan Brooks.

| System | Correct | Recall | Faithful | Refused | Retrieval hit | Seconds |
|---|---|---|---|---|---|---|
| vector | no | 0.00 | n/a | yes | no | 0.42 |
| graph | yes | 1.00 | yes | no | yes | 2.03 |

**vector**: I couldn't find this in the documents.
*Judge*: Refused: no claims to check.

**graph**: Jordan Brooks was the incident commander for the May 2026 employer file rejection incident [Jordan Brooks -COMMANDED-> Incident:May 2026 employer file rejection].

Additional context: the incident occurred on 2026-05-02 with severity SEV-3 [May 2026 employer file rejection], affected the file-ingest service, and was caused by Airflow (schema check task skipped after a DAG change) [Incident:May 2026 employer file rejection]. Elena Petrova also responded to it [Elena Petrova -RESPONDED_TO-> Incident:May 2026 employer file rejection], but the facts do not state her role beyond that.
*Judge*: Every claim about Jordan Brooks's command role, the incident's date, severity, affected service, cause, and Elena Petrova's response is directly supported by the context.
