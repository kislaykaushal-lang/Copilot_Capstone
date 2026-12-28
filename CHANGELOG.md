# Changelog

Notable changes are recorded here at the repository root. Entries under Unreleased are
not release or merge announcements. Preserve history, group changes under Added, Changed,
Fixed, or Removed as applicable, and link related PRs when their numbers are known.
Create dated/versioned release sections only when a release actually occurs.

## Unreleased

### Added

- Versioned persistent SDLC execution state and history with atomic writes, backup
  restoration, lifecycle statuses, agent tracking, and bounded retry classification
  (local changes; publication pending).
- Branch-first checkpoint before Jira requirements work, including verified base selection,
  ticket-branch resumption, and protection of unrelated local changes
  ([PR #1](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/1)).
- Root-level changelog as the shared record of notable changes and their related PRs
  (local changes; publication pending).

### Changed

- Consolidated project and stage instructions into the shared Copilot instructions.
- Replaced ticket-specific README content with a reusable framework usage guide
  ([PR #1](https://github.com/kislaykaushal-lang/Copilot_Capstone/pull/1)).
- Extended the PR agent workflow to publish and verify an open PR after review,
  verification, and explicit publication approvals (local changes; publication pending).
- Required safe return to `main` after PR verification and a fresh ticket branch from
  up-to-date `main` for each new story; implementation on `main` is prohibited
  (local changes; publication pending).

### Removed

- Previous story artifacts, archives, ShopSmart implementation and tests, and their
  application-specific package configuration to prepare for a new story.
