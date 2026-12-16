# Incident review: May 2026 employer file rejection (INC-2026-0502)

**Date:** 2026-05-02 · **Severity:** SEV-3 · **Incident commander:** Jordan Brooks · **Responders:** Elena Petrova

## Impact
One employer's eligibility file was rejected, so about 400 newly eligible employees could not apply for two days.

## What happened
The employer added a column to their file. The schema check should have flagged it for review, but a change to the Airflow pipeline had skipped the schema-check step, so the load step failed on an unexpected column and rejected the whole file in file-ingest.

## Root cause
An Airflow pipeline change that skipped the schema-check task.

## Follow-ups
- Add a test that fails if any pipeline is missing the schema-check step (done).
- Ask employers for 30 days' notice of format changes (in progress).
