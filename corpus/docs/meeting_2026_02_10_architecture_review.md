# Architecture review: 2026-02-10

**Attendees:** Marcus Hale (chair), Luis Ortega, Maya Chen, Dev Patel, Elena Petrova

## 1. ADR-012: Database for the payout ledger
Luis presented the options. Dev asked about running cost; PostgreSQL on the managed service costs a little more than the current DynamoDB tables but removes the export job Finance depends on. Maya confirmed Payments can own the schema migrations.

**Outcome:** Marcus Hale approved ADR-012. Payments will start the migration in March.

## 2. Employer file ingestion
Elena gave an early look at the problems with the cron script. She will bring an orchestration proposal to the March review.

## Action items
- Luis: publish the final ADR-012.
- Elena: draft the orchestration ADR.
