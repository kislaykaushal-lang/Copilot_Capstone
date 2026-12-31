---
name: 06-code-review
description: Produce a structured code review report
disable-model-invocation: true
---
1. Review changed source and test files against requirements and architecture.
2. Cover correctness, security, secret exposure, input validation, error handling,
   test coverage, happy paths, Not Found scenarios, missing fields, clarity, duplication,
   dependencies, and maintainability.
3. Write findings to `docs/code-review-report.md` with severity, file, impact,
   evidence, and recommendation.
4. Report requirement or test gaps when discovered.
5. Do not automatically fix findings without approval.

