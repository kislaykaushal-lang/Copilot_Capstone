# Implementation Plan

## Status

Approved by user in chat on 2026-12-19. G2-G4 proposals and G1 stack/tooling selection are
approved; each remaining implementation task still requires separate approval.

## Approved Inputs

- Requirements for EPMCDMETST-81236, including UC-001–UC-013: approved in chat on
  2026-12-19.
- Revised architecture: approved in chat on 2026-12-19.
- Updated design review: approved in chat on 2026-12-19.

IMP-001 scaffold and IMP-002 product data implementation, review, and verification are
complete. Discovery behavior is not implemented; the user paused IMP-003 while requesting a
PR for IMP-002. PR preparation is blocked pending a base branch and push access on the
selected remote; the user will establish a base branch, grant push access, and target `main`.

## Decision Gates

| Gate | Proposed decision | Tasks affected |
|---|---|---|
| G1 - Stack and tooling | Python + Flask/Jinja and pytest + Playwright approved; IMP-001 scaffold is complete. | All implementation tasks |
| G2 - Sort/page behavior | Proposed: reset to page 1 on sort changes. Determine no-match from total matches, not an empty page slice. | IMP-006, IMP-007 |
| G3 - Invalid-price presentation | Proposed: hide prior results while price input is invalid; show the exact validation message; recompute after correction. | IMP-007, IMP-008 |
| G4 - Name collation | Before implementation, agree a deterministic product-name comparator supported by the selected runtime and test mixed-case names. | IMP-005 |
| G5 - Asynchronous data access | The planned local sample-data path is synchronous. If asynchronous access is introduced, stop for approval of latest-state-wins behavior and out-of-order tests. | IMP-007, IMP-009 if applicable |

G2–G4 are approved implementation choices, not changes to product requirements. G1's stack
and test-tool direction and IMP-001 scaffold are approved and complete. All subsequent
implementation tasks still require separate approval.

## Planning Conventions

- Each implementation task requires separate approval. Record task status and approval
  evidence individually; do not infer approval for later tasks.
- Paths below identify intended areas; downstream tasks must confirm concrete filenames
  before editing.
- Run the narrowest relevant tests first, then applicable broader checks; record actual
  commands and outcomes. Select exact paths and validation commands for TBD tasks before
  requesting their approval.
- If work reveals a requirement conflict, architecture change, missing decision, or scope
  expansion, stop and request direction.
- No Jira changes, commit, push, merge, or PR are included.

## Tasks

### IMP-001: Establish the approved Flask and test baseline

- **Status:** Complete; focused validation passed on 2026-12-19.
- **Purpose:** Establish the selected Python + Flask/Jinja application baseline and pytest +
  Playwright tooling.
- **Approval:** Stack, test-tool direction, and IMP-001 scaffold task approved by user in
  chat on 2026-12-19.
- **Affected files:** `pyproject.toml`, `src/shop_smart/__init__.py`, and
  `tests/test_app.py`.
- **Requirements:** FR-034, FR-035, NFR-001; enables AC-001–AC-010.
- **Dependencies:** None. Downstream implementation tasks are blocked until complete.
- **Steps:** Add a minimal installable Flask/Jinja package skeleton and app factory;
  configure Flask as a runtime dependency and pytest/Playwright as test dependencies; add a
  focused app-factory smoke test. Do not add routes, product data, or discovery behavior in
  this task.
- **Tests:** Unit - app-factory smoke test. Confirm the Playwright Python package is
  available; browser installation and UI tests remain in later tasks.
- **Validation commands run:**
  `.\.venv\Scripts\python.exe -m pip install -e ".[test]"`;
  `.\.venv\Scripts\python.exe -m pytest tests\test_app.py`;
  `.\.venv\Scripts\python.exe -m playwright --version`.
