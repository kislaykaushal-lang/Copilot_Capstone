# Architecture

## Status

- **Source:** [requirements.md](./requirements.md), approved on 2026-12-28.
- **Status:** Approved by explicit human decision on 2026-12-28.
- **Scope:** Employee Leave Management System backend and QA.
- **Jira:** Jira retrieval and board verification were excluded.

## Approval Record

- **Decision:** Approve architecture
- **Decision date:** 2026-12-28
- **Scope:** Employee Leave Management System architecture draft
- **Revisions:** None

## 1. Architecture Goals

- Deliver a maintainable Java Spring Boot backend with clear responsibility boundaries.
- Keep balance, status, audit, notification, and reporting behavior consistent and transactional.
- Enforce server-side authentication and role/ownership authorization.
- Prevent balance overdraw and duplicate request decisions under concurrent updates.
- Preserve testability through an injectable clock, exact decimal arithmetic, externalized configuration, and H2 integration tests.

## 2. Component Model

```text
HTTP/API
  -> Security Filter / Authentication Context
  -> Controllers
  -> Application Services
       -> Domain / Policy Services
       -> Repositories
       -> Audit Service
       -> Notification Recorder
       -> Report Queries
  -> Spring Data JPA / H2
```

### API Controllers

- Employee and department controllers
- Authentication controller
- Leave type and holiday controllers
- Balance and accrual controllers
- Leave request, approval/rejection, and cancellation controllers
- Notification and audit controllers
- Reporting controllers

Controllers shall validate request shape, normalize errors, and delegate authorization-sensitive work to application or domain services.

### Application and Domain Services

| Component | Responsibility |
| --- | --- |
| EmployeeService | Employee lifecycle, uniqueness, deactivation, and pending-request cancellation |
| DepartmentService | Department lifecycle, reporting lines, cycle prevention, reassignment |
| AuthService | Credential verification, active/locked/expired access, authenticated context |
| SecurityFilter | Server-side role and ownership enforcement |
| LeaveTypeService | Leave type and policy configuration |
| HolidayService | Holiday calendar maintenance |
| AccrualService | Proration, monthly accrual, carry-forward, idempotent scheduled runs |
| BalanceService | Formula calculation, adjustment, and concurrent balance updates |
| LeaveRequestService | Validation, chargeable-day calculation, reservation, approval/rejection/cancellation |
| NotificationService | Notification records and recipient rules |
| AuditService | Immutable transaction-bound audit entries |
| ReportService | Leave history, balance summary, and team absence reports |

## 3. Data Model

Core entities:

- Employee
- Department
- ReportingLine
- UserCredential or authentication record
- LeaveType
- LeavePolicy
- Holiday
- LeaveBalance
- LeaveRequest
- NotificationRecord
- AuditEntry

Key relationship rules:

- Employee belongs to one department and may have at most one direct manager.
- Reporting relationships shall prohibit self-links and cycles.
- LeaveBalance is keyed by employee, leave type, and leave year.
- LeaveRequest belongs to an employee and optional assigned manager/approver.
- AuditEntry stores actor, timestamp, action, record identity, old value, and new value.
- Audit and notification records are append-only through application operations.

## 4. State and Balance Behavior

### Leave Request States

```text
PENDING -> APPROVED
PENDING -> REJECTED
PENDING -> CANCELLED
APPROVED -> CANCELLED (before start date only)
REJECTED and CANCELLED are final
```

The request decision operation shall load the current PENDING record, verify the actor and ownership, and atomically update status and balance.

### Balance Formula

Available = entitled/accrued + carried forward + adjustments - used - pending

Submission reserves pending days. Approval converts pending days to used days. Rejection and cancellation release pending days. Cancellation of eligible approved leave releases used days.

## 5. Transaction and Concurrency Strategy

- Mutating leave, balance, status, and audit operations shall execute in one database transaction.
- Optimistic locking or equivalent row-level protection shall guard concurrent balance and request updates.
- Submission shall validate and reserve in one transaction.
- Approval, rejection, and cancellation shall enforce current status and shall be idempotent against repeated decisions.
- Audit write failure shall roll back the business change.
- Notification recording shall not roll back the completed leave action if recording fails.
- Accrual and carry-forward runs shall use stable period identifiers or equivalent idempotency keys.

