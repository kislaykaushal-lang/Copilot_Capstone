---
description: Prepare a pull request only after explicit approval
---
1. Inspect the Git diff, commit history, source and target branches, verification report,
   code-review report, requirements, and changelog.
2. Verify test evidence and diff secrets before preparation.
3. Generate:
   - proposed PR title
   - 2-3 sentence summary
   - changes made
   - actual test evidence
   - known limitations
   - reviewer checklist
4. Update `docs/changelog.md` from actual delivered behavior.
5. Save a complete PR description in `docs/pr-description.md`.
6. Verify any Jira reference belongs to board `EPAM-CAPSTONE-PJ-KK` (`422507`) and
   project `EPMCDMETST`.
7. Do not push or create or merge a PR without explicit approval.
