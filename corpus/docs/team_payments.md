# Payments team

**Manager:** Maya Chen · **Product manager:** Aisha Bello (shared with Integrations)
**Engineers:** Luis Ortega (Senior Software Engineer), Priya Nair (Software Engineer)

## What we do
Payments moves money. When a reimbursement request is approved, we pay the member or the education provider and keep the record that proves where every dollar went.

## What we own
- **payout-service**: sends payouts and keeps the payout ledger. It runs on PostgreSQL since the ledger rewrite this year. Before that, payouts were tracked in a set of DynamoDB tables that were hard to reconcile.

## How to reach us
Post in #payments-help. For anything about a payout that has not arrived, include the request ID. On-call follows the Platform rotation calendar; Payments carries its own pager for payout-service.

## Current focus
Finishing cleanup after the Payout Ledger Rewrite and supporting the dual-approval rule for large payouts.
