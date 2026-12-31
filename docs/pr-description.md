# ELMS foundation (T-01, T-02) and Confluence-driven SDLC workflow

## Summary

Adds the first two tasks of the Employee Leave Management System and reworks the SDLC
workflow to take requirements from a Confluence page, keep an audit log, and handle errors.
Requirements come from Confluence page 3046132857, version 2.

## Changes

### Application (Java 21, Spring Boot 4.1.4)

- T-01: Maven, JPA, H2, and validation baseline with no default security user.
- T-02: injectable clock, Problem Details errors with error codes, deny-by-default stateless
  security, log redaction, and the web starter.
- Review findings M1 (`GET //` returned 500) and M3 (method security only in tests) fixed.

### Workflow framework

- One audit log (`.github/sdlc/state.json`) with a readable report
  (`docs/audit-report.md`), resume point, gated agent dispatch, and execution context.
- `error_handling/`: three retries for transient errors, permission-required stop for
  access errors.
- `kb_confluence` MCP connection that reads credentials from an untracked `.env`.
- Removed Jira integration and rules, the review agent, hook notes, the duplicate skill set,
  prompt files (now numbered skills), the history store, and committed Python caches.

## Test Evidence

| Command | Result |
| --- | --- |
| `mvn -B clean verify` | 109 tests, 0 failures, 0 errors; 96.67% line coverage |
| `python -m pytest` | 49 passed |
| Packaged jar probes | `GET /` 401; `GET //` 400 |
| `mcp-atlassian --check` | Connected to the configured Confluence |

## Known Limitations

- Accepted review findings remain open: M2 (every data integrity error returns 409), M4 (the
  shipped `application.yml` is untested), and L1-L6. See `docs/code-review-report.md`.
- No login or authentication mechanism yet (T-04). Tasks T-03 to T-15 are not implemented.
- The Python workflow changes and the cleanup were tested but not independently reviewed.
  Code review and verification covered the Java application only.
- The design review was not independent of the architecture author.
- Early audit entries were backfilled from the chat record and are marked as such.

## Reviewer Checklist

- [ ] The error format and status codes suit later APIs.
- [ ] Deny-by-default security with CSRF disabled is acceptable until T-04.
- [ ] Removing Jira integration and the listed files is intended.
- [ ] No credentials are in the diff.
