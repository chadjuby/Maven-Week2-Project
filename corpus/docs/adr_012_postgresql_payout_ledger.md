# ADR-012: PostgreSQL for the payout ledger

**Status:** Accepted · **Date:** 2026-02-10 · **Proposed by:** Luis Ortega · **Project:** Payout Ledger Rewrite

## Context
The payout ledger needs double-entry bookkeeping: every payout writes entries that must balance, written together or not at all. Finance needs ad hoc reporting across months.

## Options
1. **DynamoDB** (what we use today). Transactions are limited in size and number of items, and reporting needs a separate export to a warehouse.
2. **PostgreSQL.** Full multi-row transactions, constraints that enforce balance at the database level, and reporting with plain SQL.

## Decision
Use PostgreSQL. Transactions and constraints match how a ledger must behave, and SQL reporting removes the custom export Finance depends on. DynamoDB stays in use for the session store, which needs no reporting.

## Consequences
We take on schema migrations and run a read replica for reporting. Approved at the architecture review on 2026-02-10.
