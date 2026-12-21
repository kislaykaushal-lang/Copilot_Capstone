# Design Review

## Status

Approved by user in chat on 2026-12-19; IMP-002 task proposal may proceed

## Inputs

- Approved requirements: [requirements.md](./requirements.md)
- Approved stack-integrated architecture: [architecture.md](./architecture.md)
- Approved implementation plan: [impl-plan.md](./impl-plan.md)
- Historical reviews:
  - [design-review-v1-approved.md](./archive/EPMCDMETST-81236/design-review-v1-approved.md)
  - [design-review-v2-approved.md](./archive/EPMCDMETST-81236/design-review-v2-approved.md)
- Jira story: EPMCDMETST-81236

## Scope and Evidence

Reviewed AC-001–AC-010, FR-001–FR-038, NFR-001, the Flask/Jinja architecture,
implementation-plan alignment, state and error handling, security, reliability,
testability, and operational fit.

IMP-001 added only the approved Flask app factory/package baseline and smoke test. Actual
validation:

| Command/check | Result |
|---|---|
| `.\.venv\Scripts\python.exe -m pip install -e ".[test]"` | Succeeded; Flask 3.1.3, pytest 9.2.0, Playwright 1.66.1 installed |
| `.\.venv\Scripts\python.exe -m pytest tests\test_app.py` | 1 passed |
| `.\.venv\Scripts\python.exe -m playwright --version` | Version 1.66.1 |
| Pylance syntax check for `src/shop_smart/__init__.py` | No syntax errors |

No routes, templates, sample records, search/filter logic, browser binaries, or UI tests
exist yet. No functional discovery tests or other validation commands were run.

## Acceptance-Criteria Coverage

| Criterion | Architecture coverage | Assessment |
|---|---|---|
| AC-001: Search by product name or keyword | Trimmed, case-insensitive partial matching across name and description | Covered |
| AC-002: Category, brand, minimum/maximum price, and availability filters | Filter state and rules are defined | Covered |
| AC-003: Apply multiple filters together | OR within category/brand; AND across active groups | Covered |
| AC-004: Update results based on selected filters | Coordinator updates state and invokes the query engine | Covered |
| AC-005: Sort by price ascending/descending and rating | Rating descending, price both directions, alphabetical tie-break | Covered |
| AC-006: Clear individual filter or reset all filters | Clear and reset state transitions, preserving search/sort | Covered |
| AC-007: Display meaningful no-match message | Distinct no-match state and exact message | Covered |
| AC-008: Validate invalid price ranges | Invalid values and exact message are specified | Covered |
| AC-009: Support pagination | Ten items/page, controls, boundary states, page reset | Covered |
| AC-010: Display name, price, category, stock availability | Fields and INR formatting are specified | Covered |

FR-001–FR-038 and NFR-001 are traced to architecture components. The local sample-data
fallback and separation of data access from discovery logic are included.

## Findings

### Minor

#### DR-01: HTTP/UI state transport remains an implementation decision

**Evidence:** `architecture.md`, Approved Stack and Current Baseline and Open Implementation
Decisions.

The architecture defines discovery state logically but does not choose how the Flask UI
transports it (for example, query parameters, form submissions, or session state).

**Impact:** Browser refresh, direct links, and state restoration could differ by
implementation.

**Recommendation:** Resolve this in an approved UI task. Preserve approved search, sort,
reset, and pagination behavior; verify the selected transport through Flask test-client and
Playwright tests. This is an implementation choice, not a requirement addition.

#### DR-02: Playwright browser binaries are not installed

**Evidence:** The Python Playwright package is installed, but no browser binary or UI suite
exists.

**Impact:** Browser tests cannot run until a browser is installed.

**Recommendation:** Add browser installation and version validation to a UI-test task.
Report UI tests as unrun until actually executed.

### Advisory

#### DR-03: Future asynchronous adapters need stale-result protection

**Evidence:** `architecture.md`, State and Data Flow; G5 in `impl-plan.md`.

The local adapter is planned to be synchronous but does not exist yet. A future
API/database adapter may be asynchronous and could return results for outdated state.

