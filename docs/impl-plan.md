# Implementation Plan

## Document Status

- **Scope:** Employee Leave Management System backend and QA
- **Requirements:** `docs/requirements.md` (approved 2026-12-28)
- **Architecture:** `docs/architecture.md` (approved 2026-12-28)
- **Design review:** `docs/design-review.md` (approved 2026-12-28)
- **Jira:** Explicitly excluded; no Jira lookup or ticket operations are part of this plan
- **Overall approval:** **Approved by explicit human decision on 2026-12-28**
- **Implementation status:** Only T-01 and T-02 are approved; T-03 and later tasks are not approved

This plan is dependency-ordered and must not trigger implementation until the plan and
one selected task are explicitly approved by a human.

## Approval Record

- **Decision:** Approve implementation plan
- **Decision date:** 2026-12-28
- **Scope:** Employee Leave Management System implementation plan
- **Revisions:** None

## Implementation Principles

1. Implement one task in one focused branch session.
2. Start from the repository baseline and preserve existing framework prompt/skill changes.
3. Do not edit source code or mark a task approved until the task itself is approved.
4. Use Spring Boot conventions and a small package layout:
   `com.epam.elms.employee`, `department`, `auth`, `leavepolicy`, `holiday`,
   `balance`, `leave`, `notification`, `audit`, `report`, and `common`.
5. Add unit tests with JUnit 5/Mockito and integration tests with Spring/H2.
6. Use `BigDecimal`, a fixed injectable clock, optimistic locking, transaction boundaries,
   and one consistent error-envelope/catalog.
7. Resolve blocked prerequisites through explicit requirements decisions; do not silently
   invent authentication, scheduling, recipient, or effective-date behavior.

## Proposed Dependency Graph

```text
T-01 Maven + Spring baseline
  -> T-02 shared configuration, clock, errors, security foundation
       -> T-03 employees, departments, reporting lines
       -> T-04 authentication, lockout, RBAC
       -> T-05 leave types, policies, and holidays
            -> T-06 balances, proration, accrual, carry-forward
                 -> T-07 leave submission and reservation
                      -> T-08 approval, rejection, and cancellation
                           -> T-10 notifications
       -> T-09 audit trail
  -> T-11 reporting
  -> T-12 seed data and startup behavior
  -> T-13 deterministic integration/concurrency suite
  -> T-14 performance and coverage validation
  -> T-15 documentation and release readiness
```

T-02 is also the dependency for T-09. T-11 depends on T-03, T-05, T-06, and T-08.
T-13 is cross-cutting and verifies the integration seams introduced by earlier tasks.

## Prerequisites and Blockers

The following design-review findings must be resolved before their dependent tasks:

- **Authentication prerequisite:** mechanism, access-context lifetime, lockout state/reset,
  and expired-access meaning before T-04.
- **Concurrency prerequisite:** overlap uniqueness or lock scope and isolation behavior
  before T-07 starts.
- **Notification prerequisite:** notification recipient rules and durable failure handling
  before T-10 starts.
- **Effective-state prerequisite:** policy and holiday effective-date behavior before T-05
  and T-07.
- **Scheduler prerequisite:** monthly/year-end cadence and rerun ownership before T-06
  scheduler behavior.
- **API prerequisite:** HTTP status mapping and error-envelope fields before controllers
  are finalized.
- **Seed prerequisite:** a minimal deterministic seed model and complete seed scope before
  T-12.

Until these are clarified, dependent tasks are **Blocked** and should not be approved for
implementation. These are implementation prerequisites, not permission to expand or change
the approved architecture.

## Task List

### T-01 - Maven and Spring Boot Baseline

- **Purpose:** Create the smallest reproducible Spring Boot/JPA/H2/Maven baseline.
- **Approval status:** Approved by explicit human decision on 2026-12-28
- **Implementation status:** Implemented on 2026-12-29 (`mvn -q test` passed; `mvn clean verify`
  ran 2 tests with 0 failures, errors, or skips)
- **Blocked status:** No
- **Requirement IDs:** NFR-06
- **Acceptance criteria:** AC is traceable to build reproducibility and test discovery.
- **Affected files (proposed):**
  - `pom.xml`
  - `src/main/java/com/epam/elms/ElmsApplication.java`
  - `src/main/resources/application.yml`
  - `src/test/resources/application.yml`
