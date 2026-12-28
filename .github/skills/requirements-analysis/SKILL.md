---
name: requirements-analysis
description: Convert Jira stories into traceable requirements without inventing scope
---

# Requirements Analysis

Use this skill to convert a Jira ticket or request into testable requirements.

## Purpose

Preserve original Jira intent while creating an implementation-ready requirements artifact.

## When to Use

Use after a Jira issue key or requirement source is identified.

## Required Inputs

- Jira summary and description
- Acceptance criteria
- Comments, linked issues, dependencies, and relevant attachments
- `.github/copilot-instructions.md` (Requirements Instructions)

## Workflow

1. Identify source, status, scope, and stakeholders.
2. Extract preconditions, scenarios, and acceptance criteria.
3. Separate explicit requirements from assumptions.
4. Add traceability from each criterion to a scenario.
5. Surface ambiguity and dependencies.

## Validation Checklist

- [ ] Ticket key and source are recorded.
- [ ] Original text is distinguished from interpretation.
- [ ] Requirements have stable IDs.
- [ ] Acceptance criteria are testable.
- [ ] Scenarios trace to criteria.
- [ ] Assumptions and open questions are explicit.

## Expected Output

- `docs/requirements.md`

## Common Failure Cases

- Inventing acceptance criteria not present in Jira
- Combining unrelated linked issues into scope
- Leaving ambiguous format behavior unresolved

