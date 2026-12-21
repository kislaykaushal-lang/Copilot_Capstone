# Implementation Plan

## Status

Draft - blocked until requirements and architecture approvals

## Dependency Rules

- No implementation task is approved until this plan is approved.
- Tasks must execute in ID order unless dependencies explicitly indicate otherwise.
- Blocked tasks remain blocked until their listed prerequisites are complete.

## Tasks

### IMP-001: Confirm application baseline and approved stack

- Status: Blocked
- Dependencies: Requirements approval, architecture approval
- Scope: Confirm application root, framework, package manifest, routes, and test framework.
- Requirements: All
- Acceptance criteria: Approved stack and existing source conventions are documented.
- Affected files: Repository manifest, existing source directories
- Tests: Repository baseline checks
- Validation: Project build/test discovery command selected from manifest
- Stop/rollback: Stop if no target application repository is available.

### IMP-002: Add format catalog model and allowlist

- Status: Blocked
- Dependencies: IMP-001
- Scope: Add normalized supported format values and validate filter input.
- Requirements: FR-002, FR-003
- Acceptance criteria: Exactly hardcover, paperback, eBook, and audiobook are accepted.
- Affected files: Catalog/domain module; tests
- Tests: Unit tests for supported, unknown, and missing format values
- Validation: Project test command
- Stop/rollback: Stop if existing catalog format conventions conflict.

### IMP-003: Implement Non-Fiction catalog filtering

- Status: Blocked
- Dependencies: IMP-002
- Scope: Filter catalog entries by Non-Fiction and selected format metadata.
- Requirements: FR-004
- Acceptance criteria: Single and multiple format selections return only matching entries.
- Affected files: Catalog service/API; tests
- Tests: Unit and integration tests for no filters, single filter, multiple formats, no matches
- Validation: Project test and integration command
- Stop/rollback: Stop on unresolved OR/AND semantics.

### IMP-004: Add tab-scoped filter state

- Status: Blocked
- Dependencies: IMP-001
- Scope: Add separate Non-Fiction and Fiction filter state ownership.
- Requirements: FR-006, FR-007
- Acceptance criteria: Fiction and Non-Fiction selections do not affect each other.
- Affected files: Tab state/controller module; tests
- Tests: Unit and UI/integration tests for tab isolation
- Validation: Project test command
- Stop/rollback: Stop if existing tab framework is incompatible with state model.

### IMP-005: Implement Non-Fiction Book Format UI

- Status: Blocked
- Dependencies: IMP-003, IMP-004
- Scope: Render four format options only on the Non-Fiction tab and update results.
- Requirements: FR-001, FR-003, FR-004, FR-005, FR-007
- Acceptance criteria: Options render, selection updates results, clearing restores full list.
- Affected files: Non-Fiction view/component, styles, tests
- Tests: UI/integration tests for render, select, clear, and tab visibility
- Validation: Project test and UI checks
- Stop/rollback: Stop if existing UI conventions or DOM APIs conflict.

### IMP-006: Verification and documentation

- Status: Blocked
- Dependencies: IMP-005
- Scope: Run tests, build/lint checks, validate acceptance criteria, and report evidence.
- Requirements: All
- Acceptance criteria: Verification report contains actual command output and traceability.
- Affected files: Tests and documentation
- Tests: Full relevant unit/integration/UI suite
- Validation: Existing project scripts plus documentation consistency check
- Stop/rollback: Do not claim success for failed or unexecuted checks.

