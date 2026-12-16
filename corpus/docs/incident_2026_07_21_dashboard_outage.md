# Incident review: July 2026 dashboard outage (INC-2026-0721)

**Date:** 2026-07-21 · **Severity:** SEV-1 · **Incident commander:** Grace Kim · **Responders:** Nora Lindqvist

## Impact
member-web was down for 47 minutes. Members could not sign in or see request status.

## What happened
A Terraform change to the new dashboard's load balancer was applied to production from a plan that was two days old. The stale plan removed a listener rule that had been added since, so traffic stopped reaching member-web.

## Root cause
Applying an out-of-date Terraform plan to production.

## Follow-ups
- Production applies must use a plan created in the same pipeline run (done).
- Require a second reviewer for load balancer changes (done).
- Add a synthetic sign-in check that pages on failure (done).
