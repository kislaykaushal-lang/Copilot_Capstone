# Design Review

## Status

Draft - human approval required

## Inputs

- Approved requirements: [requirements.md](./requirements.md), EPMCDMETST-81236
- Approved architecture: [architecture.md](./architecture.md), EPMCDMETST-81236
- Review basis: `.github/prompts/03-design-review.prompt.md`, architecture and code
  instructions

## Scope and Evidence

The review assessed acceptance-criteria coverage, boundaries, error handling, security,
reliability, testability, and operational fit.

The repository has no application files in `src/` or `tests/`, and no root package
manifest. No implementation or tests exist; no test command was run.

## Acceptance-Criteria Coverage

| Criterion | Architecture coverage |
|---|---|
| AC-001: Search by product name or keyword | Product discovery UI, coordinator, and data access; matching rules remain open. |
| AC-002: Category, brand, minimum/maximum price, and availability filters | Inputs are identified at the UI, coordinator, and data-access boundary; values and semantics remain open. |
| AC-003: Apply multiple filters together | Assigned to the coordinator and data access; combination semantics remain open. |
| AC-004: Update results based on selected filters | Coordinator requests results and returns updated result state. |
| AC-005: Sort by price ascending/descending and rating | Sorting is included; rating direction and tie behavior remain open. |
| AC-006: Clear an individual filter or reset all filters | Individual clear preserves other filters; reset effect on search, sorting, and pagination remains open. |
| AC-007: Display a meaningful no-match message | No-match is distinct from operation failure; exact message remains open. |
| AC-008: Validate invalid price ranges | Validation responsibility is identified; invalid-range rules and presentation remain open. |
| AC-009: Support pagination | Pagination is included; page size, controls, and behavior after criteria changes remain open. |
| AC-010: Display name, price, category, and stock availability | Required fields are identified in the result and UI boundaries. |

## Findings

### Major

#### DR-01: Behavior-defining requirements remain unresolved

**Evidence:** `requirements.md`, Open Questions 1–9 and Out of Scope; `architecture.md`,
Validation and Result Handling and Open Decisions and Dependencies.

Search matching and case sensitivity; category and brand selection semantics; combination
of search and filters; availability values; price format, comparisons, and invalid-range
rules; no-match copy; rating direction and ties; and pagination details affect observable
behavior. The architecture leaves these undecided, but the design is not ready to guide
implementation while they remain unresolved.

**Impact:** Different implementations could satisfy the broad descriptions while behaving
incompatibly, and scenarios cannot verify expected behavior consistently.

**Recommendation:** Resolve these decisions in the requirements artifact before detailed
design or implementation relies on them. Do not infer rules in the architecture or
implementation.

#### DR-02: Product data source and existing application behavior are unknown

**Evidence:** `requirements.md`, Dependencies and Open Question 10; `architecture.md`,
Context, Logical Data and Interface, and Open Decisions and Dependencies.

The architecture correctly defers data source, API, schema, and technology selection
because the repository provides no application contracts. The requirements nevertheless
depend on product data that supports search, filters, sorting (including rating), pagination,
and the required display fields.

**Impact:** Feasibility and the eventual data-access boundary cannot be verified until the
source and its available attributes are known.

**Recommendation:** Identify the applicable product source and existing application behavior
before detailed design depends on them. Keep the logical boundary; do not select a source or
interface by assumption.

### Minor

#### DR-03: In-flight request consistency is unspecified

**Evidence:** `architecture.md`, State and Data Flow; `requirements.md`, AC-004 / FR-008.

If a shopper changes search or filters while an earlier request is still in progress, the
architecture does not state how displayed results remain consistent with the current
selections.

**Impact:** Depending on the eventual runtime and data-access behavior, an older response
could replace results for newer criteria.

**Recommendation:** Define expected result-consistency behavior when detailing the coordinator
and data-access interaction, using established application conventions once identified. Do
not prescribe a mechanism in this logical architecture without evidence.

### Advisory

#### DR-04: Security guidance is conceptual, not yet verifiable

**Evidence:** `architecture.md`, Security, Privacy, and Reliability.

The architecture calls for platform-standard input handling and avoiding unnecessary logging
of raw search terms. With no source, framework, or data interface selected, the review cannot
verify how inputs will be safely handled at the eventual data boundary.

**Recommendation:** At implementation design, apply the selected platform's safe
query-construction, input-handling, and logging conventions. No additional security
infrastructure is justified by the current requirements.

#### DR-05: Non-functional and operational targets are unspecified

**Evidence:** `requirements.md`, Non-Functional Requirements; `architecture.md`, Security,
Privacy, and Reliability and Alternatives and Decisions.

Jira states no performance, scale, availability, freshness, or other operational targets.
The architecture appropriately avoids adding caching, replication, or service decomposition
without evidence.

**Recommendation:** Do not treat the architecture as making quantitative operational
commitments. Do not add targets or infrastructure without approved requirements.

## Overall Assessment

The architecture is appropriately minimal for the available repository evidence. It
identifies logical responsibilities, state ownership, result/failure distinctions, and
traceability for all acceptance criteria. The test strategy maps tests to the criteria while
deferring framework-specific choices.

The findings concern unresolved requirements and dependencies, not a request to expand or
silently alter the approved architecture. **Recommendation: do not proceed to implementation
planning until the behavior-defining ambiguities and product-data dependency are addressed
through approved requirements or architecture revisions.** No implementation planning is
performed in this review.

## Approval Record

| Story | Stage | Scope | Decision | Date |
|---|---|---|---|---|
| EPMCDMETST-81236 | Design review | `docs/design-review.md` | Approved by user in chat; pause pending DR-01 and DR-02 resolution | 2026-12-19 |
