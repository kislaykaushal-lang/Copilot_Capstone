# Requirements

## Source and Status

- **Source:** Confluence PRD "Employee Leave Management System – Product Requirement Document (PRD)"
- **Confluence page:** 3046132857
- **Page version reviewed:** 2
- **Page URL:** https://kb.epam.com/pages/viewpage.action?pageId=3046132857
- **Scope source:** PRD content is the source of truth for this requirements draft.
- **Jira:** Jira retrieval and board verification were explicitly excluded for this draft.
- **Ticket branch:** `feature/EPMCDMETST-81236`
- **Status:** Approved by explicit human decision on 2026-12-28.

## Approval Record

- **Decision:** Approved requirements
- **Decision date:** 2026-12-28
- **Scope:** Employee Leave Management System PRD requirements draft
- **Revisions:** None

## 1. Project Scope

The Employee Leave Management System (ELMS) is a backend and QA product for Human Resource Management.

The implementation shall use Java, Spring Boot, Spring Data JPA, H2 in-memory storage, Maven, JUnit 5, and Mockito.

### Roles

- Employee
- Manager
- HR Administrator
- System

### In Scope

- Employee, department, and reporting-line management
- Authentication and role-based authorization
- Leave types, policies, and holiday calendar
- Balance allocation, accrual, carry-forward, and adjustment
- Leave application, approval, rejection, and cancellation
- Notification event recording
- Audit trail and reports
- Automated unit and integration testing

### Out of Scope

- User interface and mobile applications
- Payroll processing and leave encashment
- Attendance or time tracking
- External HRIS, calendar, email, or single sign-on integrations
- Multi-level approval chains
- Approval delegation
- Half-day or hourly leave
- Production database
- Data migration
- Deployment infrastructure

### Assumptions

- One organization, time zone, and holiday calendar.
- Weekends are Saturday and Sunday.
- The leave year is the calendar year.
- Leave is taken in whole days.
- Accrued balances may hold two decimal places.
- Each employee has at most one direct manager.
- Approval is single level.
- Requests from an employee without a manager or with an inactive manager are decided by an HR Administrator.
- Default leave types are Annual, Sick, Casual, and Unpaid.
- H2 is in-memory; data does not survive a restart and seed data is loaded at startup.

These assumptions are working defaults from the PRD and require business validation.

## 2. Functional Requirements

| ID | Requirement |
| --- | --- |
| FR-01 | HR Administrators shall create, view, update, and deactivate employees. Employee code and email shall be unique. Records shall not be physically deleted. |
| FR-02 | HR Administrators shall manage departments and reporting lines. Self-reporting and circular reporting shall be prohibited. |
| FR-03 | All operations shall require an authenticated, active user. Passwords shall be stored only as salted hashes. |
| FR-04 | Employees shall access their own data. Managers shall additionally access direct reports. HR Administrators shall access all data and configuration. |
| FR-05 | HR Administrators shall configure leave types and policies, including annual entitlement, upfront or monthly accrual, carry-forward limit, maximum consecutive days, minimum notice, backdating window, paid status, and balance-control status. |
| FR-06 | HR Administrators shall maintain a holiday calendar with one entry per date. |
| FR-07 | A balance shall be held per employee, leave type, and year. Available balance shall equal entitled/accrued + carried forward + adjustments - used - pending. |
| FR-08 | Upfront allocation shall be prorated from joining date by remaining months, counting the joining month. Monthly accrual shall credit one twelfth of entitlement per month. Year-end carry-forward shall apply the policy limit and lapse the remainder. Each run shall be idempotent. |
| FR-09 | HR Administrators shall adjust balances only with a mandatory reason. |
| FR-10 | Employees shall apply for leave with type, start date, end date, and reason. Chargeable days shall exclude weekends and holidays. |
| FR-11 | The system shall reject invalid dates, zero chargeable days, overlap with PENDING or APPROVED requests, insufficient balance, and policy-limit violations. Requests spanning two leave years shall be submitted separately. |
| FR-12 | The request lifecycle shall be PENDING to APPROVED, REJECTED, or CANCELLED; APPROVED to CANCELLED only before the start date. REJECTED and CANCELLED shall be final. No user shall approve their own request. |
| FR-13 | Submission shall reserve balance. Approval shall convert reserved balance to used. Rejection or cancellation shall release reserved balance. |
| FR-14 | Submission, decision, and cancellation shall create notification records for affected parties. |
| FR-15 | All changes to employees, policies, holidays, balances, and requests shall be written to an immutable audit trail. |
| FR-16 | Managers and HR Administrators shall obtain leave history, balance summaries, and team absence reports filtered by employee, department, type, status, and date range, with pagination. |

