# Project: Payout Ledger Rewrite

**Team:** Payments · **Lead:** Luis Ortega · **Also working on it:** Maya Chen, Priya Nair
**Period:** January to June 2026 · **Status:** Complete

## Problem
The old payout records lived in several DynamoDB tables. Finance could not reconcile a month of payouts without a custom export, and fixing a bad payout meant editing records by hand. Auditors asked for a ledger where every payout has a matching entry and nothing is overwritten.

## What we built
A double-entry ledger inside payout-service, stored in PostgreSQL. Every payout writes two entries that must balance, corrections are new entries rather than edits, and monthly reconciliation is a single SQL query. The database and its read replica are provisioned with Terraform.

## Decision record
The database choice is ADR-012.

## Results
Month-end reconciliation dropped from two days to under an hour. The migration moved 1.8 million historical payouts with no mismatches.
