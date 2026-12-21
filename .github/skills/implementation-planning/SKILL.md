---
name: implementation-planning
description: Convert approved requirements and architecture into dependency-ordered tasks
---

# Implementation Planning

## Purpose

Create small, testable implementation tasks with explicit dependencies and traceability.

## When to Use

Use after requirements, architecture, and design review are approved.

## Required Inputs

- `docs/requirements.md`
- `docs/architecture.md`
- `docs/design-review.md`

## Workflow

1. Assign stable task IDs.
2. Decompose work into single-purpose tasks.
3. Define dependencies and blocked status.
4. Map tasks to requirements and acceptance criteria.
5. Identify affected files and tests.
6. Define validation commands and stop conditions.
7. Update `docs/impl-plan.md`.

## Validation Checklist

- [ ] Tasks are dependency ordered.
- [ ] Blocked tasks are explicit.
- [ ] Every in-scope requirement is covered.
- [ ] Tests correspond to acceptance criteria.
- [ ] No task implies scope changes.

## Expected Output

- `docs/impl-plan.md`