- **Results:** Dependency installation succeeded (Flask 3.1.3, pytest 9.2.0, Playwright
  1.66.1). `pytest tests\test_app.py`: 1 passed. Playwright version check returned 1.66.1.
  Pylance reported no syntax errors in `src/shop_smart/__init__.py`. Generated egg-info and
  test cache directories were removed after validation.
- **Stop/rollback:** Stop if Flask/Jinja conflicts with the approved architecture or tooling
  is unavailable. Remove only scaffold changes created by this task if rollback is needed.

### IMP-002: Add product records and the local JSON data boundary

- **Status:** Complete; implementation, review remediation, and focused validation passed
  on 2026-12-19.
- **Purpose:** Provide representative product records through a replaceable data-access
  layer, using the proposed JSON sample-data format.
- **Approval:** Approved by user in chat on 2026-12-19 for the JSON catalog, `Decimal`
  prices, listed model/repository/package-data files, and focused tests.
- **Affected files:** `src/shop_smart/models.py`,
  `src/shop_smart/data/__init__.py`, `src/shop_smart/data/products.json`,
  `src/shop_smart/data/repository.py`, `tests/unit/test_product_repository.py`, and
  `pyproject.toml` package-data configuration.
- **Requirements:** FR-017–FR-020, FR-034, FR-035, NFR-001; supports AC-001–AC-010.
- **Dependencies:** IMP-001 complete.
- **Steps:** Define a product record with name, description, category, brand, `Decimal` INR
  price, rating, and availability. Add at least 11 representative sample records so later
  tests can exercise pagination. Load records through a repository module that contains no
  search/filter logic. Include JSON package data in the project configuration.
- **Tests:** Unit - record fields/types, supported availability values, sample-data loading,
  and malformed/missing data failure behavior. Integration - consume records through the
  repository boundary; discovery filtering is tested in IMP-003.
- **Validation commands run:** `.\.venv\Scripts\python.exe -m pytest tests\unit\test_product_repository.py`;
  `.\.venv\Scripts\python.exe -m pytest tests`;
  `.\.venv\Scripts\python.exe -m pip install setuptools`;
  `.\.venv\Scripts\python.exe -m pip wheel --no-deps --no-build-isolation --wheel-dir <temporary-directory> .`
  followed by a wheel-content check for `shop_smart/data/products.json`.
- **Results:** Focused repository suite: 6 passed; complete current suite: 7 passed. The
  first wheel attempt could not import the declared build backend because setuptools was
  absent; after installing the declared build requirement (setuptools 84.2.1), the repeat
  succeeded and contained `shop_smart/data/products.json`. Generated build output was
  removed.
- **Review remediation validation:** `.\.venv\Scripts\python.exe -m pytest tests\unit\test_product_repository.py`
  passed with 8 tests; `.\.venv\Scripts\python.exe -m pytest tests` passed with 9 tests
  after the approved P2/P3 fixes.
- **Verification:** `docs/verification-report.md` records 8 focused tests, 9 tests in the
  full current suite, wheel package-data inclusion, and the explicit limits of IMP-002
  coverage.
- **Stop/rollback:** Stop if an existing product source is discovered or the JSON format
  conflicts with approved architecture. Revert only this task's data/model/repository
  changes if needed.

### IMP-003: Implement search and filter matching

- **Purpose:** Implement the specified search and combined filter semantics independently of
  storage and UI.
- **Approval:** Draft; user paused and did not approve this task on 2026-12-19 while
  requesting a PR for completed IMP-002.
- **Affected files:** `src/shop_smart/discovery.py` and
  `tests/unit/test_discovery.py`.
- **Requirements:** FR-001–FR-008, FR-021–FR-024, FR-037–FR-038; AC-001–AC-004.
- **Dependencies:** IMP-001, IMP-002.
- **Steps:** Implement a stateless matcher over supplied `Product` records. Trim search text
  and match case-insensitive partial text in name and description. Apply OR within selected
  categories and brands, AND across active groups, inclusive `Decimal` price bounds, and
  optional single-select availability. Treat empty selections and inactive (`None`) bounds
  as unrestricted. Keep price-input validation, sorting, pagination, and UI outside this task.