- **Dependencies:** None
- **Implementation steps:**
  1. Add Spring Boot, Spring Data JPA, validation, security, H2, Maven Surefire, and
     coverage tooling.
  2. Add the application entry point and externalized H2/application configuration.
  3. Add a smoke context test and verify test discovery.
- **Unit tests:** Spring context/smoke test.
- **Integration tests:** H2 application-context test.
- **Validation:** `mvn -q test`
- **Stop/rollback:** Stop if Maven dependencies or application startup cannot be reproduced
  from a clean checkout. Remove only files introduced for this task.
- **Risks:** Dependency versions or duplicate framework configuration could destabilize later
  tasks.

### T-02 - Shared Clock, Errors, Validation, and Security Foundation

- **Purpose:** Establish cross-cutting infrastructure used by every feature task.
- **Approval status:** Approved by Kislay Kaushal on 2026-12-29
- **Implementation status:** Implemented on 2026-12-29 (`mvn -B clean test` ran 108 tests with
  0 failures, errors, or skips); reviewed and verified on 2026-12-29 with reservations
  (see `docs/code-review-report.md` and `docs/verification-report.md`)
- **Blocked status:** No - error format decided at approval (Spring Problem Details, RFC 9457,
  plus error code)
- **Requirement IDs:** NFR-02, NFR-03, NFR-06
- **Acceptance criteria:** Consistent validation/error behavior and injectable time support.
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/common/**`
  - `src/main/resources/application.yml`
  - `src/main/resources/logback-spring.xml`
  - `src/test/java/com/epam/elms/common/**`
- **Dependencies:** T-01
- **Implementation steps:**
  1. Add a bean-based injectable `Clock`.
  2. Add validation groups/helpers, a consistent error envelope, error codes, and global
     exception handling.
  3. Add security configuration, active authenticated-context abstraction, and log redaction
     rules.
  4. Prevent credential or leave-reason leakage from application logs.
- **Unit tests:** Error mapping, validation, clock, and security-context behavior.
- **Integration tests:** H2/Spring Security denied-operation and generic authentication
  failure behavior.
- **Validation:** `mvn -q -Dtest='common.**,*Error*,*Security*' test`
- **Stop/rollback:** Stop on insecure logging, sensitive data in errors, or missing
  authenticated-context behavior.
- **Risks:** A poorly defined error catalog or session lifecycle creates incompatible APIs.

### T-03 - Employee, Department, and Reporting-Line Management

- **Purpose:** Implement organization entities, lifecycle operations, uniqueness, and cycle-safe
  reporting relationships.
- **Approval status:** Unapproved
- **Blocked status:** No
- **Requirement IDs:** FR-01, FR-02, FR-04, FR-15
- **Acceptance criteria:** AC-01 to AC-08
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/employee/**`
  - `src/main/java/com/epam/elms/department/**`
  - `src/main/java/com/epam/elms/reporting/**`
  - `src/main/resources/application.yml`
  - `src/test/java/com/epam/elms/employee/**`
  - `src/test/java/com/epam/elms/department/**`
- **Dependencies:** T-02
- **Implementation steps:**
  1. Add entities/repositories for departments, employees, and reporting lines.
  2. Enforce unique employee code/email and unique department name.
  3. Prevent self-reporting and direct/indirect cycles.
  4. Implement soft deactivation and HR-only organization mutations.
  5. On deactivation/reassignment, prepare leave-request routing changes for the leave task.
- **Unit tests:** Unique input checks, self/cycle checks, deactivation, reassignment, and role
  authorization.
- **Integration tests:** Employee/department persistence, active department deactivation,
  reassignment routing, and no-save behavior on duplicates.
- **Validation:** `mvn -q -Dtest='*Employee*,*Department*,*Reporting*' test`
- **Stop/rollback:** Stop on physical deletion, accepted cycle, duplicate save, or mutation
  without role authorization.
- **Risks:** Reporting-line cycle checks can become nondeterministic under concurrent updates.

### T-04 - Authentication, Account Lockout, and Role Enforcement

- **Purpose:** Implement active-user authentication and role/ownership authorization.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - authentication mechanism, lifetime, lockout state/reset, and
  expired-access behavior are unresolved
- **Requirement IDs:** FR-03, FR-04, NFR-02
- **Acceptance criteria:** AC-09 to AC-16
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/auth/**`
  - `src/main/java/com/epam/elms/common/security/**`
  - `src/main/resources/application.yml`
  - `src/test/java/com/epam/elms/auth/**`
  - `src/test/java/com/epam/elms/common/security/**`
- **Dependencies:** T-02, T-03
- **Implementation steps:**
  1. Add credential persistence with salted secure password hashes.
  2. Implement login success/failure, generic invalid-credential responses, active/locked/
     expired checks, and five-failure/15-minute lockout.
  3. Add authenticated actor context and role/ownership authorization checks.
  4. Add unit and integration coverage for denied operations and deactivated users.
- **Unit tests:** Hash verification, generic failure, lockout, expiry, and role/ownership rules.
- **Integration tests:** Login flow, 5-failure lock, denied operations, and no data mutation.
- **Validation:** `mvn -q -Dtest='*Auth*,*Security*' test`
- **Stop/rollback:** Stop on plain-text passwords, log exposure, data mutation after denial,
  or implementation of an invented session policy.
- **Risks:** Incorrect lockout persistence or context lifetime can conflict with requirements.

### T-05 - Leave Types, Policies, Holiday Calendar

- **Purpose:** Configure leave policies and chargeable-day calendar state.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - effective-date/version model and complete seed scope need a
  decision
- **Requirement IDs:** FR-05, FR-06
- **Acceptance criteria:** AC-17 to AC-23
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/leavepolicy/**`
  - `src/main/java/com/epam/elms/holiday/**`
  - `src/main/resources/application.yml`
  - `src/test/java/com/epam/elms/leavepolicy/**`
  - `src/test/java/com/epam/elms/holiday/**`
- **Dependencies:** T-02, T-04
- **Implementation steps:**
  1. Add leave type and policy entities/repositories.
  2. Validate non-negative limits and carry-forward not greater than entitlement.
  3. Add holiday uniqueness and past-holiday immutability.
  4. Preserve a policy snapshot or documented effective behavior for existing requests.
  5. Add inactive leave-type behavior without deleting history.
- **Unit tests:** Numeric limits, carry-forward, uniqueness, weekends, holidays, and policy
  boundaries.
- **Integration tests:** Configuration persistence, past-holiday prevention, inactive type,
  and leave validation snapshot behavior.
- **Validation:** `mvn -q -Dtest='*LeaveType*,*Policy*,*Holiday*' test`
- **Stop/rollback:** Stop if policy changes mutate existing balances/requests or past holidays
  can be changed/deleted.
- **Risks:** Ambiguous effective dates could cause historical requests to be reinterpreted.

### T-06 - Balance Formula, Accrual, Carry-Forward, and Adjustment

- **Purpose:** Implement exact decimal balances and idempotent allocation rules.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - scheduling cadence and rerun responsibility are unresolved
- **Requirement IDs:** FR-07, FR-08, FR-09, NFR-03
- **Acceptance criteria:** AC-24 to AC-31
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/balance/**`
  - `src/main/java/com/epam/elms/accrual/**`
  - `src/main/java/com/epam/elms/common/clock/**`
  - `src/main/resources/application.yml`
  - `src/test/java/com/epam/elms/balance/**`
  - `src/test/java/com/epam/elms/accrual/**`
- **Dependencies:** T-03, T-05
- **Implementation steps:**
  1. Add balance entity keyed by employee, leave type, and year with locking.
  2. Implement `BigDecimal` formula and half-up two-place rounding.
  3. Implement joining-date proration and monthly accrual with full-year reconciliation.
  4. Implement carry-forward/lapse and stable run-period identifiers.
  5. Implement HR-only adjusted-balance operations with mandatory reason.
- **Unit tests:** Formula, proration, monthly accrual, carry-forward, round-half-up, inactive
  employee, adjustment, and rerun boundaries.
- **Integration tests:** Concurrent adjustments/reservations, idempotent run periods, and
  transaction rollback.
- **Validation:** `mvn -q -Dtest='*Balance*,*Accrual*,*Carry*' test`
- **Stop/rollback:** Stop on negative available balance, duplicate period credit, floating
  arithmetic, or un-audited adjustment.
- **Risks:** Scheduler timing, locking, and rounding can produce subtle balance inconsistencies.

### T-07 - Leave Submission and Balance Reservation

- **Purpose:** Validate leave requests and reserve balance atomically.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - overlap invariant and database lock scope are unresolved
- **Requirement IDs:** FR-10, FR-11, FR-13
- **Acceptance criteria:** AC-32 to AC-34
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/leave/**`
  - `src/main/java/com/epam/elms/leave/LeaveRequestController.java`
  - `src/test/java/com/epam/elms/leave/**`
- **Dependencies:** T-05, T-06
- **Implementation steps:**
  1. Add leave request entity/repository and PENDING lifecycle fields.
  2. Reject cross-year requests, invalid dates, joining-date violations, overlap, zero
     chargeable days, insufficient balance, and policy violations.
  3. Calculate chargeable days excluding weekends and holidays.
  4. Reserve pending balance and write the audit record in one transaction.
  5. Add a database invariant/lock strategy selected for the resolved overlap decision.
- **Unit tests:** All FR-11 violations, date boundaries, cross-year split, weekends, holidays,
  and joining date.
- **Integration tests:** Atomic reserve/rollback, concurrent submissions, overlap races,
  and insufficient-balance races.
- **Validation:** `mvn -q -Dtest='*LeaveRequest*,*LeaveSubmission*' test`
- **Stop/rollback:** Stop on balance overdraw, unaccounted overlap, or partial request/balance
  persistence.
- **Risks:** Concurrent submissions can bypass validation without a set-level invariant.

### T-08 - Approve, Reject, and Cancel Leave

- **Purpose:** Complete the leave state machine and route decisions to an eligible approver.
- **Approval status:** Unapproved
- **Blocked status:** No, if T-04 and T-07 resolution decisions are complete
- **Requirement IDs:** FR-12, FR-13
- **Acceptance criteria:** AC-35 to AC-42
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/leave/**`
  - `src/main/java/com/epam/elms/leave/LeaveDecisionService.java`
  - `src/test/java/com/epam/elms/leave/**`
- **Dependencies:** T-04, T-07
- **Implementation steps:**
  1. Implement PENDING decision and approved cancellation transitions.
  2. Prevent self-approval, inactive approvers, repeated decisions, and decisions on final
     states.
  3. Move reserved-to-used on approval and restore pending/used on rejection/cancellation.
  4. Require rejection comments and record approver and decision time.
  5. Route reassigned requests to the new active direct manager or HR fallback.
- **Unit tests:** State transitions, self-approval, approver scope, cancellation boundary, and
  comment requirements.
- **Integration tests:** Concurrent decisions, approval reservation conversion, release
  behavior, reassignment fallback, and transaction rollback.
- **Validation:** `mvn -q -Dtest='*LeaveDecision*,*LeaveCancellation*,*LeaveRequest*' test`
- **Stop/rollback:** Stop on duplicate decisions, negative balances, missing approver records,
  or state changes outside the approved transition table.
- **Risks:** Concurrent status updates and missing/inactive-manager routing are security-sensitive.

### T-09 - Immutable Audit Trail

- **Purpose:** Persist transaction-bound, append-only audit entries for business mutations.
- **Approval status:** Unapproved
- **Blocked status:** Redaction/search rules remain a design-review prerequisite
- **Requirement IDs:** FR-15, NFR-04
- **Acceptance criteria:** AC-46 to AC-48
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/audit/**`
  - `src/main/java/com/epam/elms/common/**`
  - `src/test/java/com/epam/elms/audit/**`
- **Dependencies:** T-02 and each earlier mutating task as it is integrated
- **Implementation steps:**
  1. Add append-only audit entity/repository and audit service.
  2. Record actor, timestamp, action, record identity, old value, and new value.
  3. Keep sensitive fields redacted and expose no update/delete application operations.
  4. Integrate audit writes into employee, department, policy, holiday, balance, and request
     transactions.
- **Unit tests:** Payload shape, masking, authorization, and append-only behavior.
- **Integration tests:** Audit-write rollback, pagination/search authorization, and immutable
  persistence behavior.
- **Validation:** `mvn -q -Dtest='*Audit*' test`
- **Stop/rollback:** Stop on audit write failure without business rollback or exposed raw
  sensitive values.
- **Risks:** Audit payload size, redaction mistakes, or missing integration points can undermine
  NFR-04.

### T-10 - Notification Records

- **Purpose:** Record submission, decision, and cancellation notifications durably.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - recipient rules and failure/retry handling are unresolved
- **Requirement IDs:** FR-14
- **Acceptance criteria:** AC-43 to AC-45
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/notification/**`
  - `src/test/java/com/epam/elms/notification/**`
- **Dependencies:** T-04, T-08
- **Implementation steps:**
  1. Add notification entity/repository and read/mark-read operations.
  2. Apply the resolved recipient rules for submission, decision, reassignment, and
     cancellation.
  3. Implement transactional append or durable retry/log behavior for recording failure.
  4. Ensure notification failure does not roll back the leave action.
- **Unit tests:** Recipient selection, mark-read ownership, and failure behavior.
- **Integration tests:** One record per recipient, ownership isolation, and action success
  when notification recording fails.
- **Validation:** `mvn -q -Dtest='*Notification*' test`
- **Stop/rollback:** Stop on silent notification loss, cross-user notification access, or
  leave-action rollback caused by notification failure.
- **Risks:** External delivery is out of scope; only durable in-system records are allowed.

### T-11 - Leave History, Balance, and Team Absence Reports

- **Purpose:** Provide paginated, authorized reports reconciled to source state.
- **Approval status:** Unapproved
- **Blocked status:** No, but reconciliation formulas and indexes should be confirmed before
  implementation
- **Requirement IDs:** FR-16, NFR-01, NFR-05
- **Acceptance criteria:** AC-49 to AC-51
- **Affected files (proposed):**
  - `src/main/java/com/epam/elms/report/**`
  - `src/main/java/com/epam/elms/report/ReportController.java`
  - `src/test/java/com/epam/elms/report/**`
- **Dependencies:** T-03, T-05, T-06, T-08
- **Implementation steps:**
  1. Add paginated leave history, balance summary, and team absence queries.
  2. Support combined employee, department, type, status, and date-range filters.
  3. Enforce employee, manager-direct-report, and HR scopes.
  4. Add query indexes and reconciliation assertions.
- **Unit tests:** Filter combinations, scope, empty results, page size, and reconciliation.
- **Integration tests:** Paginated reports against seeded data and combined filter correctness.
- **Validation:** `mvn -q -Dtest='*Report*' test`
- **Stop/rollback:** Stop on cross-scope data, page size above 100, mismatch to balances/
  requests, or unbounded query behavior.
- **Risks:** Naive joins and missing indexes may miss NFR-01 and NFR-05.

### T-12 - Deterministic Seed Data and Startup Configuration

- **Purpose:** Provide reproducible H2 startup data and externalized seed configuration.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - seed scope and default identity/holiday calendar are unresolved
- **Requirement IDs:** Assumptions, FR-03, FR-05, FR-06
- **Acceptance criteria:** US-01 to US-14 can execute against deterministic identities.
- **Affected files (proposed):**
  - `src/main/resources/application.yml`
  - `src/main/resources/db/**`
  - `src/main/resources/seed/**`
  - `src/main/java/com/epam/elms/common/seed/**`
  - `src/test/resources/**`
- **Dependencies:** T-03, T-04, T-05
- **Implementation steps:**
  1. Externalize deterministic seed identities and leave-type/policy baseline.
  2. Include at least one HR, manager, employee, department, and manager fallback sample.
  3. Externalize scheduling parameters and holidays within the resolved seed scope.
  4. Document H2 restart behavior and seed idempotency.
- **Unit tests:** Seed parsing and configuration validation.
- **Integration tests:** Restart/startup, active/inactive identities, missing manager, and seed
  idempotency.
- **Validation:** `mvn -q -Dtest='*Seed*,*ElmsApplication*' test`
- **Stop/rollback:** Stop on hard-coded credentials, nondeterministic seed identities, or
  seed scope exceeding an approved decision.
- **Risks:** Tests can become dependent on undisclosed or overly broad seed data.

### T-13 - Concurrency and Cross-Feature Integration Suite

- **Purpose:** Verify persistence, transactions, security, overlap, locking, and audit behavior
  together.
- **Approval status:** Unapproved
- **Blocked status:** No, but T-04/T-07/T-09 decisions must be complete
- **Requirement IDs:** FR-11, FR-13, FR-15, NFR-03
- **Acceptance criteria:** AC-32 to AC-48 where concurrency and rollback apply
- **Affected files (proposed):**
  - `src/test/java/com/epam/elms/integration/**`
  - `src/test/resources/application.yml`
- **Dependencies:** T-07, T-08, T-09, T-10
- **Implementation steps:**
  1. Add concurrent leave submission tests.
  2. Add concurrent balance adjustment/reservation tests.
  3. Add repeated decision tests.
  4. Add audit and notification rollback/failure tests.
- **Unit tests:** Not primary; extend focused unit suites.
- **Integration tests:** H2 transaction/concurrency suite for balance, overlap, status,
  audit, and notification behavior.
- **Validation:** `mvn -q -Dtest='*Integration*,*Concurrency*' test`
- **Stop/rollback:** Stop on any lost update, overdraw, repeated decision, or partial business
  mutation.
- **Risks:** H2 concurrency behavior can differ from a production database; document the
  limitation and test only committed architecture invariants.

### T-14 - Performance, Coverage, and Negative-Scenario Validation

- **Purpose:** Establish release evidence for performance, coverage, and acceptance scenarios.
- **Approval status:** Unapproved
- **Blocked status:** No
- **Requirement IDs:** NFR-01, NFR-05, NFR-06
- **Acceptance criteria:** All 51 acceptance scenarios trace to at least one test.
- **Affected files (proposed):**
  - `src/test/java/com/epam/elms/performance/**`
  - `pom.xml`
  - `docs/verification-report.md`
- **Dependencies:** T-11, T-12, T-13
- **Implementation steps:**
  1. Seed representative data for 1,000 employees and 50,000 requests.
  2. Measure single-record operations and reports with 50 concurrent users.
  3. Run the complete Maven suite and line coverage.
  4. Record command results and any H2/seed limitations in the verification report.
- **Unit tests:** Confirm business-logic line coverage remains at least 80%.
- **Integration tests:** Performance smoke/load checks and concurrency suite.
- **Validation:** `mvn clean test`; coverage profile if configured; `mvn verify`
- **Stop/rollback:** Stop on failed tests, coverage below 80%, missing acceptance traceability,
  or open critical/high defects.
- **Risks:** Workstation timing is not a production benchmark and H2 is not a production database.

### T-15 - API Contract, Documentation, and Changelog Readiness

- **Purpose:** Finalize API documentation and repository release evidence without expanding
  scope.
- **Approval status:** Unapproved
- **Blocked status:** **Yes** - API error-envelope/status mapping must be confirmed
- **Requirement IDs:** NFR-02, NFR-06
- **Acceptance criteria:** Consistent documented resource operations and error codes.
- **Affected files (proposed):**
  - `README.md`
  - `CHANGELOG.md`
  - `docs/verification-report.md`
  - `docs/impl-plan.md`
  - Controller/OpenAPI-related files under `src/main/**`
- **Dependencies:** T-01 through T-14
- **Implementation steps:**
  1. Document API resources and error/status catalog.
  2. Add OpenAPI documentation if it is compatible with the existing build.
  3. Update implementation-plan task statuses only after validation.
  4. Update the root changelog under Unreleased with actual delivered behavior.
- **Unit tests:** Error catalog and controller shape tests.
- **Integration tests:** End-to-end happy path and Not Found/missing-field tests.
- **Validation:** `mvn clean verify`
- **Stop/rollback:** Stop on undocumented public behavior, secret exposure, or unreviewed
  changelog claims.
- **Risks:** Retrofitting API documentation after implementation can reveal contract inconsistencies.

## Cross-Cutting Traceability

| Plan task | Requirements / acceptance scenarios |
| --- | --- |
| T-01 | NFR-06 |
| T-02 | FR-03, FR-04, NFR-02, NFR-03, NFR-06 |
| T-03 | FR-01, FR-02, FR-04, FR-15; AC-01 to AC-08 |
| T-04 | FR-03, FR-04, NFR-02; AC-09 to AC-16 |
| T-05 | FR-05, FR-06; AC-17 to AC-23 |
| T-06 | FR-07, FR-08, FR-09, NFR-03; AC-24 to AC-31 |
| T-07 | FR-10, FR-11, FR-13; AC-32 to AC-34 |
| T-08 | FR-12, FR-13; AC-35 to AC-42 |
| T-09 | FR-15, NFR-04; AC-46 to AC-48 |
| T-10 | FR-14; AC-43 to AC-45 |
| T-11 | FR-16, NFR-01, NFR-05; AC-49 to AC-51 |
| T-12 | Assumptions and seed behavior |
| T-13 | FR-11, FR-13, FR-15, NFR-03 |
| T-14 | NFR-01, NFR-05, NFR-06; all acceptance scenarios |
| T-15 | NFR-02, NFR-06 |

## Approval and Status Rules

- The plan remains `Not approved` until a human explicitly approves it.
- A task remains `Unapproved` until a human names or approves it.
- A blocked task cannot be approved merely because earlier tasks are complete.
- When approved, update one task status to `Approved` and record the approval date.
- After implementation and validation, update that task to `Implemented` or `Blocked`.
- Do not mark dependent tasks approved as a batch.
- Do not modify Jira or publication state.