**Recommendation:** Implement the initial local adapter synchronously. If asynchronous
behavior is introduced later, obtain the G5 approval and test that only results for the
latest discovery state update the UI.

#### DR-04: Future adapter failure presentation remains unspecified

**Evidence:** `architecture.md`, Result and Error Handling.

Operation failures are distinct from no matches and invalid prices, but no future-source
failure message or established application convention exists.

**Recommendation:** Reuse an existing application convention if a future adapter is
introduced. Keep operation failures distinct from the exact no-match message.

#### DR-05: Security and operational fit are limited to current approved scope

**Evidence:** `architecture.md`, Security, Privacy, Reliability, and Observability;
`requirements.md`, NFR-001.

No authentication, authorization, privacy, performance, availability, or scale targets are
approved.

**Recommendation:** Treat inputs as untrusted, use Jinja's standard escaping, avoid logging
raw search terms or complete filter state, and keep sample data free of credentials or
personal information. Do not introduce additional infrastructure without approved
requirements.

## Prior Finding Reassessment

### Review revision 1

- **DR-01 - Unresolved search/filter/price/sort/pagination behavior:** Resolved by the
  approved user clarifications UC-001–UC-013.
- **DR-02 - Unknown application baseline and product source:** Resolved for this repository
  by selecting the required local sample-data fallback and the Flask/Jinja baseline.
- **DR-03 - In-flight result consistency:** Conditional future-adapter concern; covered by
  G5 if asynchronous behavior is introduced.
- **DR-04/DR-05 - Security and unspecified operational targets:** Remain advisory; no
  unsupported requirements or infrastructure are added.

### Review revision 2

- **DR-01 - Sort-only pagination behavior:** Addressed by approved G2: reset to page 1 on
  sort changes and classify no-match by total matches, not an empty page slice.
- **DR-02 - Results visible during invalid-price correction:** Addressed by approved G3:
  hide prior results, show the exact validation message, and recompute after correction.
- **DR-03 - Stale responses:** Conditional on future asynchronous data access; covered by G5.
- **DR-04 - Alphabetical collation:** Covered by approved G4, with deterministic comparator
  selection required before IMP-005.
- **DR-05 - Future adapter errors:** Advisory only; no exact failure text is required.
- **DR-06 - Security/operational scope:** Remains advisory and limited to approved
  requirements.

## Testability Assessment

The Flask app factory supports application setup and test-client tests. The stateless query
engine, replaceable data adapter, and explicit coordinator state support focused unit and
integration tests. Playwright is selected for future browser-level verification.

Tests for implementation tasks should cover:

- Search normalization and partial matching.
- Category/brand OR and cross-group AND.
- Availability selection, blank/inclusive price bounds, invalid values, and exact messages.
- INR formatting, sorting, tie-breaking, and the approved sort/page policy.
- Ten-item pagination, disabled boundary controls, page reset, and reset-all preservation.
- Operation failure distinct from no matches and invalid-price state.
- Data-access separation and representative local sample data.

## Overall Assessment

Architecture revision 3 accurately describes the approved Flask/Jinja baseline and keeps
data access separate from discovery logic. It covers all ten Jira acceptance criteria and
all approved clarified requirements. No Critical or Major findings remain.

The previous blockers are resolved. Remaining findings are implementation choices or
conditional future-adapter considerations, not unresolved product requirements.

**Recommendation: approve architecture revision 3 and proceed with the approved
implementation plan.** IMP-002 may start only after separate task approval. This review
does not authorize implementation.

## Approval Record

| Revision | Story | Stage | Scope | Decision | Date |
|---|---|---|---|---|---|
| 1 | EPMCDMETST-81236 | Design review | Clarified requirements and stack-neutral architecture | Approved historically; paused pending clarification | 2026-12-19 |
| 2 | EPMCDMETST-81236 | Design review | Clarified requirements and architecture revision 2 | Approved historically; proceed to planning | 2026-12-19 |
| 3 | EPMCDMETST-81236 | Design review | Stack-integrated architecture and IMP-001 evidence | Approved by user in chat; proceed to IMP-002 task proposal | 2026-12-19 |
