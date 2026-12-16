# ADR-021: Vanta for SOC 2 evidence collection

**Status:** Accepted · **Date:** 2026-06-03 · **Proposed by:** Rachel Adams · **Approved by:** Marcus Hale · **Project:** SOC 2 Type II Audit 2026

## Context
Type II needs evidence collected continuously across six months, not gathered once.

## Decision
Keep using Vanta, which we used for the 2025 Type I audit, and connect it to our cloud accounts and code repositories so evidence is collected automatically.

## Consequences
Teams must keep Vanta's integrations connected; a disconnected integration shows up as a failing control.
