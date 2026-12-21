# Architecture

## Status

Draft - clarified-requirements architecture pending fresh user approval

This revision is based on the approved clarified requirements in
[requirements.md](./requirements.md). The earlier approved architecture is preserved at
[`docs/archive/EPMCDMETST-81236/architecture-v1-approved.md`](./archive/EPMCDMETST-81236/architecture-v1-approved.md);
its approval applies only to that prior revision.

## Context

Repository inspection found no application files in `src/` or `tests/`, no root package
manifest, and no existing product database or application architecture. As required by
FR-034, local representative sample product data is therefore the applicable source for
this repository. Product data access must remain separate from discovery logic under
FR-035/NFR-001 so a future API or database can be integrated behind the same boundary.

No runtime, framework, UI library, API contract, database, or test framework is selected.
This document defines logical responsibilities and behavior only.

## Responsibilities and Boundaries

| Component | Responsibility | Boundary |
|---|---|---|
| Product discovery UI | Collect search, filter, sort, clear/reset, and pagination actions; render products and validation/no-match feedback. | Does not implement matching rules or own product data. |
| Discovery coordinator | Own discovery state, apply user actions, validate price ranges, reset pagination as required, invoke discovery, and provide result state to the UI. | Does not access product storage directly. |
| Discovery query engine | Apply the approved search, filter, sort, tie-break, and pagination rules to product records. | Stateless; does not own UI state or retrieve records. |
| Product data access | Retrieve product records through a source adapter, independently of search/filter logic. | Does not decide discovery semantics. |
| Local sample data adapter | Provide representative local product records while no existing source is available. | Replaceable with a future API/database adapter without moving search/filter rules. |

These are logical components, not separate services or processes.

## Data Model

### Product Record

| Field | Purpose |
|---|---|
| Name | Partial search, display, and alphabetical tie-breaking |
| Description | Partial search |
| Category | Category filtering and display |
| Brand | Brand filtering |
| Price | Numeric INR value for filtering and sorting; formatted for display |
| Rating | Rating sort |
| Availability | `In Stock` or `Out of Stock`; filtering and display |

The sample data must include the fields required for search, filters, sorting, and display,
with representative categories, brands, prices, ratings, and availability. Price display
formatting belongs at the presentation boundary, not in stored data.

### Discovery State

The coordinator owns:

- Search text
- Selected categories and brands
- Raw minimum and maximum price inputs
- Optional single availability selection
- Sort selection
- Current page
- Current result, validation, or operation-failure state

The logical query passed to the discovery engine contains normalized search text, active
filter values, the selected sort, page number, and page size.

## Logical Interfaces

The data-access boundary retrieves source-neutral product records. The query engine accepts
those records and the current discovery query, then returns the matching, sorted, paginated
result. The coordinator translates UI actions into state changes and invokes these logical
operations.

No field types, API endpoints, database schema, storage format, or transport are prescribed.
The local data adapter may initially expose the sample collection; a future adapter can
provide records from an API or database without taking ownership of search/filter logic.

## State and Data Flow

```mermaid
flowchart LR
    Shopper[Shopper] --> UI[Product discovery UI]
    UI --> Coordinator[Discovery coordinator]
    Coordinator --> DataAccess[Product data access]
    DataAccess --> Adapter[Local sample data adapter]
    Adapter --> Records[Product records]
    Records --> Engine[Discovery query engine]
    Coordinator --> Engine
    Engine --> Coordinator
    Coordinator --> UI
```

```mermaid
sequenceDiagram
    participant Shopper
    participant UI as Product discovery UI
    participant Coordinator as Discovery coordinator
    participant Data as Product data access
    participant Engine as Discovery query engine

    Shopper->>UI: Search, change filters/sort, clear/reset, or navigate
    UI->>Coordinator: Send action
    Coordinator->>Coordinator: Update state and validate price range
    alt Invalid price range
        Coordinator-->>UI: Show exact validation message
    else Valid query
        Coordinator->>Data: Retrieve product records
        alt Data retrieval succeeds
            Data-->>Coordinator: Product records
            Coordinator->>Engine: Execute discovery query
            Engine-->>Coordinator: Matching, sorted, paginated result
            Coordinator-->>UI: Results or no-match state
        else Data retrieval fails
            Data-->>Coordinator: Operation failure
            Coordinator-->>UI: Operation-failure state
        end
    end
    UI-->>Shopper: Render products, validation, or no-match state
```

The query engine does not mutate product records or coordinator state. Individual filter
clearing preserves other selections.

## Search, Filtering, Sorting, and Pagination

### Search and filters

- Trim leading and trailing spaces from search input.
- Match case-insensitively and partially against product name and description.
- Multiple selected categories match with OR; multiple selected brands match with OR.
- Search, category, brand, price, and availability groups combine with AND.
- No active selection in a filter group imposes no restriction for that group.
- Availability is single-select: `In Stock` or `Out of Stock`.
- Minimum and maximum price bounds are inclusive.
- A blank bound is inactive; both blank means no price restriction.

### Price validation

Reject negative values, non-numeric nonblank values, and a minimum greater than the maximum.
Display exactly:

```text
Please enter a valid price range. Minimum price must be less than or equal to maximum price.
```

