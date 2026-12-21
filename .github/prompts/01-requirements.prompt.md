---
description: Retrieve Jira requirements and create a testable requirements artifact
---
1. Use Jira as the source of truth. Retrieve the supplied Jira issue, including summary,
   description, acceptance criteria, comments, linked issues, dependencies, and relevant
   attachments or Confluence references.
2. Before retrieval, verify the issue is eligible for board `EPAM-CAPSTONE-PJ-KK`
   (board ID `422507`) in project `EPMCDMETST`.
   - Discovery must use the board issue-list or board-filtered JQL.
   - Never retrieve or analyze an issue outside this board or project.
2. Clearly separate original Jira content from interpretation.
3. Create requirement IDs in `docs/requirements.md`.
4. Define functional requirements, non-functional requirements, preconditions,
   scenarios, assumptions, dependencies, out-of-scope items, and open questions.
5. Derive acceptance criteria only from Jira content or explicitly approved clarifications.
6. Trace every acceptance criterion to a scenario and later implementation/test ID.
7. Ask clarification questions before resolving ambiguous requirements.
8. Do not modify source code or Jira.
9. Wait for explicit approval before architecture work.

