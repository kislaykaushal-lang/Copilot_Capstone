---
name: design-review
description: Independently assess architecture against requirements and identify actionable risks
---

# Design Review

## Purpose

Identify requirement gaps, design inconsistencies, and implementation risks before coding.

## When to Use

Use after `docs/requirements.md` and `docs/architecture.md` drafts exist.

## Required Inputs

- `docs/requirements.md`
- `docs/architecture.md`
- Applicable architecture and code instructions

## Workflow

1. Trace every requirement to architecture coverage.
2. Review security, scalability, maintainability, reliability, testability, and errors.
3. Identify missing components or inconsistent boundaries.
4. Assign severity and evidence.
5. Recommend fixes or approval.
6. Update `docs/design-review.md`.

## Validation Checklist

- [ ] Every acceptance criterion has design coverage.
- [ ] Findings are supported by evidence.
- [ ] Unresolved ambiguity is not approved.
- [ ] Recommendations are concrete.

## Expected Output

- `docs/design-review.md`

## Common Failure Cases

- Approving an architecture that invents scope
- Reporting subjective style as defects
- Missing traceability
- Treating unresolved assumptions as decisions