- **Tests:** Unit - trimmed/case-insensitive partial name and description, category/brand OR,
  cross-group AND, inclusive price boundaries, inactive bounds, selected/unselected
  availability, and empty input. Integration - run matching against the IMP-002 sample
  records. Invalid raw price validation is covered by IMP-004.
- **Validation:** `.\.venv\Scripts\python.exe -m pytest tests\unit\test_discovery.py`.
- **Stop/rollback:** Stop if matching requires behavior beyond the approved requirements or
  conflicts with the `Decimal` product model. Revert only this task's query changes if needed.

### IMP-004: Implement price validation and presentation

- **Purpose:** Validate raw price input and format displayed prices.
- **Approval:** Draft; separate task approval required.
- **Affected files:** Price validation/formatting under `src/`; focused tests under `tests/`;
  exact paths TBD.
- **Requirements:** FR-015, FR-018, FR-025–FR-028, FR-038; AC-008, AC-010.
- **Dependencies:** IMP-001.
- **Steps:** Treat blank bounds as inactive; reject negative or non-numeric nonblank inputs
  and minimum greater than maximum; expose the exact validation message in `requirements.md`;
  display INR to two decimal places.
- **Tests:** Unit - each invalid case, equal bounds, one/both blank, valid inputs, exact
  message, and two-decimal formatting. Integration - validated bounds reach matching without
  interpreting blanks as zero.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop if numeric parsing or formatting requires a decision beyond the
  approved requirements. Revert only this task's changes if needed.

### IMP-005: Implement deterministic sorting

- **Purpose:** Sort matched products before pagination.
- **Approval:** Draft; separate task approval and G4 collation decision required.
- **Affected files:** Sorting logic under `src/`; focused tests under `tests/`; exact paths
  TBD.
- **Requirements:** FR-009–FR-011, FR-030–FR-031; AC-005.
- **Dependencies:** IMP-001, IMP-003, G4.
- **Steps:** Use descending rating order by default; support ascending and descending price;
  resolve equal primary values with product name ascending using the approved comparator.
- **Tests:** Unit - all sort modes, default, equal values, representative names under approved
  collation, and input immutability. Integration - sort filtered results.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop if the comparator cannot be agreed or conflicts with alphabetical
  ascending. Revert only this task's sorting changes if needed.

### IMP-006: Implement pagination and result classification

- **Purpose:** Produce 10-item pages and distinguish no matches from an empty page.
- **Approval:** Draft; separate task approval and G2 decision required.
- **Affected files:** Pagination/result logic under `src/`; focused tests under `tests/`;
  exact paths TBD.
- **Requirements:** FR-014, FR-016, FR-029, FR-032; AC-007, AC-009.
- **Dependencies:** IMP-001, IMP-003, IMP-005, G2.
- **Steps:** Produce page metadata, numbered controls, and boundary states. Determine
  no-match from total matches, not from an empty page slice. Apply the approved behavior for
  out-of-range pages after sorting.
- **Tests:** Unit - zero, one, ten, eleven, and multi-page matches; first/last disabled
  states; out-of-range page with nonzero total. Integration - filter, sort, then paginate;
  verify exact no-match classification.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop if out-of-range behavior requires a policy beyond G2. Revert only
  this task's pagination changes if needed.

### IMP-007: Implement discovery state transitions

- **Purpose:** Coordinate user actions, validation, data access, and result state.
- **Approval:** Draft; separate task approval and G2/G3 decisions required.
- **Affected files:** Discovery coordinator/state under `src/`; focused tests under `tests/`;
  exact paths TBD.
- **Requirements:** FR-008, FR-012–FR-015, FR-028–FR-029, FR-033, FR-036–FR-038; AC-004,
  AC-006–AC-009; FR-035, NFR-001.
