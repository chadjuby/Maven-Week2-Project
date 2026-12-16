# Project: Reimbursement Approval Automation

**Team:** Integrations · **Lead:** Jordan Brooks · **Also working on it:** Priya Nair (Payments), Aisha Bello (product)
**Period:** March to October 2026 · **Status:** Complete

## Problem
About 40% of reimbursement requests were approved by hand by the operations team, even when they clearly met the employer's policy.

## What we built
approval-engine now checks each request against the employer's policy automatically and only sends unclear cases to a person. Each decision is published as an event on Kafka (ADR-023), and payout-service listens for approved requests and pays them. Policy rules and the audit trail of every decision are stored in PostgreSQL. Priya joined from Payments to build the payout-service side.

Payouts over $5,000 need two approvals (ADR-020), which came out of the 2026 SOC 2 audit.

## Results
Manual approvals fell from about 40% of requests to about 12%.
