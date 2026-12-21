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