- **Dependencies:** IMP-001, IMP-002, IMP-003, IMP-004, IMP-006, G2, G3; G5 if asynchronous
  access is introduced.
- **Steps:** Own raw input and selection state; reset page on search/filter changes; clear an
  individual filter without changing other filters; reset all filters while preserving search
  and sort and returning to page 1; keep invalid price, no-match, and operation-failure
  states distinct. Apply the approved G2/G3 behavior.
- **Tests:** Unit - individual clears, criteria changes from a later page, reset preservation,
  sort from the last page, invalid/corrected input. Integration - coordinator with adapter
  and query logic; retrieval failure is neither validation nor no-match. If asynchronous
  access is approved, test out-of-order responses.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop if G2/G3 are unresolved or asynchronous behavior is introduced
  without G5 approval. Revert only this task's coordinator changes if needed.

### IMP-008: Build discovery controls and result presentation

- **Purpose:** Connect the UI to coordinator actions and render product/result states.
- **Approval:** Draft; separate task approval required.
- **Affected files:** UI entry point, controls, and result presentation under `src/`; UI
  tests under `tests/`; exact paths TBD.
- **Requirements:** FR-001–FR-020, FR-022, FR-024–FR-025, FR-028–FR-029, FR-032,
  FR-036–FR-038; AC-001–AC-010.
- **Dependencies:** IMP-001, IMP-004, IMP-006, IMP-007, G3.
- **Steps:** Provide search, category/brand multi-select, price bounds, single-select
  availability, sort, individual clear, reset-all, and page controls. Render required product
  fields, INR price, exact validation/no-match messages, and operation failure distinctly.
- **Tests:** Unit - field and exact-message rendering. Integration - actions dispatch and
  render coordinator states. UI - selection controls, reset preservation, boundary page
  controls, invalid-price behavior per G3, no-match, and recovery.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop if UI or failure presentation requires unapproved scope. Revert
  only this task's UI changes if needed.

### IMP-009: Verify end-to-end discovery behavior

- **Purpose:** Exercise approved scenarios across the complete application.
- **Approval:** Draft; separate task approval required.
- **Affected files:** Integration and UI tests under `tests/`; exact paths TBD.
- **Requirements:** FR-001–FR-038, NFR-001; AC-001–AC-010.
- **Dependencies:** IMP-001–IMP-008; applicable decision gates.
- **Steps:** Implement end-to-end scenarios SC-001–SC-011 with controlled representative
  data; verify data-access separation and distinct failure handling. Record defects without
  silently expanding scope.
- **Tests:** Unit - rerun affected focused suites. Integration - combined search/filter,
  sort, pagination, source failure, and reset. UI - messages, currency, controls, page
  changes, invalid-price correction, no-match, and required fields.
- **Validation:** TBD - stack/test runner not selected. Run focused integration/UI tests
  before broader suites.
- **Stop/rollback:** Stop on requirement conflict, missing decision, or unrelated defect.
  Remove only task-added tests if rollback is required; seek separate approval for out-of-
  scope fixes.

### IMP-010: Perform final validation and status review

- **Purpose:** Verify traceability and report actual validation evidence.
- **Approval:** Draft; separate task approval required.
- **Affected files:** `docs/impl-plan.md` for authorized status/evidence updates; exact paths
  TBD.
- **Requirements:** FR-001–FR-038, NFR-001; AC-001–AC-010.
- **Dependencies:** IMP-001–IMP-009.
- **Steps:** Review requirement/scenario coverage; run focused checks, then applicable
  broader tests and build; inspect changes for accidental files and sensitive information;
  record commands, outcomes, and remaining gaps. No release or Jira actions.
- **Tests:** Execute selected unit, integration, and UI suites and report failures or
  inconclusive results accurately.
- **Validation:** TBD - stack/test runner not selected.
- **Stop/rollback:** Stop on failed/inconclusive checks, missing coverage, or unexpected
  changes. Report blockers; do not mark work complete or revert unrelated changes.

