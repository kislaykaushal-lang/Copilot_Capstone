---
name: pr-preparation
description: Prepare accurate PR and changelog content from verified implementation evidence
---

# Pull Request Preparation

Use this skill to summarize a completed change for review.

## Required Inputs

- Git diff and commit history
- `docs/verification-report.md`
- `docs/code-review-report.md`
- `docs/requirements.md`

## Workflow

1. Summarize user-visible behavior and affected areas.
2. Describe implementation and test changes.
3. Link the Jira ticket or issue.
4. Include exact verification commands and outcomes.
5. Call out known limitations or follow-up work.

## Validation Checklist

- [ ] Summary matches delivered behavior.
- [ ] Test evidence is from actual runs.
- [ ] Known limitations are explicit.
- [ ] No secrets appear in the diff.
- [ ] PR creation is explicitly approved.

## Expected Output

- `docs/pr-description.md`
- `docs/changelog.md`

