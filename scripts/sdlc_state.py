"""Single-file audit log for the SDLC workflow, with a human-readable report.

``state.json`` holds every run and its events. The Markdown report is rebuilt from
it after each change, so it is current whether a run finished or stopped midway.
The same events decide where to resume, whether an agent may start, and whether a
failure is retried.
"""

import argparse
import json
import os
import sys
import time as clock
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # so `python scripts/sdlc_state.py` finds error_handling

from error_handling import (  # noqa: E402
    ERROR_TYPES,
    PERMISSION_ERRORS,
    can_retry,
    recovery,
    redact,
    retry_command,
)

SCHEMA_VERSION = "2.0"

STAGES = {
    "requirements": "Requirements",
    "architecture": "Architecture",
    "design-review": "Design review",
    "plan": "Implementation plan",
    "implementation": "Implementation",
    "code-review": "Code review",
    "verification": "Verification",
    "pr": "Pull request",
}
# Stage -> (agent, when a human approves it: after the agent, before it, or never)
FLOW = {
    "requirements": ("requirements-agent", "after"),
    "architecture": ("architecture-agent", "after"),
    "design-review": ("design-review-agent", "after"),
    "plan": ("implementation-agent", "after"),
    "implementation": ("implementation-agent", "before"),
    "code-review": ("code-review-agent", "after"),
    "verification": ("verification-agent", None),
    "pr": ("pr-agent", "before"),
}
STAGE_DOCUMENTS = {
    "requirements": "docs/requirements.md",
    "architecture": "docs/architecture.md",
    "design-review": "docs/design-review.md",
    "plan": "docs/impl-plan.md",
    "code-review": "docs/code-review-report.md",
    "verification": "docs/verification-report.md",
}
AGENT_RESULTS = ("started", "completed", "failed", "blocked")
DECISIONS = ("pending", "approved", "rejected", "changes-requested")
RUN_RESULTS = ("stopped", "resumed", "completed")
RESULTS = {
    "agent": AGENT_RESULTS,
    "approval": DECISIONS,
    "run": RUN_RESULTS,
    "command": ("completed", "failed"),
    "resolution": ("resolved",),
}
NEEDS_COMMENT = {"failed", "blocked", "rejected", "changes-requested", "stopped", "resolved"}

Event = Dict[str, Any]


class StateCorruptionError(RuntimeError):
    """Raised when state cannot be read or restored safely."""


def now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _key(event: Event) -> Tuple[Optional[str], Optional[str]]:
    return event["stage"], event["task"]


def open_problems(events: List[Event]) -> List[Event]:
    """Return failures and rejections that nothing later has resolved."""
    problems: Dict[Tuple[Any, ...], Event] = {}
    for event in events:
        key = _key(event)
        if event["type"] == "agent":
            if event["result"] in ("failed", "blocked"):
                problems[("agent",) + key] = event
            elif event["result"] == "completed":
                problems.pop(("agent",) + key, None)
        elif event["type"] == "command":
            if event["result"] == "failed":
                problems[("command",) + key + (event["who"],)] = event
            else:
                problems.pop(("command",) + key + (event["who"],), None)
        elif event["type"] == "resolution":
            for name in [n for n in problems if n[0] != "approval" and n[1:3] == key]:
                del problems[name]
        elif event["type"] == "approval":
            if event["result"] in ("rejected", "changes-requested"):
                problems[("approval",) + key] = event
            else:
                problems.pop(("approval",) + key, None)
                if event["result"] == "approved":
                    problems.pop(("agent",) + key, None)
    return list(problems.values())


def pending_approvals(events: List[Event]) -> List[Event]:
    pending = {}
    for event in events:
        if event["type"] == "approval":
            key = _key(event)
            if event["result"] == "pending":
                pending[key] = event
            else:
                pending.pop(key, None)
    return list(pending.values())


def running_agents(events: List[Event]) -> Dict[Tuple, Event]:
    latest = {_key(event): event for event in events if event["type"] == "agent"}
    return {key: event for key, event in latest.items() if event["result"] == "started"}


def place(event: Event) -> str:
    return _place(event["stage"], event["task"])


