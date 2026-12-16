# Project: SOC 2 Type II Audit 2026

**Lead:** Rachel Adams (Compliance)
**Engineering owners:** Maya Chen (payments controls), Elena Petrova (data intake controls), Nora Lindqvist (infrastructure and monitoring controls)
**Period:** June to November 2026 · **Status:** Complete

## Summary
Our most recent compliance audit. Unlike Type I, Type II checks that controls actually worked over a six-month window. Evidence collection ran in Vanta (ADR-021). Infrastructure evidence came from Terraform change history, and monitoring evidence came from Grafana alert history.

## Findings
One finding: a single person could approve a large payout. This led to the dual-approval rule (ADR-020).

## Outcome
Report issued in November 2026 with one finding, already remediated.
