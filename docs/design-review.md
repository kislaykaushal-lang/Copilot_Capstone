# Design Review

## Status

- **Status:** Approved by explicit human decision on 2026-12-28.
- **Scope:** Approved requirements and architecture for Employee Leave Management System.
- **Source artifacts:** [requirements.md](./requirements.md), [architecture.md](./architecture.md)
- **Review date:** 2026-12-28
- **Jira:** Jira retrieval and board verification were excluded.

## Review Summary

The architecture is compact and traces to the PRD requirements. It covers the major components, transaction boundaries, authorization, audit, notification, reporting, and testing needs. Several implementation-level decisions remain underspecified and should be resolved by requirements clarifications or explicit implementation-task decisions without changing the approved architecture intent.

## Findings

| Severity | Finding | Requirement coverage | Risk | Recommendation |
| --- | --- | --- | --- | --- |
| High | Authentication token/session lifetime and account-lockout persistence are not defined. | FR-03, FR-04, US-03, NFR-02 | Implementations could choose incompatible session, lockout, or deactivation behavior. | Resolve authentication context lifetime and lockout storage/reset behavior before security implementation. |
| High | Request overlap and concurrent submissions need a database or locking invariant beyond optimistic locking. | FR-11, FR-13, NFR-03 | A simultaneous submission could reserve/approve an overlap or overdraw balance if validation and mutation are not protected together. | Implement overlap and balance reservation under one transaction using row/set locks or a database constraint where practical, plus concurrency tests. |
| High | The architecture does not specify compensation or outbox behavior for notification recording. | FR-14, US-12 | Notification failure behavior is recoverable only if failed records can be retried or logged in a durable way. | Record notifications transactionally or use a durable retry/log mechanism that cannot be silently lost. |
| Medium | Holiday and policy changes lack effective-date/version models. | FR-05, FR-06, FR-10, US-05, US-06 | Future validation can be ambiguous if historical requests or balances need stable policy versions. | Store policy/holiday effective state and ensure existing requests retain their validation snapshot or documented behavior. |
| Medium | Accrual scheduler cadence and failure/retry ownership are not specified. | FR-08, US-07 | Year-end and monthly runs could run twice or skip periods. | Add a period key and idempotent run record before implementation; confirm scheduling cadence and rerun responsibility. |
| Medium | Audit/search data model and redaction rules are underspecified. | FR-15, NFR-02, NFR-04, US-13 | Sensitive leave reasons or internal values may leak through audit search or logs. | Explicitly mask sensitive fields and validate all audit search authorization. |
| Medium | Reporting queries need explicit view/model reconciliation rules. | FR-16, US-14, NFR-05 | Reports could disagree with balance/request state or become slow as history grows. | Define read queries and reconciliation tests; add pagination and seeded performance tests. |
| Low | API error body and HTTP status mapping are not defined. | NFR-02, NFR-06 | Client behavior and tests may vary across components. | Establish one consistent error-envelope/code catalog during implementation planning. |
| Low | Seed data scope and deactivation/manager fallback are not detailed. | Assumptions, US-01, US-10 | Integration tests could rely on inconsistent seed identities or manager paths. | Include a minimal deterministic seed model and missing/inactive-manager scenarios. |

## Requirement Coverage Assessment

| Requirement area | Architecture coverage | Result |
| --- | --- | --- |
| Employee and reporting-line management | EmployeeService, DepartmentService, ReportingLine | Covered |
| Authentication and authorization | AuthService, SecurityFilter, authenticated context | Covered at a component level; mechanism details unresolved |
| Leave policy and holiday calendar | LeaveTypeService, HolidayService | Covered |
| Balance, accrual, carry-forward, adjustment | AccrualService, BalanceService, transaction strategy | Covered |
| Leave request lifecycle | LeaveRequestService, state model, balance formula | Covered |
| Notification, audit, reporting | NotificationService, AuditService, ReportService | Covered |
| Atomicity and concurrency | Transaction and locking strategy | Covered as direction, requiring implementation detail |
| Performance and scalability | Stateless design, pagination, report/query and test strategy | Partially covered; no concrete indexes/query plan |
| Security | Server-side role/ownership checks and validation | Covered at a component level |
| Maintainability and testing | Responsibility separation, H2, JUnit/Mockito, coverage | Covered |

## Open Questions

1. What authentication mechanism and session/access-context lifetime are required?
2. How are account lockout state and lock expiry persisted and reset?
3. What database isolation, lock scope, or uniqueness constraints protect overlap and balance reservation?
4. How are failed notification records retried or durably logged?
5. Which policy and holiday effective-date model is required?
6. What scheduler cadence and run history are required for monthly accrual and carry-forward?
7. What are the exact audit field redaction rules and report reconciliation formulas?

## Review Decision

- **Recommendation:** Approve the architecture with High findings recorded as implementation prerequisites.
- **Approval status:** Approved by explicit human decision on 2026-12-28.
- **Required before implementation:** Authentication/session decision, overlap/concurrency invariant, notification failure handling, and accrual idempotency details.

## Approval Record

- **Decision:** Approve design review
- **Decision date:** 2026-12-28
- **Scope:** Employee Leave Management System design review findings
- **Revisions:** None
