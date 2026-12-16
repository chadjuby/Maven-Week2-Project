# ADR-023: Publish approval events on Kafka

**Status:** Accepted · **Date:** 2026-04-08 · **Proposed by:** Jordan Brooks · **Approved by:** Sam Whitaker · **Project:** Reimbursement Approval Automation

## Context
payout-service used to ask approval-engine every minute for newly approved requests. Polling was slow and put load on approval-engine.

## Decision
approval-engine publishes each decision as an event on Kafka, and payout-service consumes the events. Kafka is already used by file-ingest.

## Consequences
We need consumer lag alerts, and payout-service must handle duplicate events safely.
