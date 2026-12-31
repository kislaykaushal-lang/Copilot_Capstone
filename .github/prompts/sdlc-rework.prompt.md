---
name: sdlc-rework
description: Rework an open rejection, changes-requested, or failed/blocked item
---
Run `python scripts/sdlc_state.py status`. If it reports no open problem (status is not
**Stopped**, **Retry pending**, or **Permission required**, and there is no pending
rejection in `docs/audit-report.md`), say so and stop - there's nothing to rework.

If there is an open problem (a rejection, a changes-requested decision, a failed or blocked
agent run, or a failed command), follow this loop rather than guessing a fix:

1. Identify exactly what it is and where, from the `status` output and the relevant row in
   `docs/audit-report.md` (its stage, task, comment, and error type if any).
2. Summarize the reviewer's or approver's actual comment to the user - their words, not a
   softened paraphrase.
3. Agree the fix with the user before making any change; never silently reinterpret or
   expand scope while reworking.
4. Make the fix, then validate it the same way it was originally checked (rerun the failing
   command or test; for a rejected or changes-requested document, update that document).
5. Record it through the audit log, never by hand-editing `state.json`:
   - a failed/blocked agent run or command, once fixed:
     `python scripts/sdlc_state.py resolve --stage <stage> --by "<name>" --comment "<what was fixed>" [--task <task>]`
   - a transient error that's clear to retry: dispatch the same agent again, or rerun with
     `python scripts/sdlc_state.py run --stage <stage> [--task <task>] --name "<label>" -- <command>`
   - a rejected or changes-requested approval, once reworked: ask the same approver to
     decide again with
     `python scripts/sdlc_state.py approval --stage <stage> --decision approved|rejected|changes-requested --by "<name>" [--comment "<...>"] [--task <task>]`
6. Run `python scripts/sdlc_state.py status` again to confirm the problem actually cleared,
   then report the new next step.

Never record a `resolve` or a new approval unless the fix was actually made and the right
person gave their decision in this conversation - a draft fix or silence is not a resolution.