Blank values are not treated as invalid numeric input. The requirements do not specify
whether existing results remain visible while invalid values are being corrected; this
revision does not choose that behavior.

### Sorting

- Rating sort uses descending order by default.
- Price supports ascending and descending order.
- Products tied on the primary sort value are ordered by product name alphabetically
  ascending.

The exact locale/collation used for alphabetical order is an implementation choice.

### Pagination

- Display 10 products per page with Previous, Next, and numbered page controls.
- Disable Previous on the first page and Next on the last page.
- Reset to page 1 when search criteria or filters change.
- Reset all filters also returns to page 1.
- Reset all filters clears category, brand, price, and availability selections, preserves
  search text and sort selection.
- The requirements do not specify whether a sort-only change resets the current page; this
  architecture does not prescribe that behavior.

## Result and Error Handling

- A valid query with no matching products is a no-match result, not an operation failure.
  Display exactly:

  ```text
  No products found matching your search criteria. Try adjusting or clearing your filters.
  ```

- Invalid price input is reported with the exact validation message above and is not treated
  as a valid search result.
- A data-access failure is distinguishable from both no matches and invalid price input.
  No failure message is specified; reuse application conventions if an application is
  introduced.
- Display each product's name, price in INR to two decimal places, category, and stock
  availability.

## Security, Privacy, and Reliability

- No authentication, authorization, user profile, or tracking behavior is required by this
  story.
- Treat search and filter inputs as untrusted input at the data/query boundary.
- Do not log raw search terms or complete filter state unless an approved application policy
  requires it.
- Keep sample data free of credentials and personal information.
- Keep operation failures distinct from empty results.
- No performance, availability, freshness, or scale targets are stated. Caching, replicated
  storage, and service decomposition are not proposed.

## Observability

No logging or metrics requirements are defined. Reuse an existing application's conventions
if an application is introduced; do not add standalone observability infrastructure. Avoid
recording raw search text or full filter state.

## Testability

No application source, test files, or test framework is present. Once those are selected,
tests should cover:

- Case-insensitive partial matching across name and description, including trimmed input.
- OR within category and brand selections; AND across active filter groups.
- Single-select availability and no-selection behavior.
- Inclusive and blank price bounds, invalid values, and exact validation message.
- INR formatting, rating/price sorting, and alphabetical tie-breaking.
- Exact no-match message.
- Page size, controls, boundary disabled states, and page reset behavior.
- Individual clear and reset-all preservation behavior.
- Data-access separation and operation-failure distinction.

No test command or framework-specific test structure is selected in this architecture.

## Alternatives and Decisions

| Topic | Decision | Rationale |
|---|---|---|
| Product source | Use local representative sample data now; keep a replaceable adapter boundary. | No database or application source exists in the repository; FR-034 gives this fallback. |
| Discovery logic | Keep search/filter logic in a query engine, separate from data access. | Required by FR-035/NFR-001 and enables future source integration. |
| Technology stack | Not selected. | No runtime or framework is established by repository evidence. |
| Deployment | Keep responsibilities logical; no separate services. | No scale or operational requirement justifies service decomposition. |
| Filtering location | Execute the query engine over records supplied through data access. | The current source is local sample data; no API/database capability is present to justify source-side filtering. |
| Sample data storage format | Deferred to implementation planning. | No language or framework is selected. |

## Requirement Traceability

| Requirement | Architecture coverage |
|---|---|
| FR-001, FR-021 | Search state and normalized partial matching |
| FR-002, FR-003, FR-022 | Category/brand selection and within-group OR |
| FR-004–FR-006, FR-023, FR-024, FR-037 | Price and availability filtering; cross-group AND |
| FR-007, FR-008 | Combined query execution and updated results |
| FR-009–FR-011, FR-030, FR-031 | Price/rating sorting and name tie-breaking |
| FR-012, FR-013, FR-036 | Individual clear and reset-all state transitions |
| FR-014, FR-029 | Distinct no-match state and exact message |
| FR-015, FR-027, FR-028, FR-038 | Price validation, blank-bound handling, exact message |
| FR-016, FR-032, FR-033 | Ten-item pagination, controls, disabled states, and page reset |
| FR-017–FR-020, FR-025, FR-026 | Required display fields and inclusive INR price behavior |
| FR-034 | Local sample data adapter fallback |
| FR-035, NFR-001 | Separate product data access from discovery logic |

## Open Implementation Decisions

No unresolved requirements questions remain. Implementation-level decisions still include:

1. Runtime, framework, UI library, and test framework.
2. Concrete local sample-data format and location.
3. Alphabetical collation details for product-name tie-breaking.
4. Whether current results remain visible while invalid price input is corrected.
5. Pagination behavior after a sort-only change.
6. Error presentation for a future database/API adapter.

These decisions do not alter the approved product behavior and should follow established
application conventions if such a baseline becomes available.

## Approval Record

| Revision | Story | Stage | Scope | Decision | Date |
|---|---|---|---|---|---|
| 1 | EPMCDMETST-81236 | Architecture | Initial `docs/architecture.md` | Approved by user in chat - historical only | 2026-12-19 |
| 2 | EPMCDMETST-81236 | Architecture | Revised architecture for clarified requirements | Approved by user in chat | 2026-12-19 |