## Coverage Index

| Requirements / acceptance criteria | Primary tasks |
|---|---|
| FR-001, FR-021; AC-001 | IMP-003, IMP-008, IMP-009 |
| FR-002–FR-006, FR-022, FR-024, FR-026, FR-037–FR-038; AC-002 | IMP-003, IMP-004, IMP-008, IMP-009 |
| FR-007, FR-023; AC-003 | IMP-003, IMP-009 |
| FR-008; AC-004 | IMP-003, IMP-007–IMP-009 |
| FR-009–FR-011, FR-030–FR-031; AC-005 | IMP-005, IMP-008–IMP-009 |
| FR-012–FR-013, FR-036; AC-006 | IMP-007–IMP-009 |
| FR-014, FR-029; AC-007 | IMP-006–IMP-009 |
| FR-015, FR-027–FR-028; AC-008 | IMP-004, IMP-007–IMP-009 |
| FR-016, FR-032–FR-033; AC-009 | IMP-006–IMP-009 |
| FR-017–FR-020, FR-025; AC-010 | IMP-004, IMP-008–IMP-009 |
| FR-034–FR-035, NFR-001 | IMP-001–IMP-003, IMP-007, IMP-009 |

## PR Request Status

The user requested a PR for IMP-002 and selected all currently untracked workspace files,
with head branch `feature/EPMCDMETST-81236-IMP-002` and base branch `main`, at
`https://github.com/kislaykaushal-lang/Copilot_Capstone`. GitHub reports the selected
repository has no branches and the connected account lacks push permission. The local
repository has no commits or configured remote. The user stated they will establish a base
branch and grant push access. No commit, push, or PR has been made; resume after the user
confirms the setup is ready.

## Approval Record

| Story | Stage | Scope | Decision | Date |
|---|---|---|---|---|
| EPMCDMETST-81236 | Implementation plan | `docs/impl-plan.md` | Approved by user in chat, including G2-G4 proposals | 2026-12-19 |
| EPMCDMETST-81236 | IMP-001 stack/tooling selection | Python + Flask/Jinja; pytest + Playwright | Approved by user in chat | 2026-12-19 |
| EPMCDMETST-81236 | IMP-001 implementation task | Approved scaffold files and focused validation | Approved by user in chat; completed | 2026-12-19 |
| EPMCDMETST-81236 | IMP-001 completion | Approved scaffold and focused validation | Complete; install and smoke test passed | 2026-12-19 |
| EPMCDMETST-81236 | IMP-002 implementation task | JSON product catalog, `Decimal` prices, repository boundary, and focused tests | Approved by user in chat | 2026-12-19 |
| EPMCDMETST-81236 | IMP-002 completion | Product model, packaged sample catalog, repository, and focused tests | Complete; 6 tests passed and wheel included JSON catalog | 2026-12-19 |
| EPMCDMETST-81236 | IMP-002 review remediation | P2 rating-overflow guard and P3 exact fractional-price test | Approved by user in chat | 2026-12-19 |
| EPMCDMETST-81236 | IMP-002 remediation completion | P2/P3 review findings | 8 focused tests and 9 full tests passed | 2026-12-19 |
| EPMCDMETST-81236 | IMP-002 verification | Product model, packaged catalog, repository errors, and package data | 8 focused tests, 9 full tests, and wheel package-data check passed; AC-001–AC-009 remain out of scope | 2026-12-19 |
| EPMCDMETST-81236 | IMP-003 task | Proposed stateless search/filter matcher and focused tests | User paused; task not approved while requesting a PR for IMP-002 | 2026-12-19 |
| EPMCDMETST-81236 | PR request | All currently untracked workspace files; head `feature/EPMCDMETST-81236-IMP-002`; target `main` | Requested by user; blocked pending base-branch and push-access setup | 2026-12-19 |

Implementation must still wait for separate approval of each remaining task.
