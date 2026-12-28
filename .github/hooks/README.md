# Hooks

## Support Status

No supported GitHub Copilot Agent Mode hook configuration or lifecycle-event names are
available in the inspected environment. This README does not invent hook event names or
configuration syntax.

Use repository scripts and human approval gates as the supported alternative until a
verified hook mechanism is available.

## Intended Lifecycle Checks

### Before Implementation

- Verify `docs/requirements.md`, `docs/architecture.md`, and `docs/design-review.md` exist.
- Verify the selected task is approved and dependencies are complete.
- Stop with an explicit message for missing or blocked prerequisites.

### Before Command Execution

- Warn for destructive commands such as deletion or history rewriting.
- Never place credentials or secrets in command arguments.
- Require explicit approval for Git push, PR creation, merge, release, or deployment.

### After Implementation

- Run the narrowest existing format or test command.
- Report unexpected modified files.
- Check that source, tests, and plan status remain aligned.

### Before Pull Request

- Require `docs/code-review-report.md`.
- Require `docs/verification-report.md`.
- Verify test status and known limitations.
- Check Git diff for secrets and unrelated files.
- Do not create or push a PR without approval.

## Configuration

No executable hook configuration is added because lifecycle support could not be verified.
Keep future hook configuration in this directory and document the exact event names,
inputs, outputs, and failure behavior.

## Testing Hooks

Until hooks are available, validate controls manually:

1. Confirm required documentation exists.
2. Confirm task dependencies are complete.
3. Confirm no destructive command is required.
4. Run the relevant test command.
5. Inspect `git diff --stat` and `git diff`.
6. Run a secret scan over changed files.

## Known Limitations

- No hook runner or event syntax was verified.
- Human approval remains mandatory.
- Hook behavior must not replace repository tests or code review.
- Persistent state is supported by `scripts/sdlc_state.py`, but automatic lifecycle hooks,
  cross-session concurrency, and process restart are not. Those require a separately verified
  runner or hook implementation.
