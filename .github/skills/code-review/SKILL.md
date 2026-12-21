---
name: code-review
description: Review implementation for correctness, security, test gaps, and maintainability
---

# Code Review

Use this skill to review requirements, design, implementation, and tests.

## Purpose

Report actionable, evidence-based defects and gaps.

## Required Inputs

- Changed source and tests
- `docs/requirements.md`
- `docs/architecture.md`
- Applicable code and testing instructions

## Workflow

1. Establish requirement and design coverage.
2. Review changed code for correctness and unintended behavior.
3. Check tests for meaningful coverage and false positives.
4. Report actionable findings ordered by severity.
5. Avoid speculative findings unsupported by code or requirements.

## Validation Checklist

- [ ] Findings include severity and file location.
- [ ] Findings describe actual impact.
- [ ] Recommendations are concrete.
- [ ] Secret and input-validation risks are checked.
- [ ] Unit and integration coverage is checked.

## Expected Output

- `docs/code-review-report.md`

