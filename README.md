# Agentic SDLC Framework

A reusable GitHub Copilot workflow for taking Jira requirements through architecture,
implementation, review, verification, and pull request preparation with human approvals.

This README is the framework usage guide. Keep ticket-specific requirements, progress,
approval records, and test results in [docs/](./docs/), not here. Starting or switching a
ticket does not require regenerating this file.

## Prerequisites

1. Open this repository as a workspace in VS Code with GitHub Copilot available.
2. Ensure the session can load the repository's custom agents and access the Jira
   integration. Specialist delegation and tool availability depend on the session.
3. Use a Jira story within the authorized board and project described below.
4. For implementation, make the selected project's runtime and test tools available.
   For Git operations, configure the destination remote and appropriate account access.

## How to Use

1. Select the Copilot harness and **SDLC Orchestrator** in the agent picker.
2. Start a chat in this workspace, replacing `<JIRA-STORY-KEY>` with your story key:

   ```text
   Coordinate the SDLC workflow for <JIRA-STORY-KEY>.
   Start with requirements and wait for my approval at every checkpoint.
   ```

3. The orchestrator first creates and switches to `feature/<JIRA-STORY-KEY>` from the
   agreed base branch (or the verified remote default), or resumes the existing ticket
   branch. It confirms the active branch before requirements work. Unrelated uncommitted
   changes, an unknown base, or a failed checkout must be resolved first; no automatic
   stash or discard is allowed.
4. Let the orchestrator verify board membership and inspect existing workflow documents.
   When switching stories, agree how existing artifacts will be preserved before they
   are replaced; approvals do not transfer between stories.
5. Review each artifact and answer open questions in the main chat. Explicitly approve
   the checkpoint, request revisions, or pause. Decisions are recorded in the relevant
   workflow documents.
6. After approving the implementation plan, approve one dependency-ready task at a time.
   Review its scope, affected files, tests, and risks before edits begin.
7. Review code-review findings and approve any fixes. Check the verification report for
   actual commands, results, coverage, and limitations.
8. Approve PR preparation when ready. Commit, push, PR creation, and merge each require
   separate explicit approval.

To resume, provide the story key and ask the orchestrator to check the recorded approvals
and next dependency-ready step. Missing tools, unresolved questions, or missing approvals
must be reported rather than bypassed.

## Workflow Stages

The orchestrator coordinates specialists using these stage prompts. They can also be used
to request an individual stage once its prerequisites are approved.

| Stage | Prompt | Main artifact |
|---|---|---|
| Requirements | [01-requirements](./.github/prompts/01-requirements.prompt.md) | [requirements.md](./docs/requirements.md) |
| Architecture | [02-architecture](./.github/prompts/02-architecture.prompt.md) | [architecture.md](./docs/architecture.md) |
| Independent design review | [03-design-review](./.github/prompts/03-design-review.prompt.md) | [design-review.md](./docs/design-review.md) |
| Implementation planning | [04-implementation-plan](./.github/prompts/04-implementation-plan.prompt.md) | [impl-plan.md](./docs/impl-plan.md) |
| One approved implementation task | [05-implement-task](./.github/prompts/05-implement-task.prompt.md) | Source, tests, and plan status |
| Code review | [06-code-review](./.github/prompts/06-code-review.prompt.md) | [code-review-report.md](./docs/code-review-report.md) |
| Verification | [07-verify](./.github/prompts/07-verify.prompt.md) | [verification-report.md](./docs/verification-report.md) |
| PR preparation | [08-create-pr](./.github/prompts/08-create-pr.prompt.md) | `docs/pr-description.md` and `docs/changelog.md` |

## Authorized Jira Scope

This repository's configuration restricts work to board **EPAM-CAPSTONE-PJ-KK**
(`422507`) and project **EPMCDMETST** (`EPM-CDME-TEST`).

Ticket discovery must verify membership through that board. Ticket creation requires
explicit approval, must use the authorized project, and must be followed by board-membership
verification. See the [Jira board instructions](./.github/instructions/jira-board.instructions.md).

## Repository Layout

- [src/](./src/): application source.
- [tests/](./tests/): automated tests.
- [docs/](./docs/): ticket-specific SDLC artifacts and evidence.
- [.github/agents/](./.github/agents/): orchestrator and specialist definitions.
- [.github/instructions/](./.github/instructions/): project and stage rules.
- [.github/prompts/](./.github/prompts/): workflow entry prompts.
- [.github/skills/](./.github/skills/): reusable stage guidance.
- [.github/hooks/](./.github/hooks/): hook guidance and support limitations; not an
  installed hook runner.

Instructions and recorded approvals guide the workflow; they do not grant tool permissions
or replace repository tests, code review, or access controls.
