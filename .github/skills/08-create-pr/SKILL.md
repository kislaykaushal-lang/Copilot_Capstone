---
name: 08-create-pr
description: "Prepare, create, and verify the final pull request after review and explicit approval"
disable-model-invocation: true
---
1. Inspect the Git diff, commit history, source and target branches, verification report,
   code-review report, requirements, and changelog.
2. Require recorded human approval of the reviewed changes with findings resolved or
   explicitly accepted. Verify passing test evidence covers the current change, and check
   the diff for secrets and unrelated files. Stop on stale evidence or failed checks.
3. Generate:
   - proposed PR title
   - 2-3 sentence summary
   - changes made
   - actual test evidence
   - known limitations
   - reviewer checklist
4. Update root `CHANGELOG.md` from actual delivered behavior, preserving history under
   Unreleased and including known verified PR links. Follow the shared changelog policy.
5. Save a complete PR description in `docs/pr-description.md`.
6. Reference the Confluence requirement page ID and version recorded in
   `docs/requirements.md`.
7. Follow `.github/agents/pr-agent.agent.md` for the final publishing checkpoint. Present
   the final diff scope, commit, remote, head/base branches, and PR metadata. Require
   one explicit human decision approving the PR document and authorizing commit, push, and
   PR creation for that scope. Approval of the document alone is not publication approval.
8. Have the PR agent commit only approved files, push the feature branch, verify its remote
   SHA, and create the PR using available authenticated tooling. Check for an existing
   matching open PR first to avoid duplicates.
9. Read back the PR from GitHub and verify its URL, open state, head/base branches, and
   head SHA against the pushed commit. Report the PR link and actual validation evidence.
   Metadata alone is not completion; stop and report partial progress if any step fails.
10. After verifying the open PR, follow the PR agent's safe-return procedure to switch
    back to `main` with a clean tree and no local-only/divergent commits. Do not merge,
    enable auto-merge, or edit `main`. Report PR success and any blocked return separately.
