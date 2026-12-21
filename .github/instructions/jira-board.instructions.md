# Jira Board Boundary

## Authorized Board

- Board name: `EPAM-CAPSTONE-PJ-KK`
- Board ID: `422507`
- Board type: Kanban
- Authorized project key: `EPMCDMETST`
- Authorized project name: `EPM-CDME-TEST`

## Discovery Rule

When a ticket key is supplied:

1. Use the board issue list or board-filtered JQL to confirm membership.
2. Confirm the issue project key is `EPMCDMETST`.
3. If membership cannot be confirmed, stop and ask for approval rather than guessing.
4. Do not inspect or analyze tickets outside the board.

## Search Rule

All Jira searches must include the board constraint or be performed through board
`422507`, plus project `EPMCDMETST`.

## Creation Rule

Before creating an issue:

1. Identify the intended issue type and summary.
2. Show board `EPAM-CAPSTONE-PJ-KK`, project `EPMCDMETST`, issue type, and summary.
3. Wait for explicit approval.
4. Create the issue only in `EPMCDMETST`.
5. Verify the new issue appears on board `422507`.
6. Stop if Jira reports a project or board mismatch.

## Prohibited Actions

- Creating tickets in another project
- Searching or modifying tickets outside board `422507`
- Bypassing board membership to use a project key alone
- Assuming that an issue key belongs to the board
