# Incident review: March 2026 payout delay (INC-2026-0314)

**Date:** 2026-03-14 · **Severity:** SEV-2 · **Incident commander:** Nora Lindqvist · **Responders:** Jordan Brooks

## Impact
Approved reimbursements were paid about six hours late. About 2,300 members were affected. No money was lost.

## What happened
approval-engine kept publishing approvals, but payout-service stopped consuming them. The payout-service consumer group on Kafka was stuck in a rebalance loop after a deployment changed its session timeout. Events piled up until the consumers were restarted with the old setting.

## Root cause
A Kafka consumer configuration change that made consumers time out during normal processing.

## Follow-ups
- Alert on consumer lag above 10 minutes (done).
- Add the consumer settings to the deployment checklist (done).
