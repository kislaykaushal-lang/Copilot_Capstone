---
name: 01-requirements
description: Read a Confluence requirement page and create a testable requirements artifact
disable-model-invocation: true
---
1. Before retrieving requirements or editing documents, complete the **Branch-First
   Checkpoint** in `.github/copilot-instructions.md`. Create/switch to
   `feature/<WORK-ITEM>` from the verified base, or resume the verified existing
   branch. Confirm the active branch and base. Stop on failure or conflicting
   uncommitted work; do not proceed on the base branch.
2. Use the Confluence page as the source of truth. Retrieve the supplied page with the
   `kb_confluence` MCP server, plus relevant child pages, comments, and attachments.
3. Record the page ID and version in `docs/requirements.md`.
4. Clearly separate original page content from interpretation.
5. Create requirement IDs in `docs/requirements.md`.
6. Define functional requirements, non-functional requirements, preconditions,
   scenarios, assumptions, dependencies, out-of-scope items, and open questions.
7. Derive acceptance criteria only from page content or explicitly approved clarifications.
8. Trace every acceptance criterion to a scenario and later implementation/test ID.
9. Ask clarification questions before resolving ambiguous requirements.
10. Do not modify source code or Confluence.
11. Wait for explicit approval before architecture work.

