# Project-Wide Copilot Instructions

## SDLC Source of Truth

- The only Jira board allowed for this project is
  `EPAM-CAPSTONE-PJ-KK` (board ID `422507`, Kanban).
- The allowed Jira project is `EPMCDMETST` (`EPM-CDME-TEST`).
- Jira searches must use board `422507` or a board constraint, plus project `EPMCDMETST`.
- Jira ticket discovery must verify membership or eligibility through board `422507` and
  confirm the project key. If membership cannot be confirmed, stop and ask for approval
  rather than guessing; do not inspect or analyze issues outside the board.
- Jira ticket creation must use project key `EPMCDMETST`.
- Before creating a ticket, show the board, project, summary, and issue type and wait for
  explicit approval.
- After creation, verify the issue is present on board `422507`; stop if it is not or Jira
  reports a project or board mismatch.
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
8. After human approval of the reviewed changes and passing verification, prepare PR
   metadata, obtain explicit commit/push/PR approvals, and have the PR agent create and
   verify the open PR as the final workflow step.

Do not begin production implementation until requirements, architecture, design review,
and implementation planning are approved. Do not commit, push, merge, or create a PR
without explicit approval.

The workflow ends at a verified open PR, not at PR-description generation. The PR agent
must confirm the remote PR's URL, head/base branches, and head SHA match the approved pushed
change. Reviewer approval is required but does not replace explicit publication approval.
Stop and report blockers rather than claiming completion when publication fails. Merging
and auto-merge are outside this workflow.

After verifying the PR, return to `main` as local housekeeping using the safe-return
procedure in `.github/agents/pr-agent.agent.md`. Report a blocked return separately from
successful PR creation; do not move uncommitted work, discard changes, or merge the PR.
Never implement or edit workflow artifacts on `main`.

## Changelog

- Maintain `CHANGELOG.md` at the repository root, not an active changelog under `docs/`.
- Record notable delivered changes under Unreleased, grouped by change type, and preserve
  prior entries. Include related Jira identifiers when applicable and verified PR links
  when known; do not invent PR numbers, release versions, dates, or merge status.
- Include the changelog update in the reviewed, approved feature-branch change. If a PR
  number is not yet available, add its link during the next authorized feature-branch
  update; do not make an unapproved post-PR commit or edit `main` just to add the link.

## Branch-First Checkpoint

- When a Jira story key is supplied, first create and switch to
  `feature/<JIRA-STORY-KEY>` before retrieving requirements or starting later SDLC stages.
  Use the supplied key, not a ticket from a previous conversation.
- Inspect the current branch, working tree, remotes, and base branch first. Verify remote
  `main` as this repository's base. Stop for clarification if it cannot be established
  or the repository has no commits; never silently substitute another branch.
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
- For this repository, start each new story from verified, up-to-date `main`, even if the
  previous story's PR remains open. Never base a new story on the previous feature branch.
  Update `main` only by a safe fast-forward; stop on divergence or conflicting local work.
  An unmerged PR's changes are not part of `main` and must not be assumed available.
- After an existing ticket branch has a verified open PR, do not silently reuse it for new
  ticket work. Use a fresh branch for a new story. If the same key is supplied again for
  new scope, clarify whether to resume the existing PR or use a distinct approved branch.

## Engineering Rules

- Preserve existing valid configuration and source behavior.
- Read existing code and tests before editing.
- Follow the repository's established language, formatting, naming, and testing patterns.
- Make small, traceable, focused changes.
- Avoid unrelated cleanup or speculative functionality.
- Preserve public behavior outside the requested scope.
- Prefer straightforward, typed, and testable implementations.
- Surface errors explicitly and do not silently suppress failures.
- Add meaningful unit and integration tests for in-scope behavior.
- Verify happy paths and relevant Not Found, missing-field, and error scenarios.
- Report actual command output; never fabricate test or build results.
- Never commit credentials, tokens, personal data, or secrets.
- Check diffs for accidental files and sensitive information.

## Requirements Instructions

- Identify the source and preserve ticket identifiers.
- Separate implemented behavior, intended behavior, and assumptions.
- Use observable, testable language.
- Number acceptance criteria and map scenarios to those criteria.
- Do not turn speculative ideas into requirements.
- Escalate contradictory or missing information as open questions.
- Keep the requirements artifact concise and reviewable.

## Architecture Instructions

- Ground decisions in the requirements artifact.
- Prefer existing repository patterns and minimal architecture.
- Describe responsibilities and boundaries before implementation details.
- Account for state, data, errors, configuration, security, and testing.
- Record why alternatives were rejected when a decision has meaningful trade-offs.
- Avoid architectural additions with no current requirement.

## Testing Instructions

- Add focused tests for behavior introduced or fixed.
- Cover normal behavior, relevant edge cases, and failure paths.
- Use the existing test framework and conventions.
- Run the narrowest relevant test command before broader suites.
- Record commands and outcomes.
- Do not describe a test as passing when it was not executed or its result was inconclusive.

