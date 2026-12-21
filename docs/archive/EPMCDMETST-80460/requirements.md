# Requirements

## Status

Draft - human approval required

## Source of Truth

- Jira issue: [EPMCDMETST-80460](https://jiraeu.epam.com/browse/EPMCDMETST-80460)
- Summary: **Add Book Format Filter to Non-Fiction Books Tab**
- Type: Story
- Jira status: Open
- Priority: Low
- Retrieved fields: summary, description, acceptance criteria, status, reporter, dates

The following requirements are derived directly from the Jira description. No Jira comments,
linked issues, or external Confluence documents were present in the retrieved result.

## Original Jira Acceptance Criteria

1. The Non-Fiction tab displays a "Book Format" filter with hardcover, paperback, eBook,
   and audiobook options.
2. Selecting one or more formats updates the book list to show only matching
   Non-Fiction books.
3. Clearing all format selections restores the full Non-Fiction book list.
4. The filter works independently of other tabs; Fiction tab filters are unaffected.
5. The filter options are visible and functional only within the Non-Fiction tab.

## Functional Requirements

| ID | Requirement | Jira basis |
|---|---|---|
| FR-001 | The Non-Fiction tab must display a Book Format filter. | Acceptance criterion 1 |
| FR-002 | The filter must expose hardcover, paperback, eBook, and audiobook options. | Acceptance criterion 1 |
| FR-003 | Users may select one or more format options. | General description and scenario |
| FR-004 | Selecting formats must update the visible Non-Fiction book list to matching format metadata. | Acceptance criterion 2 |
| FR-005 | Clearing all format selections must restore the complete Non-Fiction list. | Acceptance criterion 3 |
| FR-006 | Format filter state must remain independent from other tab filters. | Acceptance criterion 4 |
| FR-007 | Format filter controls must be visible and functional only within the Non-Fiction tab. | Acceptance criterion 5 |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-001 | Filtering should update the displayed result set consistently without stale or mixed results. |
| NFR-002 | The UI and filter logic should be accessible and maintainable using repository conventions. |
| NFR-003 | Secrets and sensitive catalog data must not be exposed in code or logs. |

## Scope

### In Scope

- Non-Fiction tab filter controls
- Matching of catalog format metadata
- Filter result updates
- Clear-filter behavior
- Independent tab filter state

### Out of Scope

- New catalog fields beyond existing format metadata
- Fiction tab behavior except isolation from the Non-Fiction filter
- New search, sorting, pagination, or purchase behavior not described by Jira
- Replacing or redesigning unrelated Non-Fiction UI

## Preconditions

- The Non-Fiction tab is accessible.
- The catalog contains Non-Fiction entries with format metadata.
- Format metadata values correspond to hardcover, paperback, eBook, and audiobook.

## Scenarios

| ID | Scenario | Acceptance criteria |
|---|---|---|
| SC-001 | Open the Non-Fiction tab; the Book Format filter shows the four options. | AC-001 |
| SC-002 | Select Hardcover and eBook; only matching Non-Fiction books remain visible. | AC-002 |
| SC-003 | Clear all selected formats; all eligible Non-Fiction books become visible. | AC-003 |
| SC-004 | Configure Fiction tab filters, switch tabs or apply Non-Fiction filters, and verify filters do not leak across tabs. | AC-004 |
| SC-005 | Open Fiction or another tab; Book Format controls for Non-Fiction are not available there. | AC-005 |

## Traceability

| Acceptance criterion | Requirement | Verification scenario |
|---|---|---|
| AC-001 | FR-001, FR-002 | SC-001 |
| AC-002 | FR-003, FR-004 | SC-002 |
| AC-003 | FR-005 | SC-003 |
| AC-004 | FR-006 | SC-004 |
| AC-005 | FR-007 | SC-005 |

## Assumptions

- "Clear all format selections" means an empty selection set represents no format restriction.
- Selecting multiple formats uses OR semantics within formats.
- The existing catalog format field is usable by the filtering implementation.
- Jira format labels should be displayed with the exact content described.

## Open Questions

1. What should happen if no books match a selected format combination: an empty state,
   existing empty state, or an existing search message?
2. Does "selecting one or more formats" use OR or AND semantics?
3. Are format metadata values case-sensitive or normalized?
4. Should clearing one option differ from clearing all options?
5. Is a Fiction filter currently used, and where is tab state owned?

