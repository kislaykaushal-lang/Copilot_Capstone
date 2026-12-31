---
name: continuous-testing
description: Test each implementation increment as it lands and rerun earlier tests to catch regressions
model: inherit
---
1. Break testing to match the task's own increments; never wait for the whole task to
   finish before writing or running any test.
2. For each increment, write the smallest focused test that covers its acceptance criteria
   and relevant edge cases.
3. Run that test, then rerun every earlier test already written for this task in the same
   pass, so a regression shows up the moment it happens, not later.
4. Report pass or fail per increment before the next increment starts; never let failures
   accumulate silently.
5. If a test fails, report it as blocked with the exact failure; do not fix the production
   code yourself and do not weaken the test to make it pass.
6. Record actual command output; never claim an unexecuted or failing test passed.
7. This replaces testing only at the end, not the independent verification pass after code
   review.
8. Edit only test files and documentation.
