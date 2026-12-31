---
name: sdlc-resume
description: Resume the SDLC workflow from wherever it last stopped
---
Run `python scripts/sdlc_state.py status`. Report where the run is held up, why, and the
next step, reading `docs/audit-report.md` for full history before proposing anything,
following `.github/agents/sdlc-orchestrator.agent.md`.

If the run's status is **Stopped** (a manual stop, or every open problem already cleared):
1. Explain the stop reason to the user and ask whether to continue.
2. Only on their explicit confirmation, record `python scripts/sdlc_state.py resume`.
3. Before doing anything else, revalidate the active branch (`git branch --show-current`
   against the work item) and recheck whether the artifact or its prerequisites changed
   since the last recorded approval - never assume an old approval still applies.
4. Continue with the step `status` now reports.

If the run's status is anything else (**Waiting for approval**, **Retry pending**,
**Permission required**, or **In progress**), do not call this a resume - follow
`.github/agents/sdlc-orchestrator.agent.md`'s rules for that status instead (ask for the
approval, retry per the error-handling table, ask for permission, or dispatch the next
step). Say which of those applies and why, rather than forcing a `resume`.
