# Agentic SDLC Capstone

This repository demonstrates an end-to-end GitHub Copilot Agentic SDLC workflow from
Jira requirements to reviewed, tested, merge-ready pull request metadata.

## Jira Work Item

- [EPMCDMETST-80460](https://jiraeu.epam.com/browse/EPMCDMETST-80460)
- Summary: Add Book Format Filter to Non-Fiction Books Tab
- Status: Draft workflow artifacts; application implementation pending approval

## Jira Scope

The framework is restricted to:

- Board: `EPAM-CAPSTONE-PJ-KK`
- Board ID: `422507`
- Project: `EPMCDMETST`
- Project name: `EPM-CDME-TEST`

Ticket discovery must stay within the board. Ticket creation is allowed only in
`EPMCDMETST` and must be followed by board-membership verification. Creation requires
explicit approval.

## Start with the SDLC Orchestrator

In VS Code, select the Copilot harness and **SDLC Orchestrator** in the agent picker.
Start a new chat in this workspace and provide a board-verified Jira story key, for example:

```text
Coordinate the SDLC workflow for EPMCDMETST-81236.
Start with requirements and wait for my approval at every checkpoint.
```

The orchestrator uses the specialist agents, presents their results, and asks for your
decisions in the main chat. It checks existing artifacts before starting a different
story and records approval decisions in the relevant documents. It stops if Jira,
delegation, a required tool, or an approval is unavailable. Subagent availability and
tool access depend on the selected VS Code session and its configured integrations;
inspect the chat's tool activity to confirm delegation actually occurred. Instructions
and recorded approvals are not a security or permission boundary.

## SDLC Workflow

1. `.github/prompts/01-requirements.prompt.md`
2. `.github/prompts/02-architecture.prompt.md`
3. `.github/prompts/03-design-review.prompt.md`
4. `.github/prompts/04-implementation-plan.prompt.md`
5. `.github/prompts/05-implement-task.prompt.md`
6. `.github/prompts/06-code-review.prompt.md`
7. `.github/prompts/07-verify.prompt.md`
8. `.github/prompts/08-create-pr.prompt.md`

Human approval is required at the requirements, architecture, design review,
implementation-plan, implementation-task, PR, and merge checkpoints.

## Repository Areas

- Application source: `src/`
- Automated tests: `tests/`
- SDLC documentation: `docs/`
- Copilot custom agents: `.github/agents/`
- Stage instructions: `.github/instructions/`
- Prompt files: `.github/prompts/`
- Reusable agent skills: `.github/skills/`
- Hook guidance: `.github/hooks/`

## Current State

- Jira issue retrieved successfully.
- Jira requirements drafted in `docs/requirements.md`.
- Architecture, design review, and implementation plan are drafts.
- Open Jira interpretation questions remain in `docs/requirements.md`.
- No application source or test framework is present.
- No test or build has been executed.
- No commit, push, PR, or merge has been performed.

## Before Implementation

1. Review `docs/requirements.md`.
2. Approve or revise Jira-derived requirements.
3. Approve the architecture and resolve open questions.
4. Approve design-review findings.
5. Approve `docs/impl-plan.md`.
6. Approve one implementation task at a time.
