# ADR-018: Move observability from Datadog to Grafana

**Status:** Accepted · **Date:** 2026-04-22 · **Proposed by:** Dev Patel · **Approved by:** Marcus Hale · **Project:** Observability Migration

## Context
Datadog costs grew about 60% in a year while traffic grew 20%. Dashboards were built by hand and drifted between teams.

## Decision
Replace Datadog with a self-hosted Grafana stack, with dashboards and alerts defined in Terraform.

## Consequences
Platform runs the stack and is on the hook for its uptime. We expect to cut observability cost by about half after the migration.
