# Integrations team

**Manager:** Sam Whitaker · **Product manager:** Aisha Bello (shared with Payments)
**Engineers:** Elena Petrova (Staff Software Engineer), Jordan Brooks (Software Engineer)

## What we do
Integrations connects Copperline to employers. Employers send us eligibility files listing which employees can use their benefit, and we decide whether each reimbursement request meets the employer's rules.

## What we own
- **file-ingest**: loads employer eligibility files. Each file is processed by an Airflow pipeline, and every accepted record is published as an event on Kafka for downstream systems.
- **approval-engine**: checks each reimbursement request against the employer's policy and publishes the decision on Kafka. payout-service listens for approved requests.

## How to reach us
Post in #integrations-help with the employer name and the file date.

## Working agreements
New employer file formats need a sample file and a schema before onboarding. We do not hand-edit production files.
