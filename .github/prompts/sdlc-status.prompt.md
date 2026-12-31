---
name: sdlc-status
description: Check where the SDLC run stands, why, and what's next
---
Run `python scripts/sdlc_state.py status`.

Report, in plain terms:
- the run's status (In progress, Waiting for approval, Retry pending, Permission required,
  Stopped, or Completed),
- where it's held up, if anywhere, and the exact reason,
- the exact next step the command reports.

If anything is held up, also read `docs/audit-report.md` for the relevant history (the
specific stage/task row, its approvals, and its errors section) before explaining it, so the
explanation isn't just the one-line reason.

This prompt only reports. Do not dispatch an agent, record an approval, or take any other
action from it - that's what `/sdlc-resume` or `/sdlc-rework` are for.
