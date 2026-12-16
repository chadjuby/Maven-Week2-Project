# ADR-015: Airflow for employer file orchestration

**Status:** Accepted · **Date:** 2026-03-04 · **Proposed by:** Elena Petrova · **Approved by:** Sam Whitaker · **Project:** Employer File Ingestion v2

## Context
Employer files go through several steps, and the cron script reran everything when one step failed.

## Decision
Use Airflow. Each file becomes a pipeline run with retryable steps, the run history shows which step failed, and the team already knows Airflow from the data warehouse jobs.

## Consequences
We take on running Airflow and must keep the schema-check step in every pipeline.
