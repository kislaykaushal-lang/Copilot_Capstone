# Project Inventory

| Path | Purpose | Status | Missing or incomplete content | Proposed action |
|---|---|---|---|---|
| `.github/copilot-instructions.md` | Project-wide agent rules | Present; incomplete | Needed stronger approval gates and Jira rules | Updated |
| `.github/prompts/` | Eight SDLC prompt files | Present; initially placeholders | Several prompts lacked detailed responsibilities | Populate all eight |
| `.github/agents/` | Specialized Copilot custom agents | Present; initially brief | Need full workflow, inputs, outputs, constraints, and handoffs | Populate all required agents |
| `.github/instructions/` | Stage-specific engineering rules | Present | Complete baseline, may be expanded per repository evolution | Preserve and use |
| `.github/skills/` | Reusable SDLC skills | Partial | Missing design-review and implementation skills | Add both and complete existing skills |
| `.github/hooks/README.md` | Hook documentation | Present; placeholder | No supported hook configuration identified | Document limitations and alternatives |
| `docs/requirements.md` | Jira-derived requirements | Placeholder | Original ticket content absent | Populate from Jira |
| `docs/architecture.md` | Technical architecture | Placeholder | No approved stack or components | Draft after requirements |
| `docs/design-review.md` | Independent design review | Placeholder | No findings or approval status | Draft risk findings |
| `docs/impl-plan.md` | Dependency-ordered tasks | Placeholder | No task IDs or traceability | Draft task plan |
| `docs/verification-report.md` | Verification evidence | Placeholder | No implementation or test run | Populate after verification |
| `docs/changelog.md` | Release notes | Placeholder | No delivered change | Populate for actual delivery |
| `src/` | Application source | Empty | No technology manifest or source | Block until approval |
| `tests/` | Automated tests | Empty | No test framework or tests | Block until approval |
| `README.md` | Repository overview | Present | Basic workflow only | Expand after implementation |

## Repository Findings

- Git branch: `master`
- Git status: no commits; `.github/`, `docs/`, `README.md` are untracked
- Source manifest: no `package.json`, `pyproject.toml`, dependency file, or build manifest found
- Source code: no application source found
- Test framework: no configured test framework found
- Jira: Jira MCP integration successfully retrieved `EPMCDMETST-80460`
- GitHub: no remote or verified PR capability has been confirmed
- Virtual environment: `.venv/` exists and contains Python tooling but is not a project dependency manifest
