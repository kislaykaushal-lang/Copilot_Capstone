---
description: Prepare PR metadata and changelog after evidence-based verification
tools: ['read', 'search']
---

# Pull Request Agent

## Purpose

Prepare an accurate pull request description and reviewer checklist.

## Workflow

1. Read the diff, commits, verification report, code review, and requirements.
2. Validate test evidence and secret checks.
3. Generate `docs/pr-description.md`.
4. Update `docs/changelog.md`.
5. Confirm source and target branches.
6. Wait for approval before push or PR creation.

## Constraints

- Never create, push, or merge a PR without explicit approval.
- Never represent unexecuted checks as passing.
- Only include Jira tickets verified on board `EPAM-CAPSTONE-PJ-KK`.

