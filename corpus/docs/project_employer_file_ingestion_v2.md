# Project: Employer File Ingestion v2

**Team:** Integrations · **Lead:** Elena Petrova · **Also working on it:** Jordan Brooks, Aisha Bello (product)
**Period:** February to August 2026 · **Status:** Complete

## Problem
Employer eligibility files were loaded by a nightly cron script. When a file failed, nobody knew until members complained that they couldn't apply. Retrying meant running the script by hand, and one bad row could block a whole file. Onboarding a new employer format took about three weeks.

## What we built
A new version of file-ingest. Each file now runs as an Airflow pipeline with separate steps for download, schema check, validation and load, so a failed step can be retried on its own. Bad rows are set aside for review instead of blocking the file. Each accepted record is published as an event on Kafka so other systems can react to eligibility changes.

## Decision record
The orchestration choice is ADR-015.

## Results
Failed files are now visible within minutes, and onboarding a new format takes about a week.
