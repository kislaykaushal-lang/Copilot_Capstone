---
name: implementation-workflow
description: Implement one approved task and update tests and plan status safely
---

# Implementation Workflow

## Purpose

Execute one approved implementation task without expanding scope or losing traceability.

## Required Inputs

- Approved task in `docs/impl-plan.md`
- `docs/requirements.md`
- `docs/architecture.md`
- Applicable instructions

## Workflow

1. Confirm the task and dependencies are approved.
2. Explain purpose, files, approach, and risks.
3. Wait for human approval before editing.
4. Make surgical source changes.
5. Add focused tests.
6. Run relevant validation.
7. Report actual results.
8. Update task status only after validation.

## Rules

- Do not implement other tasks in the same session.
- Do not alter architecture silently.
- Do not commit or create a PR without approval.
