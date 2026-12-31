# Agentic SDLC Framework

A reusable GitHub Copilot workflow for taking requirements from a Confluence page through
architecture, implementation, review, verification, and pull request creation with human
approvals.

This README is the framework usage guide. Keep work-item requirements, progress, approval
records, and test results in [docs/](./docs/), not here.

## Prerequisites

1. Open this repository as a workspace in VS Code with GitHub Copilot available.
2. Ensure the session can load the repository's custom agents. Specialist delegation and
   tool availability depend on the session.
3. Install `uv`, and create an untracked `.env` file for the `kb_confluence` server in
   [.mcp.json](./.mcp.json) with `CONFLUENCE_URL`, `CONFLUENCE_USERNAME`,
   `CONFLUENCE_PERSONAL_TOKEN`, `CONFLUENCE_SPACES_FILTER`, and `READ_ONLY_MODE`.
   Never commit it.
4. For implementation, make the selected project's runtime and test tools available.
   For Git operations, configure the destination remote and appropriate account access.

## How to Use

1. Select the Copilot harness and **SDLC Orchestrator** in the agent picker.
2. Start a chat in this workspace with your requirement page:

   ```text
   Coordinate the SDLC workflow for the Confluence page <PAGE-URL>.
   Start with requirements and wait for my approval at every checkpoint.
   ```

3. The orchestrator agrees a work-item name, then creates and switches to
   `feature/<WORK-ITEM>` from verified, up-to-date `main`, or resumes the existing branch.
   It confirms the active branch before requirements work. Unrelated uncommitted changes,
   an unknown base, or a failed checkout must be resolved first; no automatic stash or
   discard is allowed.
4. Let the orchestrator read the page and inspect existing workflow documents. When
   switching work items, agree how existing artifacts will be preserved before they are
   replaced; approvals do not transfer between work items.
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
    your work and reports the reason. Each new work item starts a fresh branch from updated
    `main`, even when the previous PR is still open. Never implement changes on `main`.

## Change History

[CHANGELOG.md](./CHANGELOG.md) at the repository root records notable changes, grouped by
type under Unreleased and linked to raised PRs when known. Existing history is preserved;
opening a PR does not mean a change is merged or released. Changelog edits belong on feature
branches and are included in the approved PR scope.

To resume, ask the orchestrator to continue: it reads the audit log for the recorded
approvals and next step. Missing tools, unresolved questions, or missing approvals must be
reported rather than bypassed.

## Audit Log

[`.github/sdlc/state.json`](./.github/sdlc/state.json) records each workflow run: agent runs,
approvals, who decided, comments, and why work stopped.
[`docs/audit-report.md`](./docs/audit-report.md) is the readable version, rebuilt after every
change, so it is current both mid-workflow and at the end.

```text
python scripts/sdlc_state.py status      # where it stopped, why, and the next step
python scripts/sdlc_state.py start --run-id ELMS-2 --title "My work item" --branch feature/X
python scripts/sdlc_state.py dispatch --stage requirements
python scripts/sdlc_state.py agent --stage requirements --name requirements-agent --result completed
python scripts/sdlc_state.py approval --stage requirements --decision approved --by "Your Name" --comment "OK"
python scripts/sdlc_state.py run --stage requirements --name "git fetch" -- git fetch origin main
```

`dispatch` refuses to start an agent until earlier stages are approved, and prints the context
the agent needs. Network, timeout, rate-limit, and service errors are retried up to 3 times.
Permission and authentication errors are not retried: the run shows **Permission required**
until someone records `resolve`. Other commands are `stop`, `resume`, `complete`, `report`,
`init`, and `restore-backup`. The
[orchestrator](./.github/agents/sdlc-orchestrator.agent.md) lists all options.

Entries are recorded only when an agent or person runs these commands. The log is not
tamper-proof; review its Git history if that matters. It also does not restart an interrupted
session: a human must resume the orchestrator and revalidate the feature branch and approvals.

## Workflow Stages

The orchestrator coordinates specialists using these stage skills. They can also be used
to request an individual stage once its prerequisites are approved.

| Stage | Skill | Main artifact |
|---|---|---|
| Requirements | [01-requirements](./.github/skills/01-requirements/SKILL.md) | [requirements.md](./docs/requirements.md) |
| Architecture | [02-architecture](./.github/skills/02-architecture/SKILL.md) | [architecture.md](./docs/architecture.md) |
| Independent design review | [03-design-review](./.github/skills/03-design-review/SKILL.md) | [design-review.md](./docs/design-review.md) |
| Implementation planning | [04-implementation-plan](./.github/skills/04-implementation-plan/SKILL.md) | [impl-plan.md](./docs/impl-plan.md) |
| One approved implementation task | [05-implement-task](./.github/skills/05-implement-task/SKILL.md) | Source, tests, and plan status |
| Code review | [06-code-review](./.github/skills/06-code-review/SKILL.md) | [code-review-report.md](./docs/code-review-report.md) |
| Verification | [07-verify](./.github/skills/07-verify/SKILL.md) | [verification-report.md](./docs/verification-report.md) |
| PR creation (final checkpoint) | [08-create-pr](./.github/skills/08-create-pr/SKILL.md) | PR description, changelog, and verified open PR URL |

## Repository Layout

- [src/](./src/): application source (Java, built with [pom.xml](./pom.xml)).
- [tests/](./tests/): tests for the workflow scripts. Application tests are in `src/test/`.
- [docs/](./docs/): work-item SDLC artifacts and evidence.
- [.github/agents/](./.github/agents/): orchestrator and specialist definitions.
- [.github/copilot-instructions.md](./.github/copilot-instructions.md): project-wide and
  stage rules.
- [.github/skills/](./.github/skills/): stage procedures.
- [.github/sdlc/](./.github/sdlc/): the audit log and its JSON Schema.
- [error_handling/](./error_handling/): error types, retry, and permission handling used by
  the agents and orchestrator.
- [scripts/sdlc_state.py](./scripts/sdlc_state.py): audit log updates, readable report, and
  backup restoration.

Instructions and recorded approvals guide the workflow; they do not grant tool permissions
or replace repository tests, code review, or access controls. Instruction loading depends
on the Copilot environment and settings; agents can read the shared instructions directly
when they are not already available.
