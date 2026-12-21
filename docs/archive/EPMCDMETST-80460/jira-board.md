# Jira Board Configuration

## Authorized Scope

| Setting | Value |
|---|---|
| Board name | `EPAM-CAPSTONE-PJ-KK` |
| Board ID | `422507` |
| Board type | Kanban |
| Project key | `EPMCDMETST` |
| Project name | `EPM-CDME-TEST` |

## Verified Mapping

The board was resolved successfully by board name. Board issue retrieval returned Jira
tickets with project key `EPMCDMETST`, including `EPMCDMETST-81234` and the existing
ticket `EPMCDMETST-80460`.

## Discovery

Use the board issue list or board-filtered JQL for all ticket discovery.

Example verification concept:

```text
Board ID: 422507
Project scope: EPMCDMETST
```

Do not assume that every issue in `EPMCDMETST` belongs to the board. Confirm through the
board issue list or board JQL result.

## Creation

Create tickets only after:

1. Explicit user approval
2. Board/project display confirmation
3. Issue type and summary confirmation
4. Creation in project `EPMCDMETST`
5. Verification that the created issue appears on board `422507`

No ticket creation is allowed outside this board scope.
