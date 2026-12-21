# Design Review

## Status

Approved by user in chat; implementation planning may proceed

## Inputs

- Approved requirements: [requirements.md](./requirements.md)
- Approved revised architecture: [architecture.md](./architecture.md)
- Prior review: [design-review-v1-approved.md](./archive/EPMCDMETST-81236/design-review-v1-approved.md)
  (historical; its requirements and architecture predate the clarifications)
- Jira story: EPMCDMETST-81236

## Scope and Evidence

Reviewed coverage of AC-001–AC-010, FR-001–FR-038, NFR-001, component boundaries, data
flow, errors, security, reliability, testability, and operational fit.

The repository has no source files in `src/` or `tests/`, no root package manifest, no
product database/application baseline, and no test framework. No implementation or tests
exist; no test command was run.

## Acceptance-Criteria Coverage

| Criterion | Architecture coverage | Assessment |
|---|---|---|
| AC-001: Search by product name or keyword | Trimmed, case-insensitive partial matching across name and description | Covered |
| AC-002: Category, brand, minimum/maximum price, and availability filters | Filter state and rules are defined | Covered |
| AC-003: Apply multiple filters together | OR within category/brand; AND across active groups | Covered |
| AC-004: Update results based on selected filters | Coordinator updates state and invokes the query engine | Covered |
| AC-005: Sort by price ascending/descending and rating | Rating descending, price both directions, alphabetical tie-break | Covered |
| AC-006: Clear individual filter or reset all filters | Clear and reset state transitions, preserved search/sort | Covered |
| AC-007: Display meaningful no-match message | Distinct no-match state and exact message | Covered |
| AC-008: Validate invalid price ranges | Invalid values and exact message are specified | Covered |
| AC-009: Support pagination | Ten items/page, controls, boundary states, page reset | Covered |
| AC-010: Display name, price, category, stock availability | Fields and INR formatting are specified | Covered |

FR-001–FR-038 and NFR-001 are traced to architecture components in
`docs/architecture.md`. The local sample-data fallback and separation from discovery
logic are included.

## Findings

### Major

#### DR-01: Sort-only changes may leave pagination out of range

**Evidence:** `architecture.md`, Pagination and Open Implementation Decisions;
`requirements.md`, FR-033 and UC-009.

The architecture does not specify whether a sort change on a later page resets, preserves,
or clamps the current page. Preserving an invalid page could return an empty page even when
products match.

**Impact:** The UI could show an empty result or mistakenly show no-match feedback after a
sort change.

**Recommendation:** Select and document a deterministic implementation policy during
implementation planning: reset to page 1 on sort changes, or preserve a valid page and clamp
an out-of-range page. No-match state must reflect zero total matches, not merely an empty page
slice. Add tests for sorting from the last page.

This is an implementation choice, not a change to an approved requirement.

### Minor

#### DR-02: Result visibility while correcting invalid price input is unspecified

**Evidence:** `architecture.md`, Price Validation and Open Implementation Decisions;
`requirements.md`, FR-027–FR-028 and SC-008.

The exact validation behavior is defined, but the documents do not say whether previous
results remain visible while invalid values are being corrected.

**Impact:** Implementations and tests may differ on the visibility of stale results during
validation.

**Recommendation:** Select and document a UI convention during implementation planning.
Invalid input must remain distinct from no matches and operation failure.

#### DR-03: Rapid successive requests need a stale-result policy if data access becomes asynchronous

**Evidence:** `architecture.md`, State and Data Flow and Result and Error Handling;
`requirements.md`, AC-004 and FR-008.

The architecture permits a future API/database adapter but does not state how older
asynchronous responses are prevented from replacing results for newer search/filter state.

**Impact:** A future asynchronous adapter could render results for an obsolete query.

**Recommendation:** During implementation design, ensure only results corresponding to the
latest discovery state update the UI, using the chosen runtime's established approach. Add
out-of-order response tests if requests become asynchronous.

### Advisory

#### DR-04: Alphabetical collation details are unspecified

**Evidence:** `architecture.md`, Sorting and Open Implementation Decisions;
`requirements.md`, FR-031 and UC-008.

Name-ascending tie-breaking is defined, but locale/case collation is not.

**Recommendation:** Use a deterministic product-name comparison and test representative
names. Do not introduce locale-specific behavior beyond what the selected runtime provides.

#### DR-05: Future data-access failure presentation is not specified

**Evidence:** `architecture.md`, Result and Error Handling and Open Implementation Decisions;
`requirements.md`, FR-014 and FR-029.

The architecture correctly distinguishes operation failure from no matches but has no
existing application convention or approved failure message to reuse.

**Recommendation:** If a future API/database adapter is introduced, use its established
error-presentation conventions. Keep operation failure distinct from the exact no-match
message.

#### DR-06: Security and operational fit cannot be fully verified without an application baseline

**Evidence:** `architecture.md`, Security, Privacy, Reliability, and Observability;
`requirements.md`, NFR-001.

No authentication, privacy, performance, availability, or scale targets are approved. The
architecture appropriately adds no infrastructure or quantitative commitments.

**Recommendation:** At implementation design, use safe input/query handling and existing
logging conventions if a baseline becomes available. Do not add security or operational
infrastructure without approved requirements.

## Prior Finding Reassessment

- **Prior DR-01 (behavior-defining requirements unresolved): Resolved.** The clarified
  requirements specify search, filter semantics, availability, price behavior, exact
  messages, sorting, tie-breaking, pagination, and reset behavior.
- **Prior DR-02 (unknown product source/application baseline): Resolved for this repository.**
  No existing source was found; the requirements-authorized local sample-data fallback is
  specified, with a replaceable data-access boundary.

## Verification Considerations

Implementation planning should map tests to the requirements and cover:

- Search normalization and partial matching; category/brand OR and cross-group AND.
- Availability selection, blank price bounds, inclusive comparisons, and invalid-price
  validation.
- Exact no-match and validation messages.
- INR formatting, rating/price sorting, and name tie-breaking.
- Ten-item pagination, disabled controls, reset behavior, and sort changes from a later page.
- Individual clear and reset-all preservation behavior.
- Local sample data, data-access separation, and operation failures distinct from no matches.

No tests or test command were run because no application or test framework exists.

## Overall Assessment

The revised architecture covers all ten Jira acceptance criteria and reflects the approved
user clarifications. The former requirements and data-source blockers are resolved. The
remaining findings are implementation choices or future-adapter reliability considerations,
not unresolved product requirements.

**Recommendation: approve for implementation planning.** Planning should explicitly propose
decisions for DR-01 and DR-02, and distinguish current local synchronous sample-data behavior
from future asynchronous adapters. No architecture edits are required before planning.

## Approval Record

| Revision | Story | Stage | Scope | Decision | Date |
|---|---|---|---|---|---|
| 1 | EPMCDMETST-81236 | Design review | Prior requirements and architecture | Approved by user in chat; paused pending old DR-01/DR-02 (historical) | 2026-12-19 |
| 2 | EPMCDMETST-81236 | Design review | Clarified requirements and revised architecture | Approved by user in chat; proceed to implementation planning | 2026-12-19 |
