---
name: verification
description: Execute tests and document requirement-to-test evidence
---

# Verification

Use this skill to verify implementation behavior and record evidence.

## Required Inputs

- `docs/impl-plan.md`
- `docs/requirements.md`
- `docs/architecture.md`
- Configured test and build commands

## Workflow

1. Determine the relevant test, build, lint, and type-check commands.
2. Execute the narrowest relevant tests first.
3. Run broader validation when the change warrants it.
4. Map acceptance criteria to verification evidence.
5. Record failures, limitations, and unresolved risks accurately.

## Validation Checklist

- [ ] Test commands are exact and reproducible.
- [ ] Pass/fail status reflects actual output.
- [ ] Acceptance criteria have verification evidence.
- [ ] Error and missing-data scenarios are considered.
- [ ] Documentation consistency is checked.

## Expected Output

- `docs/verification-report.md`