def _place(stage: Optional[str], task: Optional[str]) -> str:
    label = STAGES.get(stage, "Not specified") if stage else "Not specified"
    return "{} {}".format(label, task) if task else label


def _latest(events: List[Event], stage: str, task: Optional[str], *types: str) -> Optional[Event]:
    for event in reversed(events):
        if event["type"] in types and _key(event) == (stage, task):
            return event
    return None


def _unfinished_tasks(events: List[Event]) -> List[str]:
    """Implementation tasks that are approved but not yet completed."""
    tasks = dict.fromkeys(e["task"] for e in events if e["stage"] == "implementation")
    unfinished = []
    for task in tasks:
        approval = _latest(events, "implementation", task, "approval")
        agent = _latest(events, "implementation", task, "agent")
        if approval and approval["result"] == "approved":
            if not agent or agent["result"] != "completed":
                unfinished.append(task)
    return unfinished


def _current(events: List[Event], stage: str) -> List[Event]:
    """Drop reviews and test runs that happened before the latest code change."""
    if stage in ("code-review", "verification"):
        for index in range(len(events) - 1, -1, -1):
            if (events[index]["stage"], events[index]["type"]) == ("implementation", "agent"):
                return events[index + 1 :]
    return events


def stage_done(events: List[Event], stage: str) -> bool:
    in_stage = [
        e
        for e in _current(events, stage)
        if e["stage"] == stage and e["type"] in ("agent", "approval")
    ]
    completed = any(e["type"] == "agent" and e["result"] == "completed" for e in in_stage)
    if stage == "implementation":
        return completed and not _unfinished_tasks(events)
    if FLOW[stage][1] == "after":
        # An agent run after the approval makes that approval stale.
        return bool(in_stage) and (in_stage[-1]["type"], in_stage[-1]["result"]) == (
            "approval",
            "approved",
        )
    return bool(in_stage) and in_stage[-1]["type"] == "agent" and completed


def _recovery(problem: Event) -> Tuple[str, str]:
    """Return the status and next action for an unresolved problem."""
    where = place(problem)
    if problem["type"] == "approval":
        return "Stopped", "Rework {} to address the comment, then ask for approval again.".format(
            where
        )
    return recovery(problem, where)


def _next_in_flow(events: List[Event]) -> str:
    for stage, (agent, gate) in FLOW.items():
        label = STAGES[stage]
        if stage == "implementation":
            unfinished = _unfinished_tasks(events)
            if unfinished:
                return "Start {} for Implementation {}.".format(agent, unfinished[0])
            if any(e["stage"] in ("code-review", "verification", "pr") for e in events):
                continue
            if stage_done(events, stage):
                return (
                    "Ask the user to approve the next task in docs/impl-plan.md, or start "
                    "code review if every task is done."
                )
            return "Ask the user to approve a task from docs/impl-plan.md."
        if stage_done(events, stage):
            continue
        latest = _latest(
            _current(events, stage), stage, None, "agent", "approval", "resolution"
        )
        if gate == "after" and latest and (latest["type"], latest["result"]) == (
            "agent",
            "completed",
        ):
            return "Ask the user to approve {}.".format(label)
        if gate == "before":
            approval = _latest(events, stage, None, "approval")
            if not approval or approval["result"] != "approved":
                return (
                    "Ask the user to approve the next task in docs/impl-plan.md, or a pull "
                    "request if every task is done."
                )
        return "Start {} for {}.".format(agent, label)
    return "Every stage is done; record `complete`."


def _reworked(events: List[Event], rejection: Event) -> bool:
    """Has anyone started acting on a rejection or change request?"""
    stages = {rejection["stage"]}
    if rejection["stage"] in ("code-review", "verification"):
        stages.add("implementation")
    later = events[events.index(rejection) + 1 :]
    return any(
        e["type"] == "agent" and e["stage"] in stages and e["result"] in ("started", "completed")
        for e in later
    )