## 3. Non-Functional Requirements

| ID | Requirement |
| --- | --- |
| NFR-01 | 95% of single-record operations shall complete within 500 ms and reports within 2 seconds, with 50 concurrent users and 1,000 employees. |
| NFR-02 | Access shall use least privilege. All request input shall be validated. Passwords shall be hashed. Credentials and sensitive leave reasons shall not appear in logs. Internal details shall not appear in error messages. |
| NFR-03 | Status, balance, and audit changes shall be atomic. Concurrent updates shall not overdraw a balance or decide a request twice. |
| NFR-04 | Audit entries shall hold actor, timestamp, action, record, old value, and new value and shall not be alterable or deletable through the application. |
| NFR-05 | Request processing shall be stateless, lists shall be paginated, and behavior shall remain within NFR-01 with 50,000 requests of history. |
| NFR-06 | The system shall use clear responsibility separation, externalized configuration, consistent error codes, reproducible Maven builds, and at least 80% line coverage of business logic. |

## 4. Acceptance Scenarios

### US-01 Manage employee records

- AC-01: Valid data creates an active employee with a unique identifier.
- AC-02: Duplicate code or email, or invalid fields, is rejected with a specific error and no save.
- AC-03: Deactivated employees remain visible to HR and cannot sign in or apply.
- AC-04: Deactivation cancels PENDING requests and releases their reserved balances.

### US-02 Manage departments and reporting lines

- AC-05: Department names are unique.
- AC-06: Self-reporting and direct or indirect cycles are rejected.
- AC-07: Departments with active employees cannot be deactivated.
- AC-08: Reassignment sends PENDING requests to the new manager or HR for decisions.

### US-03 Authenticate users

- AC-09: Valid credentials succeed; invalid credentials fail with a generic message.
- AC-10: Inactive, locked, or expired access is denied.
- AC-11: Passwords are never stored or logged in plain text.
- AC-12: Accounts lock for 15 minutes after five consecutive failures.

### US-04 Enforce role and ownership access

- AC-13: Employees cannot read or change another employee's data.
- AC-14: Managers see and decide only for direct reports.
- AC-15: Only HR Administrators change configuration, employees, and balances.
- AC-16: Denied operations change no data.

### US-05 Configure leave types and policies

- AC-17: Type names are unique and numeric limits are non-negative.
- AC-18: Carry-forward limit cannot exceed annual entitlement.
- AC-19: Inactive types cannot be used in new requests but remain in history.
- AC-20: Existing requests and balances are not recalculated by policy changes.

### US-06 Maintain holiday calendar

- AC-21: Duplicate holiday dates are rejected.
- AC-22: Past holidays cannot be changed or removed.
- AC-23: New requests exclude current holidays.

### US-07 Allocate, accrue, and carry forward balances

- AC-24: Proration and accrual follow FR-08, round half-up to two decimals, and yield full-year accrual equal to entitlement.
- AC-25: Carry-forward never exceeds the policy limit.
- AC-26: Re-running a period creates no duplicate credit.
- AC-27: Inactive employees receive no accrual.

### US-08 View and adjust balances

- AC-28: Available balance matches the FR-07 formula.
- AC-29: An adjustment without reason is rejected.
- AC-30: An adjustment cannot make available balance negative.
- AC-31: Every adjustment is audited.

### US-09 Apply for leave

- AC-32: A valid request is PENDING and available balance drops by chargeable days.
- AC-33: Each FR-11 violation returns a distinct error with no data change.
- AC-34: Dates before the employee joining date are rejected.

### US-10 Approve or reject leave

- AC-35: Approval moves reserved days to used.
- AC-36: Rejection releases reserved days.
- AC-37: Self-approval and decisions on non-PENDING requests are refused.
- AC-38: Approver and decision time are recorded.
- AC-39: Rejection requires a comment.

### US-11 Cancel leave

- AC-40: Cancellation of PENDING or eligible APPROVED leave sets status to CANCELLED and restores pending or used days.
- AC-41: Cancellation on or after the approved leave start date is refused.
- AC-42: Cancelled dates can be requested again.

### US-12 Record leave notifications

- AC-43: Each submission, decision, or cancellation event creates one record per recipient.
- AC-44: Users see only their own notifications and can mark them read.
- AC-45: Notification recording failure does not roll back the leave action and is logged.

