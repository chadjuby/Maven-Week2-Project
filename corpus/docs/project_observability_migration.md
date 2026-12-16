# Project: Observability Migration

**Team:** Platform · **Lead:** Dev Patel · **Also working on it:** Nora Lindqvist
**Period:** April to November 2026 · **Status:** In progress

## Problem
Our Datadog bill grew faster than our traffic, and teams kept building duplicate dashboards with different definitions of the same metric.

## What we're doing
Replacing Datadog with a self-hosted Grafana stack for metrics, logs and alerts. The stack and every dashboard are defined in Terraform, so dashboards are reviewed like code. Each team gets a standard set of service dashboards.

## Decision record
ADR-018.

## Status
Payments and Integrations are fully moved. Member Experience is in progress. Datadog will be turned off once the last alerts are moved.
