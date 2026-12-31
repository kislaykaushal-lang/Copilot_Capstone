---
name: 07-verify
description: Run verification and report actual evidence
disable-model-invocation: true
---
1. Identify configured test, build, lint, and type-check commands.
2. Generate or update unit and integration tests for in-scope behavior.
3. Verify acceptance criteria and relevant Not Found, missing-field, and error scenarios.
4. Run the narrowest relevant checks first, then broader suites when appropriate.
5. Compare requirements, architecture, implementation, tests, and documentation.
6. Update `docs/verification-report.md` with exact commands, actual results, and
   requirement-to-test traceability.
7. Never claim a test passed unless it executed successfully.
8. Record known limitations and unresolved defects.

