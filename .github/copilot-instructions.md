# Project-Wide Copilot Instructions

## SDLC Source of Truth

- The only Jira board allowed for this project is
  `EPAM-CAPSTONE-PJ-KK` (board ID `422507`).
- The allowed Jira project is `EPMCDMETST` (`EPM-CDME-TEST`).
- Jira ticket discovery must verify membership or eligibility through board `422507`.
- Jira ticket creation must use project key `EPMCDMETST`.
- Before creating a ticket, show the board, project, summary, and issue type and wait for
  explicit approval.
- After creation, verify the issue is present on board `422507`; stop if it is not.
- Never search, recommend, link, or create tickets outside board
  `EPAM-CAPSTONE-PJ-KK`.

- Jira is the original source of business requirements. Use only approved Jira content
  and approved user clarifications.
- Never invent requirements or acceptance criteria.
- Record assumptions, ambiguities, dependencies, and open questions.
- Follow `docs/requirements.md`, `docs/architecture.md`, and the dependency-ordered
  `docs/impl-plan.md` after their respective approvals.

## Workflow and Human Approval

Before requirements analysis or any ticket-specific edits, complete the branch-first
checkpoint below.

1. Analyze and document requirements.
2. Design the architecture and diagrams.
3. Independently review the design.
4. Produce a dependency-ordered implementation plan.
5. Wait for human approval before each major SDLC checkpoint.
6. Implement one approved task at a time.
7. Review and verify the generated code.
8. Prepare a PR only after explicit approval.

Do not begin production implementation until requirements, architecture, design review,
and implementation planning are approved. Do not commit, push, merge, or create a PR
without explicit approval.

## Branch-First Checkpoint

- When a Jira story key is supplied, first create and switch to
  `feature/<JIRA-STORY-KEY>` before retrieving requirements or starting later SDLC stages.
  Use the supplied key, not a ticket from a previous conversation.
- Inspect the current branch, working tree, remotes, and base branch first. Use the agreed
  base branch; if none is agreed, use the remote's verified default branch. Stop for
  clarification if the base cannot be established or the repository has no commits.
- Create a new ticket branch from the verified, up-to-date base, not from another ticket's
  branch. Never force-reset an existing branch or overwrite local work.
- If the ticket branch already exists, verify its ticket and base, then switch to or resume
  it rather than recreating it. If it exists only remotely, check it out as a tracking branch.
- Do not carry unrelated uncommitted changes into a ticket branch. Stop and ask how to
  preserve them; never automatically stash, discard, commit, or move them.
- Verify the active branch with `git branch --show-current` and report the branch and base
  before proceeding. If branch creation or checkout fails, stop; do not continue on
  `main`, `master`, or another ticket's branch.
- Branch creation is a local preparation step, not approval of requirements,
  implementation, commits, pushes, or PR creation. Jira board verification and all human
  approval gates still apply.

## Engineering Rules

- Preserve existing valid configuration and source behavior.
- Follow the applicable file under `.github/instructions/`.
- Make small, traceable, focused changes.
- Avoid unrelated cleanup or speculative functionality.
- Add meaningful unit and integration tests for in-scope behavior.
- Verify happy paths and relevant Not Found, missing-field, and error scenarios.
- Report actual command output; never fabricate test or build results.
- Never commit credentials, tokens, personal data, or secrets.
- Check diffs for accidental files and sensitive information.

