# Architecture

## Status

Draft - requirements approval and architecture approval required

## Context

This repository currently has no application source or technology manifest. The architecture
below is a recommended implementation boundary for the Jira story, not an approved system
stack. It minimizes new dependencies and keeps filter state isolated by tab.

## Recommended Stack

Pending approval:

- Python 3.13 for catalog/filter logic
- FastAPI for a small HTTP API
- Vanilla HTML, CSS, and JavaScript for the tab UI
- Pytest for unit and integration tests

This stack is consistent with the existing Python virtual environment but is not evidence
that a Python application was previously configured.

## Components

| Component | Responsibility |
|---|---|
| Non-Fiction tab view | Render tab controls and request matching books |
| Book Format filter view | Render four format options and selected state |
| Tab state controller | Keep Non-Fiction and Fiction filter state separate |
| Catalog service/API | Accept format selections and filter Non-Fiction catalog entries |
| Catalog format model | Normalize and expose supported format metadata |

## Interfaces

Recommended API shape:

```http
GET /api/books/non-fiction?format=hardcover&format=eBook
```

- `format` may repeat to represent one or more selected formats.
- An empty format query represents no format restriction.
- Unknown format values are rejected with a 400 response.
- No matching results return an empty list, not a server error.

Actual API shape requires approval and must follow repository/application conventions
when an application is eventually configured.

## Component Diagram

```mermaid
flowchart LR
    User[User] --> NFView[Non-Fiction Tab View]
    NFView --> Filter[Book Format Filter]
    Filter --> Controller[Tab State Controller]
    Controller --> CatalogAPI[Catalog API]
    CatalogAPI --> Catalog[(Book Catalog)]
    CatalogAPI --> NFView
    FictionView[Fiction Tab View] --> FictionState[Fiction Filter State]
```

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Filter
    participant Controller
    participant API
    participant Catalog
    User->>Filter: Select formats
    Filter->>Controller: Update Non-Fiction selection
    Controller->>API: Request Non-Fiction books with formats
    API->>Catalog: Filter genre=Non-Fiction and format IN selections
    Catalog-->>API: Matching books
    API-->>Controller: Book list
    Controller-->>Filter: Render matching books
```

## State and Data

- Filter state belongs to the Non-Fiction tab controller.
- Fiction filter state is not shared with the Non-Fiction controller.
- Selected formats are local UI state and are included in the catalog request.
- Catalog format is existing metadata and must not be invented.

## Error Handling

- No matching books: return an empty list and render the existing empty state.
- Invalid format: return a validation response without changing existing state.
- Catalog failure: surface an explicit error and do not silently return stale results.
- Missing format metadata: treat the entry as not matching format filters unless catalog
  rules define otherwise.

## Security and Privacy

- Validate format values against an allowlist.
- Do not log catalog or user state unnecessarily.
- Prevent SQL injection if the catalog query uses parameterized queries.
- Do not store secrets in source or configuration samples.

## Testing Strategy

- Unit test format allowlist, single/multiple format matching, and clear-filter behavior.
- Integration test Non-Fiction API filtering.
- UI test open Non-Fiction, select formats, clear filters, and verify tab isolation.
- Test missing format, unknown format, no matches, and catalog failure.

## Requirements Traceability

| Requirement | Architecture element |
|---|---|
| FR-001, FR-002 | Non-Fiction tab and Book Format filter |
| FR-003, FR-004 | Filter state, API, and catalog filtering |
| FR-005 | Clear-selection state transition |
| FR-006 | Separate tab state controllers |
| FR-007 | Tab-scoped filter view |

## Decisions and Alternatives

| Decision | Alternative | Status |
|---|---|---|
| Tab-scoped filter state | Global filter state | Recommended |
| Server-side catalog filtering | UI-only filtering | Recommended for consistency |
| FastAPI + Python | Node or framework already absent | Pending approval |
| Vanilla UI | Existing framework absent | Pending approval |