def assess(events: List[Event]) -> Tuple[str, Optional[Event], str]:
    """Return the status, the event holding the run up, and the next action."""
    run_events = [event for event in events if event["type"] == "run"]
    last_run_result = run_events[-1]["result"] if run_events else None
    if last_run_result == "completed":
        return "Completed", None, "Nothing left to do."
    if last_run_result == "stopped":
        return "Stopped", run_events[-1], "Ask the user whether to continue, then record `resume`."

    running = running_agents(events)
    problems = [
        p
        for p in open_problems(events)
        if _key(p) not in running and not (p["type"] == "approval" and _reworked(events, p))
    ]
    if problems:
        needs_permission = [p for p in problems if p.get("error_type") in PERMISSION_ERRORS]
        problem = (needs_permission or problems)[-1]
        status, action = _recovery(problem)
        return status, problem, action
    if running:
        event = list(running.values())[-1]
        return "In progress", None, (
            "{} was started for {} and has no result yet. Check what it produced, then "
            "record completed or failed.".format(event["who"], place(event))
        )
    pending = pending_approvals(events)
    if pending:
        return "Waiting for approval", pending[-1], "Ask the user to approve {}.".format(
            place(pending[-1])
        )
    return "In progress", None, _next_in_flow(events)


def refresh_summary(run: Dict[str, Any]) -> None:
    """Set the run's status, where it is held up, why, and what to do next."""
    status, held_by, action = assess(run["events"])
    run["status"] = status
    run["stopped_at"] = place(held_by) if held_by else None
    run["reason"] = (held_by["comment"] or None) if held_by else None
    run["next_step"] = action


def start_blocker(events: List[Event], stage: str, task: Optional[str]) -> Optional[str]:
    """Explain why an agent may not start yet, or return None."""
    run_events = [event for event in events if event["type"] == "run"]
    if run_events and run_events[-1]["result"] == "stopped":
        return "The run is stopped; record `resume` first."
    order = list(STAGES)
    for problem in open_problems(events):
        if _key(problem) == (stage, task):
            # A rejected artifact must be reworked, and a transient error retried.
            if problem["type"] != "approval" and not can_retry(problem):
                return _recovery(problem)[1]
        elif problem["stage"] and order.index(problem["stage"]) < order.index(stage):
            return "{} is still held up: {}".format(place(problem), problem["comment"])
    for earlier in order[: order.index(stage)]:
        if not stage_done(events, earlier):
            return "{} is not finished and approved yet.".format(STAGES[earlier])
    if FLOW[stage][1] == "before":
        approval = _latest(events, stage, task, "approval")
        if not approval or approval["result"] != "approved":
            return "{} is not approved.".format(_place(stage, task))
    return None


def build_context(run: Dict[str, Any], stage: str, task: Optional[str]) -> str:
    """Brief the next agent from the audit log; it has no chat history of its own."""
    events = run["events"]
    lines = [
        "EXECUTION CONTEXT for {} - {}".format(FLOW[stage][0], _place(stage, task)),
        "Run: {} ({}), branch {}".format(run["run_id"], run["title"], run["branch"] or "-"),
        "Approved so far:",
    ]
    approved = []
    for e in events:
        if e["type"] == "approval" and e["result"] == "approved":
            comment = " - {}".format(e["comment"]) if e["comment"] else ""
            approved.append("- {} by {} on {}{}".format(place(e), e["who"], e["time"][:10], comment))
    lines += approved or ["- none"]
    lines.append("Completed work:")
    lines += [
        "- {} by {}: {}".format(place(e), e["who"], e["comment"] or "no note")
        for e in events
        if e["type"] == "agent" and e["result"] == "completed"
    ] or ["- none"]
    history = [
        e
        for e in events
        if _key(e) == (stage, task)
        and (
            e["result"] in NEEDS_COMMENT
            or (e["type"] == "approval" and e["result"] != "pending" and e["comment"])
        )
    ]
    # A change request made at a later stage is what a rework step has to address.
    history += [p for p in open_problems(events) if p["type"] == "approval" and p not in history]
    lines.append("Earlier errors, feedback, and fixes for this step:")
    lines += [
        "- {} {}{}: {}".format(
            e["who"] or "run",
            e["result"],
            " ({}, attempt {})".format(e["error_type"], e.get("attempt", 1))
            if e.get("error_type")
            else "",
            e["comment"],
        )
        for e in history
    ] or ["- none"]
    order = list(STAGES)
    inputs = [STAGE_DOCUMENTS[s] for s in order[: order.index(stage)] if s in STAGE_DOCUMENTS]
    lines.append("Read first: {}".format(", ".join([".github/copilot-instructions.md"] + inputs)))
    lines.append(
        "Do only this step. Report completed, or failed/blocked with the exact error message."
    )
    return "\n".join(lines)


