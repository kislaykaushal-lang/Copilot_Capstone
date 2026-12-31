# Changelog

Notable changes are recorded here at the repository root. Entries under Unreleased are
not release or merge announcements. Preserve history, group changes under Added, Changed,
Fixed, or Removed as applicable, and link related PRs when their numbers are known.
Create dated/versioned release sections only when a release actually occurs.

## Unreleased

### Added

- Shared API foundation: injectable clock with a configurable time zone, RFC 9457 Problem
  Details errors with a `code` from one catalog and field-level `errors`, deny-by-default
  stateless security (no sign-in mechanism yet), and console log redaction; adds the Spring
  MVC web starter ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Maven and Spring Boot baseline for the Employee Leave Management System (Spring Data JPA,
  validation, security, in-memory H2, context smoke tests, and JaCoCo reporting), with no
  default security user or committed credentials
  ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Persistent SDLC audit log with atomic writes and backup restoration, recording agent runs,
  approvals with approver and comment, and stop reasons, with a generated readable report in
  `docs/audit-report.md`
  ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Orchestrator resume from the audit log, gated agent dispatch with execution context, and
  error handling in `error_handling/`: three retries for transient errors and a
  permission-required stop for access errors
  ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Branch-first checkpoint before Jira requirements work, including verified base selection,
  ticket-branch resumption, and protection of unrelated local changes
  ([PR #1](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/1)).
- Root-level changelog as the shared record of notable changes and their related PRs
  (local changes; publication pending).
- `test-agent`, dispatched alongside `implementation-agent` on every approved implementation
  task under its own task ID (`<task>-tests`): tests each increment as it lands and reruns
  earlier tests in the same pass, so testing happens with the build instead of only after it
  (local changes; publication pending).
- Consistent agent frontmatter across every specialist (`name`, `model: inherit`, and a
  `stage` matching `scripts/sdlc_state.py`'s own `FLOW` keys), and a plain-language explainer
  page, `docs/relay-and-fork.html`, describing the orchestrator's sequential stages and the
  implementation/test parallel pairing (local changes; publication pending).
- Custom entry points for checking status, resuming, and reworking: `/sdlc-status`,
  `/sdlc-resume`, and `/sdlc-rework` for Claude Code (`.claude/commands/`) and the equivalent
  prompt files for Copilot Chat (`.github/prompts/`) (local changes; publication pending).

### Changed

- Consolidated project and stage instructions into the shared Copilot instructions.
- Replaced ticket-specific README content with a reusable framework usage guide
  ([PR #1](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/1)).
- Extended the PR agent workflow to publish and verify an open PR after review,
  verification, and explicit publication approvals (local changes; publication pending).
- Required safe return to `main` after PR verification and a fresh ticket branch from
  up-to-date `main` for each new story; implementation on `main` is prohibited
  (local changes; publication pending).
- Implementation agent now builds each task in small, announced increments instead of
  implementing the whole task before any test is written
  (local changes; publication pending).

### Fixed

- `scripts/sdlc_state.py` type-safety issues found by `mypy` (dict key/value type
  inference on mixed-type dictionaries, and two provably-non-null values mypy couldn't
  narrow) with explicit annotations and assertions instead of a `# type: ignore`
  (local changes; publication pending).

### Removed

- Jira integration and board checks: Confluence pages are now the only requirements source
  ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Unused review agent, hook notes, duplicate skill set, duplicate Confluence connection,
  prompt files replaced by numbered skills, the separate history store, and committed
  Python cache files ([PR #3](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/3)).
- Previous story artifacts, archives, ShopSmart implementation and tests, and their
  application-specific package configuration to prepare for a new story.