## 6. Security

- All operations require an active authenticated context.
- Passwords use salted secure hashes.
- Authorization checks role and ownership for every operation.
- Employees may access only their own data.
- Managers may access direct reports and direct-report decisions.
- HR Administrators may access all data and configuration.
- Input validation shall occur at API and service boundaries.
- Errors shall use consistent codes and shall not expose internal details.
- Credentials and sensitive leave reasons shall not be written to logs.

## 7. Data and Configuration

- Use Spring Data JPA entities and repositories.
- Use H2 in-memory storage for development and integration tests.
- Externalize application configuration, seed data, scheduling parameters, and policies.
- Never hard-code credentials.
- Use an injectable clock for date, joining, accrual, and cancellation boundaries.
- Use `BigDecimal` for balances and half-up rounding to two decimal places.

## 8. API Boundary

The REST API shall provide resource-oriented operations for:

- Authentication
- Employees and departments
- Leave types and holidays
- Balances and accrual
- Leave requests, decisions, and cancellation
- Notifications and audit logs
- Leave reports

Existing endpoint names mentioned in the PRD's Jira mapping may guide implementation, but they are not sufficient to define a complete API contract.

## 9. Day Calculation and Policy Evaluation

Chargeable days shall exclude weekends and holidays. Policy evaluation shall occur at submission and shall use the employee joining date and leave policy effective for the request.

Policy changes shall apply to future validation and accrual runs only. Existing requests and balances shall not be recalculated. Holiday changes shall not recalculate already submitted requests.

## 10. Audit and Notifications

Audit entries shall be written within the same transaction as the business change and shall include:

- Actor
- Timestamp
- Action
- Record identity
- Old value
- New value

The application shall not expose update or delete operations for audit entries.

Notification records shall be created for submission, decision, and cancellation. External delivery is out of scope.

## 11. Reporting

Reports shall support combined filters for employee, department, leave type, status, and date range. Results shall be paginated with maximum page size 100.

Report figures shall reconcile against balances and requests. Managers shall be limited to direct reports and HR Administrators shall see all employees.

## 12. Testing Architecture

- JUnit 5 and Mockito unit tests for policy, calculation, authorization, and state transitions
- Spring/H2 integration tests for persistence, transaction boundaries, security, and concurrency
- Fixed-clock tests for date boundaries
- Boundary tests for joins, holidays, weekends, year boundaries, balance exactness, and status transitions
- NFR-01 seeded performance checks
- At least 80% line coverage of business logic

## 13. Alternatives Considered

| Alternative | Decision | Reason |
| --- | --- | --- |
| Multi-layer approval workflow | Rejected | PRD explicitly limits approval to a single level |
| External database or migration system | Rejected | PRD limits delivery to H2 and excludes production infrastructure/data migration |
| Event-driven external notification delivery | Rejected | PRD requires notification records, not external delivery |
| UI/mobile client | Rejected | Explicitly out of scope |
| Shared mutable balance updates without locking | Rejected | NFR-03 requires no overdraw or duplicate decisions |

## 14. Traceability

| Architecture area | Requirements |
| --- | --- |
| Employee, department, reporting line services | FR-01, FR-02 |
| Authentication and authorization | FR-03, FR-04, NFR-02 |
| Leave policy and holiday services | FR-05, FR-06 |
| Balance, accrual, adjustment services | FR-07, FR-08, FR-09, NFR-03 |
| Leave request workflow and transactions | FR-10, FR-11, FR-12, FR-13 |
| Notification and audit services | FR-14, FR-15, NFR-04 |
| Report service | FR-16, NFR-01, NFR-05 |
| Testability and maintainability | NFR-06 |

## 15. Open Decisions

- Authentication mechanism and session/context lifetime must be confirmed before implementation.
- Notification recipient details for reassignment and missing-manager paths remain PRD ambiguities.
- Scheduling cadence for monthly accrual and year-end carry-forward must be confirmed.
- API error-response format must be confirmed.
