# Agentic SDLC Framework

A reusable GitHub Copilot workflow for taking Jira requirements through architecture,
implementation, review, verification, and pull request creation with human approvals.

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

3. The orchestrator first creates and switches to `feature/<JIRA-STORY-KEY>` from
   verified, up-to-date `main`, or resumes the existing ticket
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
7. Review code-review findings, approve any fixes, and explicitly approve the reviewed
   changes once findings are resolved or accepted. Check the verification report for actual
   commands, results, coverage, and limitations.
8. Approve PR preparation when ready. Review the final diff, repository, feature/target
   branches, commit, and PR description. One explicit approval can approve the document
   and authorize commit, push, and PR creation together. Document approval alone does not
   authorize publication.
9. The PR agent commits approved files, pushes the feature branch, creates (or reuses) the
   matching PR, and verifies its URL, open state, branches, and commit against GitHub.
   The workflow ends with the verified open PR, not just generated documents. Missing
   authentication, permissions, or failed operations are reported as blockers. Merging
   and auto-merge are outside this workflow.
10. After verifying the PR, the agent safely returns to `main` only with a clean tree and
    no unpushed feature commits or divergent local `main` changes. If blocked, it preserves
    your work and reports the reason. Each new story starts a fresh branch from updated
    `main`, even when the previous PR is still open. Never implement changes on `main`.

## Change History

[CHANGELOG.md](./CHANGELOG.md) at the repository root records notable changes, grouped by
type under Unreleased and linked to raised PRs when known. Existing history is preserved;
opening a PR does not mean a change is merged or released. Changelog edits belong on feature
branches and are included in the approved PR scope.

To resume, provide the story key and ask the orchestrator to check the recorded approvals
and next dependency-ready step. Missing tools, unresolved questions, or missing approvals
must be reported rather than bypassed.

## Execution State

The framework persists the current snapshot in
[`.github/sdlc/state.json`](./.github/sdlc/state.json) and history in
[`.github/sdlc/store.json`](./.github/sdlc/store.json). JSON Schemas describe each format.
Use `python scripts/sdlc_state.py init`, `status`, `start --execution-id <ID>`, or
`restore-backup` for supported state operations.

State persistence is not a claim of automatic process recovery. After a VS Code or Copilot
interruption, a human must restart/resume the orchestrator, revalidate the ticket branch and
approvals, and continue from the last valid checkpoint. Restore only a backup that belongs to
the current execution.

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
| PR creation (final checkpoint) | [08-create-pr](./.github/prompts/08-create-pr.prompt.md) | PR description, changelog, and verified open PR URL |

## Authorized Jira Scope

This repository's configuration restricts work to board **EPAM-CAPSTONE-PJ-KK**
(`422507`) and project **EPMCDMETST** (`EPM-CDME-TEST`).

Ticket discovery must verify membership through that board. Ticket creation requires
explicit approval, must use the authorized project, and must be followed by board-membership
verification. See the [project-wide Copilot instructions](./.github/copilot-instructions.md).

## Repository Layout

- `src/`: application source when a story adds it.
- [tests/](./tests/): automated tests.
- [docs/](./docs/): ticket-specific SDLC artifacts and evidence.
- [.github/agents/](./.github/agents/): orchestrator and specialist definitions.
- [.github/copilot-instructions.md](./.github/copilot-instructions.md): project-wide and
  stage rules.
- [.github/prompts/](./.github/prompts/): workflow entry prompts.
- [.github/skills/](./.github/skills/): reusable stage guidance.
- [.github/hooks/](./.github/hooks/): hook guidance and support limitations; not an
  installed hook runner.
- [.github/sdlc/](./.github/sdlc/): versioned state/store schemas and runtime snapshots.
- [scripts/sdlc_state.py](./scripts/sdlc_state.py): atomic snapshot/history maintenance and
  backup restoration.

Instructions and recorded approvals guide the workflow; they do not grant tool permissions
or replace repository tests, code review, or access controls. Instruction loading depends
on the Copilot environment and settings; agents can read the shared instructions directly
when they are not already available.