def _cell(value: Any) -> str:
    return str(value or "-").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _table(headers: List[str], rows: List[List[Any]]) -> List[str]:
    if not rows:
        return ["None recorded."]
    lines = ["| " + " | ".join(headers) + " |", "|" + " --- |" * len(headers)]
    lines += ["| " + " | ".join(_cell(value) for value in row) + " |" for row in rows]
    return lines


def _when(event: Event) -> str:
    text = event["time"][:16].replace("T", " ")
    return text + " (backfilled)" if event.get("backfilled") else text


def _stage_rows(events: List[Event]) -> List[List[Any]]:
    rows: List[List[Any]] = []
    for stage, label in STAGES.items():
        in_stage = [
            event
            for event in events
            if event["stage"] == stage and event["type"] in ("agent", "approval")
        ]
        tasks = list(dict.fromkeys(event["task"] for event in in_stage))
        if not tasks:
            rows.append([label, None, "Not started", None, None, None])
        for task in tasks:
            latest = {event["type"]: event for event in in_stage if event["task"] == task}
            agent = latest.get("agent")
            approval = latest.get("approval")
            rows.append(
                [
                    label,
                    task,
                    "{} ({})".format(agent["result"], agent["who"]) if agent else None,
                    approval and approval["result"],
                    approval and approval["who"],
                    approval and approval["comment"],
                ]
            )
    return rows


def _outcome(events: List[Event], index: int, still_open: List[Event]) -> str:
    event = events[index]
    if event in still_open:
        return "Open"
    if any(
        later.get("attempt") == event.get("attempt", 0) + 1
        and (later["type"], _key(later)) == (event["type"], _key(event))
        and (event["type"] != "command" or later["who"] == event["who"])
        for later in events[index + 1 :]
    ):
        return "Retried"
    return "Resolved"


def _run_section(run: Dict[str, Any]) -> List[str]:
    events = run["events"]
    lines = [
        "## {} ({})".format(run["title"], run["run_id"]),
        "",
        "- **Status:** {}".format(run["status"]),
    ]
    if run["stopped_at"]:
        lines.append("- **Held up at:** {}".format(run["stopped_at"]))
        lines.append("- **Reason:** {}".format(_cell(run["reason"])))
    lines.append("- **Next step:** {}".format(_cell(run.get("next_step"))))
    lines.append("- **Branch:** {}".format(_cell(run["branch"])))
    lines.append("- **Started:** {}".format(run["started_at"][:16].replace("T", " ")))

    lines += ["", "### Stage progress", ""]
    lines += _table(
        ["Stage", "Task", "Latest agent result", "Approval", "Decided by", "Approval comment"],
        _stage_rows(events),
    )

    lines += ["", "### Approvals", ""]
    lines += _table(
        ["When", "Stage", "Task", "Decision", "By", "Comment"],
        [
            [_when(e), STAGES[e["stage"]], e["task"], e["result"], e["who"], e["comment"]]
            for e in events
            if e["type"] == "approval"
        ],
    )

    lines += ["", "### Agents run", ""]
    lines += _table(
        ["When", "Stage", "Task", "Agent", "Result", "Comment or reason"],
        [
            [_when(e), STAGES[e["stage"]], e["task"], e["who"], e["result"], e["comment"]]
            for e in events
            if e["type"] == "agent"
        ],
    )

    run_events = [e for e in events if e["type"] == "run"]
    still_open = open_problems(events)
    if run_events and run_events[-1]["result"] == "stopped":
        still_open.append(run_events[-1])
    lines += ["", "### Errors, rejections, and stops", ""]
    lines += _table(
        ["When", "Stage", "Task", "What happened", "Error type", "Attempt", "Reason", "Now"],
        [
            [
                _when(e),
                STAGES.get(e["stage"]),
                e["task"],
                "{} {}".format(e["who"] or "run", e["result"]),
                e.get("error_type"),
                e.get("attempt"),
                e["comment"],
                _outcome(events, index, still_open),
            ]
            for index, e in enumerate(events)
            if e["result"] in NEEDS_COMMENT and e["type"] != "resolution"
        ],
    )

    lines += ["", "### Fixes and permissions granted", ""]
    lines += _table(
        ["When", "Stage", "Task", "By", "What was done"],
        [
            [_when(e), STAGES[e["stage"]], e["task"], e["who"], e["comment"]]
            for e in events
            if e["type"] == "resolution"
        ],
    )

    lines += ["", "### Commands run with automatic retry", ""]
    lines += _table(
        ["When", "Stage", "Task", "Command", "Result", "Reason"],
        [
            [_when(e), STAGES[e["stage"]], e["task"], e["who"], e["result"], e["comment"]]
            for e in events
            if e["type"] == "command"
        ],
    )
    return lines


