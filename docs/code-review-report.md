# Code Review Report

## Status

- **Scope:** T-01 and T-02 Java implementation (`pom.xml`, `src/main/**`, `src/test/**`)
- **Reviewer:** `code-review-agent`, independent of the implementer, on 2026-12-29
- **Method:** Static review; the findings were not reproduced by running the code
- **Result:** No High findings; 4 Medium and 6 Low
- **Approval:** On 2026-12-29 Kislay Kaushal first chose "Accept as is and approve". After
  verification reproduced M1, they requested fixes for M1 and M3. The other findings remain
  accepted.
- **Re-review:** `code-review-agent` found no defects in the M1 and M3 fixes (static review).

Paths are under `src/main/java/com/epam/elms/common/` unless shown otherwise.

## Findings

| ID | Severity | Where | Failure scenario | Recommendation | Status |
| --- | --- | --- | --- | --- | --- |
| M1 | Medium | `error/ProblemDetailErrorController.java`, `security/SecurityConfiguration.java` | `GET //` makes `URI.create` throw, so an anonymous request is likely to get 500 and can flood the error log. | Build `instance` in one safe helper; test `//` on an embedded server. | Fixed |
| M2 | Medium | `error/GlobalExceptionHandler.java` | Every data integrity failure returns 409, hiding server bugs such as not-null violations. | Map only unique and intended foreign-key violations to 409; test with real H2 violations. | Open |
| M3 | Medium | `security/SecurityConfiguration.java` | Method security is enabled only in a test, so a later `@PreAuthorize` would be ignored in production. | Add `@EnableMethodSecurity` to production configuration. | Fixed |
| M4 | Medium | `src/test/resources/application.yml` | The test file replaces the shipped `application.yml`, which is therefore never tested. | Use test-only overrides and assert the datasource URL and time zone. | Open |
| L1 | Low | `error/GlobalExceptionHandler.java` | Missing default messages can cause a null pointer; return-value violations become 400; list indexes are lost. | Add a fallback message, return 500 for return values, keep indexes. | Open |
| L2 | Low | `logging/RedactingMessageConverter.java`, `logging/LogRedactor.java` | Logged line breaks can forge entries; long input can slow redaction; some labels are not masked. | Escape line breaks, cap length, bound the pattern. | Open |
| L3 | Low | `logging/LogRedactor.java` | Masking `Reason:` hides Spring Boot startup diagnostics. | Limit free-text masking to application loggers. | Open |
| L4 | Low | `SecurityIntegrationTest.java` | No test fails if stateless sessions are removed. | Send an authenticated session and expect 401. | Open |
| L5 | Low | `pom.xml` | The Maven and Java versions are not pinned. | Add the Maven wrapper and enforcer rules. | Open |
| L6 | Low | `docs/impl-plan.md` | T-02 lists validation groups/helpers, but none exist. | Add them when needed and record the deferral. | Open |

## Checked With No Defect Found

- Permitting `ERROR` dispatches does not expose `/error` to direct unauthenticated requests.
- Disabling CSRF is sound while no browser-attached credentials are accepted; revisit in T-04.
- Clock and time-zone wiring are correct, with no shared mutable state in production code.
- All approved status codes are in the error catalog.

## Verdict

Acceptable as a foundation with no blocker. Fix M1–M4 before T-03 builds on this code.
