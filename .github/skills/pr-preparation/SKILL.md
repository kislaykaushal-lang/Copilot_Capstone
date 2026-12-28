---
name: pr-preparation
description: Prepare PR content and create a verified PR after review and explicit approval
---

# Pull Request Preparation

Use this skill to take a reviewed, verified change through approved PR creation.

## Required Inputs

- Git diff and commit history
- `docs/verification-report.md`
- `docs/code-review-report.md`
- `docs/requirements.md`
- Recorded human approval of reviewed changes and explicit publication approvals

## Workflow

1. Summarize user-visible behavior and affected areas.
2. Describe implementation and test changes.
3. Link the Jira ticket or issue.
4. Include exact verification commands and outcomes.
5. Call out known limitations or follow-up work.
6. Prepare the PR description and root `CHANGELOG.md`, preserving change history and
   linking known PRs under the shared changelog policy. Then present the final scope,
   commit, remote, and source/target branches. One explicit decision may approve the PR
   document and authorize commit, push, and PR creation together for that scope.
7. Follow `.github/agents/pr-agent.agent.md` to commit approved files, push the feature
   branch, verify its remote SHA, and create or reuse a matching open PR without duplicates.
8. Read the PR back and verify the URL, open state, head/base branches, and head SHA. Report
   the verified PR link as the final outcome; do not merge or enable auto-merge.
9. Follow the PR agent's safe-return procedure to leave the workspace on clean, up-to-date
   `main`. Do not implement on `main`; the next story needs a fresh ticket branch. Report
   a blocked return separately if the PR was successfully created.

## Validation Checklist

- [ ] Summary matches delivered behavior.
- [ ] Test evidence is from actual runs.
- [ ] Known limitations are explicit.
- [ ] No secrets appear in the diff.
- [ ] PR creation is explicitly approved.
- [ ] Reviewed changes have recorded human approval; evidence covers the current change.
- [ ] Commit and push are explicitly approved for the final scope.
- [ ] Remote branch and PR head SHA match the approved local commit.
- [ ] An open PR URL and the correct head/base branches have been verified.
- [ ] Root changelog preserves prior entries and reflects only actual changes.
- [ ] Safe return to `main` is verified, or its blocker is reported separately.

## Expected Output

- `docs/pr-description.md`
- Root `CHANGELOG.md`
- Verified open PR URL, number, branches, and commit SHA, or an explicit blocker with partial
  progress. Preparing documents alone does not complete this workflow.