def render_report(state: Dict[str, Any]) -> str:
    lines = [
        "# SDLC Audit Report",
        "",
        "Generated from `.github/sdlc/state.json` after every change. Do not edit it by hand.",
    ]
    if not state["runs"]:
        lines += ["", "No runs recorded yet."]
    for run in reversed(state["runs"]):
        lines.append("")
        lines += _run_section(run)
    return "\n".join(lines) + "\n"


def validate_state(state: Dict[str, Any]) -> None:
    if state.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported state schema version.")
    if not isinstance(state.get("runs"), list):
        raise ValueError("State runs must be an array.")


class SdlcStateStore:
    """Keep the audit log and its report in step."""

    def __init__(
        self,
        state_path: Path,
        report_path: Path,
        project_name: str = "Copilot_Capstone",
    ) -> None:
        self.state_path = Path(state_path)
        self.report_path = Path(report_path)
        self.project_name = project_name

    def initialize(self) -> None:
        if not self.state_path.exists():
            self.save(
                {"schema_version": SCHEMA_VERSION, "project_name": self.project_name, "runs": []}
            )

    def load(self) -> Dict[str, Any]:
        try:
            state = json.loads(self.state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise StateCorruptionError(
                "State JSON is corrupted; restore from {}.bak or human-approved backup.".format(
                    self.state_path.name
                )
            ) from error
        validate_state(state)
        return state

    @staticmethod
    def _atomic_write(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(text, encoding="utf-8")
        os.replace(str(temporary), str(path))

    def write_report(self, state: Optional[Dict[str, Any]] = None) -> None:
        self._atomic_write(self.report_path, render_report(state or self.load()))

    def save(self, state: Dict[str, Any]) -> None:
        validate_state(state)
        if self.state_path.exists():
            backup = self.state_path.with_name(self.state_path.name + ".bak")
            backup.write_text(self.state_path.read_text(encoding="utf-8"), encoding="utf-8")
        self._atomic_write(self.state_path, json.dumps(state, indent=2) + "\n")
        self.write_report(state)

    def start_run(
        self,
        run_id: str,
        title: Optional[str] = None,
        branch: Optional[str] = None,
        time: Optional[str] = None,
    ) -> Dict[str, Any]:
        state = self.load()
        if any(run["run_id"] == run_id for run in state["runs"]):
            raise ValueError("Run ID already exists.")
        run: Dict[str, Any] = {
            "run_id": run_id,
            "title": title or run_id,
            "branch": branch,
            "started_at": time or now(),
            "status": "In progress",
            "stopped_at": None,
            "reason": None,
            "events": [],
        }
        refresh_summary(run)
        state["runs"].append(run)
        self.save(state)
        return run

    def record(
        self,
        event_type: str,
        result: str,
        stage: Optional[str] = None,
        who: Optional[str] = None,
        task: Optional[str] = None,
        comment: str = "",
        time: Optional[str] = None,
        run_id: Optional[str] = None,
        error_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Append one event; ``time`` is only for backfilling past events."""
        comment = redact((comment or "").strip())
        who = (who or "").strip() or None
        if result not in RESULTS.get(event_type, ()):
            raise ValueError("Invalid {} result: {}.".format(event_type, result))
        if event_type != "run":
            if stage not in STAGES:
                raise ValueError("Unknown stage: {}.".format(stage))
            if not who and result != "pending":
                raise ValueError("Name the agent or the person who decided.")
        if result in NEEDS_COMMENT and not comment:
            raise ValueError("A comment with the reason is required for '{}'.".format(result))
        failure = event_type in ("agent", "command") and result in ("failed", "blocked")
        if failure and error_type not in ERROR_TYPES:
            raise ValueError("A failure needs an error type: {}.".format(", ".join(ERROR_TYPES)))
        if time:
            datetime.fromisoformat(time)

        state = self.load()
        runs = [run for run in state["runs"] if run_id in (None, run["run_id"])]
        if not runs:
            raise ValueError("No matching run; start one first.")
        run = runs[-1]
        events = run["events"]
        if run["status"] == "Completed":
            raise ValueError("Run is completed; start a new run.")
        if result == "completed" and event_type == "run":
            if open_problems(events) or pending_approvals(events):
                raise ValueError("Cannot complete: problems or pending approvals are open.")
        if event_type == "run" and stage is None and events:
            stage, task = events[-1]["stage"], events[-1]["task"]
        if result == "started" and not time:
            assert stage is not None  # "started" only occurs for "agent", validated above
            blocker = start_blocker(events, stage, task)
            if blocker:
                raise ValueError("Cannot start: {}".format(blocker))
        same_step = [
            p for p in open_problems(events) if p["type"] != "approval" and _key(p) == (stage, task)
        ]
        if event_type == "resolution" and not same_step:
            raise ValueError("There is no open error to resolve at that step.")

        event: Event = {
            "time": time or now(),
            "type": event_type,
            "stage": stage,
            "task": task,
            "who": who,
            "result": result,
            "comment": comment,
        }
        if failure:
            earlier = [
                p
                for p in same_step
                if p["type"] == event_type and (event_type == "agent" or p["who"] == who)
            ]
            event["error_type"] = error_type
            event["attempt"] = earlier[0].get("attempt", 1) + 1 if earlier else 1
        if time:
            event["backfilled"] = True
        events.append(event)
        refresh_summary(run)
        self.save(state)
        return run

    def restore_from_backup(self) -> str:
        backup = self.state_path.with_name(self.state_path.name + ".bak")
        if not backup.exists():
            raise StateCorruptionError("No valid backup is available.")
        state = json.loads(backup.read_text(encoding="utf-8"))
        validate_state(state)
        os.replace(str(backup), str(self.state_path))
        self.write_report(state)
        return "Restored {} from backup.".format(self.state_path.name)


def run_with_retry(
    store: SdlcStateStore,
    command: List[str],
    stage: str,
    task: Optional[str] = None,
    label: Optional[str] = None,
    run_id: Optional[str] = None,
    sleep: Callable[[float], None] = clock.sleep,
) -> int:
    """Retry a repeatable command and write every attempt to the audit log."""
    runs = [run for run in store.load()["runs"] if run_id in (None, run["run_id"])]
    if not runs or runs[-1]["status"] == "Completed":
        raise ValueError("No active run; start one first.")
    label = redact(label or " ".join(os.path.basename(part) for part in command[:2]))
    event: Dict[str, Any] = {"stage": stage, "task": task, "who": label, "run_id": run_id}

    def succeeded() -> None:
        store.record("command", "completed", **event)

    def failed(reason: str, error_type: str) -> Event:
        run = store.record("command", "failed", comment=reason, error_type=error_type, **event)
        return run["events"][-1]

    return retry_command(command, _place(stage, task), succeeded, failed, sleep)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Record the SDLC audit log")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("init", "status", "report", "restore-backup"):
        commands.add_parser(name)

    start = commands.add_parser("start", help="start a new run")
    start.add_argument("--run-id", required=True)
    start.add_argument("--title")
    start.add_argument("--branch")
    start.add_argument("--time", help="ISO date/time, only for backfilling")

    events = {
        "dispatch": "check the gates, mark an agent started, and print its context",
        "agent": "record an agent run",
        "approval": "record an approval request or decision",
        "resolve": "record that an error was fixed or permission was granted",
        "run": "run a repeatable command, retrying transient errors",
        "stop": "record why the run stopped",
        "resume": "record that a stopped run resumed",
        "complete": "close the run",
    }
    needs_stage = ("dispatch", "agent", "approval", "resolve", "run")
    for name, help_text in events.items():
        event = commands.add_parser(name, help=help_text)
        event.add_argument("--run-id", help="defaults to the latest run")
        event.add_argument("--stage", choices=tuple(STAGES), required=name in needs_stage)
        event.add_argument("--task")
        if name == "run":
            event.add_argument("--name", help="short label for the audit log")
            event.add_argument("argv", nargs=argparse.REMAINDER, help="-- <command>")
            continue
        event.add_argument("--comment", default="")
        if name == "dispatch":
            event.add_argument("--name", dest="who", help="defaults to the stage's agent")
        else:
            event.add_argument("--time", help="ISO date/time, only for backfilling")
        if name == "agent":
            event.add_argument("--name", dest="who", required=True)
            event.add_argument("--result", choices=AGENT_RESULTS, required=True)
            event.add_argument("--error-type", choices=ERROR_TYPES)
        if name == "approval":
            event.add_argument("--decision", dest="result", choices=DECISIONS, required=True)
            event.add_argument("--by", dest="who", help="name of the person who decided")
        if name == "resolve":
            event.add_argument("--by", dest="who", required=True)
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    arguments = _parser().parse_args(argv)
    store = SdlcStateStore(
        ROOT / ".github" / "sdlc" / "state.json",
        ROOT / "docs" / "audit-report.md",
    )
    command = arguments.command
    try:
        if command == "restore-backup":
            print(store.restore_from_backup())
            return
        store.initialize()
        if command in ("init", "report"):
            store.write_report()
            print("Report written to docs/audit-report.md.")
            return
        if command == "run":
            wrapped = arguments.argv[1:] if arguments.argv[:1] == ["--"] else arguments.argv
            if not wrapped:
                raise ValueError("Give the command after --.")
            raise SystemExit(
                run_with_retry(
                    store,
                    wrapped,
                    arguments.stage,
                    arguments.task,
                    arguments.name,
                    arguments.run_id,
                )
            )
        if command == "start":
            run = store.start_run(
                arguments.run_id, arguments.title, arguments.branch, arguments.time
            )
        elif command == "status":
            runs = store.load()["runs"]
            if not runs:
                print("No runs recorded yet.")
                return
            run = runs[-1]
            refresh_summary(run)
        else:
            event_type, result = {
                "dispatch": ("agent", "started"),
                "resolve": ("resolution", "resolved"),
                "stop": ("run", "stopped"),
                "resume": ("run", "resumed"),
                "complete": ("run", "completed"),
            }.get(command, (command, getattr(arguments, "result", None)))
            assert result is not None  # "agent"/"approval" always supply --result/--decision
            who = getattr(arguments, "who", None)
            if command == "dispatch":
                who = who or FLOW[arguments.stage][0]
            run = store.record(
                event_type,
                result,
                stage=arguments.stage,
                who=who,
                task=arguments.task,
                comment=arguments.comment,
                time=getattr(arguments, "time", None),
                run_id=arguments.run_id,
                error_type=getattr(arguments, "error_type", None),
            )
            if command == "dispatch":
                print(build_context(run, arguments.stage, arguments.task))
                return
    except (ValueError, StateCorruptionError) as error:
        raise SystemExit("Error: {}".format(error))

    print("{}: {}".format(run["run_id"], run["status"]))
    if run["stopped_at"]:
        print("Held up at: {}".format(run["stopped_at"]))
        print("Reason: {}".format(run["reason"] or "-"))
    print("Next step: {}".format(run["next_step"]))


if __name__ == "__main__":
    main()
