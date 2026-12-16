# ADR-020: Dual approval for payouts over $5,000

**Status:** Accepted · **Date:** 2026-07-15 · **Proposed by:** Aisha Bello · **Approved by:** Rachel Adams and Maya Chen · **Project:** Reimbursement Approval Automation

## Context
The SOC 2 Type II Audit 2026 found that one person could approve a large payout on their own.

## Decision
Any payout over $5,000 needs approval from two different people, and approval-engine blocks the payout until both approvals are recorded.

## Consequences
Large payouts can take up to one extra business day.