### US-13 Maintain audit trail

- AC-46: Entries contain all NFR-04 attributes.
- AC-47: No operation edits or deletes audit entries.
- AC-48: Audit-write failure rolls back the business change.

### US-14 Produce leave reports

- AC-49: Filters combine correctly and results are paginated with maximum page size 100.
- AC-50: Report figures reconcile with balances and requests.
- AC-51: Empty results return successfully.

## 5. Backend Constraints

- Java Spring Boot, Spring Data JPA, H2, and Maven shall be used.
- Balance and status updates shall be transactional and protected against concurrent modification.
- Date logic shall use an injectable clock for boundary testing.
- Decimal balances shall use exact decimal arithmetic.
- Configuration and seed data shall be externalized; credentials shall not be hard-coded.
- H2 durability and performance shall not be treated as production characteristics.

## 6. Testing and Quality Expectations

- Unit tests shall use JUnit 5 and Mockito for rules, calculations, and status transitions.
- Integration tests shall use H2 for persistence, transactions, security, and concurrency.
- Every acceptance scenario shall trace to at least one test covering positive, negative, and boundary cases.
- Business logic shall have at least 80% line coverage.
- The Maven build shall pass all tests.
- Performance shall be checked for NFR-01 and NFR-05 with seeded data.
- No open critical or high defects are allowed at release.

## 7. Dependencies

- Authentication implementation must provide an active-user context and role information.
- Employee reporting-line data must be available for manager routing and reassignment.
- Leave policy and holiday data must be available before leave validation.
- Balance state must be available for reserve, approval, rejection, cancellation, and adjustment operations.
- Audit and notification persistence must participate according to FR-14 and FR-15.

## 8. Open Questions

- The PRD's "lock 15 minutes after 5 failures" rule is described as US-03 behavior; confirm whether lockout reset or failed-login history is retained after expiry.
- Confirm whether "expired access" means context expiry duration or is provided by the authentication design.
- Confirm the exact notification recipient rules for all transitions, beyond the PRD summary.
- Confirm whether H2 seed data includes all default leave types and a complete initial holiday calendar.
- Confirm the detailed scheduling cadence for monthly accrual and year-end carry-forward.
- Confirm whether holiday calendar entries can affect already submitted requests; the PRD says submitted requests are not recalculated.
- Confirm which HTTP/API error format is required in addition to the PRD's consistent error-code requirement.
- Confirm that the PRD supersedes the ticket IDs listed in its JIRA Implementation Tracking section; Jira was not retrieved in this draft.

## 9. Traceability

| Area | PRD requirements | Acceptance scenarios |
| --- | --- | --- |
| Employee and organization | FR-01, FR-02 | AC-01 to AC-08 |
| Identity and access | FR-03, FR-04 | AC-09 to AC-16 |
| Leave policy and calendar | FR-05, FR-06 | AC-17 to AC-23 |
| Balance and accrual | FR-07, FR-08, FR-09 | AC-24 to AC-31 |
| Leave request and approval | FR-10, FR-11, FR-12, FR-13 | AC-32 to AC-42 |
| Notifications and audit | FR-14, FR-15 | AC-43 to AC-48 |
| Reporting | FR-16 | AC-49 to AC-51 |

The PRD mapping table includes the following Jira story references. They are preserved for traceability only and were not verified:

| PRD Story | Jira reference | PRD requirements |
| --- | --- | --- |
| US-01 | EPMCDMETST-83510 | FR-01 |
| US-02 | EPMCDMETST-83511 | FR-02 |
| US-03 | EPMCDMETST-83512 | FR-03 |
| US-04 | EPMCDMETST-83513 | FR-04 |
| US-05 | EPMCDMETST-83515 | FR-05 |
| US-06 | EPMCDMETST-83514 | FR-06 |
| US-07 | EPMCDMETST-83518 | FR-07, FR-08 |
| US-08 | EPMCDMETST-83519 | FR-07, FR-09 |
| US-09 | EPMCDMETST-83523 | FR-10, FR-11, FR-13 |
| US-10 | EPMCDMETST-83516 | FR-12, FR-13 |
| US-11 | EPMCDMETST-83520 | FR-12, FR-13 |
| US-12 | EPMCDMETST-83517 | FR-14 |
| US-13 | EPMCDMETST-83521 | FR-15 |
| US-14 | EPMCDMETST-83522 | FR-16 |
