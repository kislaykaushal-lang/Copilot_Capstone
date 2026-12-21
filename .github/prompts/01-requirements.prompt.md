---
description: Retrieve Jira requirements and create a testable requirements artifact
---
1. Before retrieving requirements or editing documents, complete the **Branch-First
   Checkpoint** in `.github/copilot-instructions.md`. Create/switch to
   `feature/<JIRA-STORY-KEY>` from the verified base, or resume the verified existing
   ticket branch. Confirm the active branch and base. Stop on failure or conflicting
   uncommitted work; do not proceed on the base branch.
2. Before Jira retrieval, verify the issue is eligible for board `EPAM-CAPSTONE-PJ-KK`
   (board ID `422507`) in project `EPMCDMETST`.
   - Discovery must use the board issue-list or board-filtered JQL.
   - Never retrieve or analyze an issue outside this board or project.
3. Use Jira as the source of truth. Retrieve the supplied Jira issue, including summary,
   description, acceptance criteria, comments, linked issues, dependencies, and relevant
   attachments or Confluence references within the authorized scope.
4. Clearly separate original Jira content from interpretation.
5. Create requirement IDs in `docs/requirements.md`.
6. Define functional requirements, non-functional requirements, preconditions,
   scenarios, assumptions, dependencies, out-of-scope items, and open questions.
7. Derive acceptance criteria only from Jira content or explicitly approved clarifications.
8. Trace every acceptance criterion to a scenario and later implementation/test ID.
9. Ask clarification questions before resolving ambiguous requirements.
10. Do not modify source code or Jira.
11. Wait for explicit approval before architecture work.

