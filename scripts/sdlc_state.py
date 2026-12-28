"""Atomic persistent state management for the repository SDLC framework."""

import json
import os
import secrets
from pathlib import Path
from typing import Any, Dict, Optional


STATE_STATUSES = {
    "CREATED",
    "QUEUED",
    "RUNNING",
    "WAITING",
    "COMPLETED",
    "FAILED",
    "BLOCKED",
    "RETRYING",
    "RECOVERING",
    "CANCELLED",
    "SKIPPED",
}

WORKFLOW_STATUSES = {"IDLE", "RUNNING", "PAUSED", "COMPLETED", "FAILED", "BLOCKED"}

RETRYABLE_CATEGORIES = {
    "NETWORK_CONNECTIVITY_FAILURE",
    "API_CONNECTION_FAILURE",
    "RATE_LIMIT",
    "EXTERNAL_SERVICE_UNAVAILABLE",
    "MCP_SERVER_UNAVAILABLE",
    "EXECUTION_TIMEOUT",
    "AGENT_EXECUTION_FAILURE",
    "SUBAGENT_FAILURE",
}

NON_RETRYABLE_CATEGORIES = {
    "PERMISSION_OR_AUTHORIZATION_ERROR",
    "AUTHENTICATION_FAILURE",
    "INVALID_INPUT",
    "INVALID_OUTPUT",
    "JSON_PARSING_OR_SERIALIZATION_ERROR",
    "FILE_ACCESS_OR_WRITE_FAILURE",
    "VALIDATION_OR_QUALITY_GATE_FAILURE",
}


class StateCorruptionError(RuntimeError):
    """Raised when state cannot be restored safely."""


def utc_timestamp() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def initial_state(project_name: str = "Copilot_Capstone") -> Dict[str, Any]:
    timestamp = utc_timestamp()
    return {
        "schema_version": "1.0",
        "execution_id": None,
        "project_name": project_name,
        "current_workflow_stage": None,
        "overall_workflow_status": "IDLE",
        "current_active_task": None,
        "current_orchestrator_status": "CREATED",
        "agents": {},
        "completed_tasks": [],
        "pending_tasks": [],
        "failed_tasks": [],
        "blocked_tasks": [],
        "current_execution_checkpoint": None,
        "last_successful_checkpoint": None,
        "retry_count": 0,
        "tool_invocations": [],
        "artifacts": {},
        "validation_results": [],
        "recovery": {
            "status": None,
            "last_error": None,
            "resume_eligible": False,
            "history": [],
        },
        "last_updated": timestamp,
    }


def initial_store(project_name: str = "Copilot_Capstone") -> Dict[str, Any]:
    return {
        "schema_version": "1.0",
        "project_name": project_name,
        "executions": [],
    }


def validate_state(state: Dict[str, Any]) -> None:
    required = (
        "schema_version",
        "execution_id",
        "project_name",
        "overall_workflow_status",
        "current_orchestrator_status",
        "agents",
        "completed_tasks",
        "pending_tasks",
        "failed_tasks",
        "blocked_tasks",
        "tool_invocations",
        "artifacts",
        "validation_results",
        "recovery",
        "last_updated",
    )
    missing = [field for field in required if field not in state]
    if missing:
        raise ValueError("State is missing required fields: {}.".format(", ".join(missing)))
    if state["schema_version"] != "1.0":
        raise ValueError("Unsupported state schema version.")
    if state["overall_workflow_status"] not in WORKFLOW_STATUSES:
        raise ValueError("Invalid overall workflow status.")
    if state["current_orchestrator_status"] not in STATE_STATUSES:
        raise ValueError("Invalid orchestrator status.")
    if not isinstance(state["agents"], dict):
        raise ValueError("State agents must be an object.")
    for agent_id, agent in state["agents"].items():
        if not isinstance(agent_id, str) or not isinstance(agent, dict):
            raise ValueError("Invalid agent record.")
        if agent.get("status") not in STATE_STATUSES:
            raise ValueError("Invalid agent status.")


def validate_store(store: Dict[str, Any]) -> None:
    if store.get("schema_version") != "1.0":
        raise ValueError("Unsupported store schema version.")
    if not isinstance(store.get("executions"), list):
        raise ValueError("Store executions must be an array.")


def retry_is_allowed(category: str) -> bool:
    return category in RETRYABLE_CATEGORIES


def create_error(
    category: str,
    message: str,
    agent_id: str,
    task_id: str,
    stage: Optional[str],
    tool_name: Optional[str] = None,
) -> Dict[str, Any]:
    if category not in RETRYABLE_CATEGORIES | NON_RETRYABLE_CATEGORIES:
        raise ValueError("Unknown error category.")
    return {
        "error_id": "err-" + secrets.token_hex(8),
        "category": category,
        "message": message,
        "agent_id": agent_id,
        "task_id": task_id,
        "sdlc_stage": stage,
        "tool_name": tool_name,
        "timestamp": utc_timestamp(),
        "retry_eligible": retry_is_allowed(category),
        "recovery_strategy": (
            "RETRY_WITH_BACKOFF"
            if retry_is_allowed(category)
            else "STOP_AND_ESCALATE"
        ),
        "execution_impact": "TASK_BLOCKED",
        "resolution_status": "OPEN",
    }


class SdlcStateStore:
    """Maintain the state snapshot and append-only execution history."""

    def __init__(
        self,
        state_path: Path,
        store_path: Path,
        project_name: str = "Copilot_Capstone",
    ) -> None:
        self.state_path = Path(state_path)
        self.store_path = Path(store_path)
        self.project_name = project_name

    def initialize(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.state_path.exists():
            self.save_state(initial_state(self.project_name))
        if not self.store_path.exists():
            self.save_store(initial_store(self.project_name))

    def _atomic_write(self, path: Path, payload: Dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        serialized = json.dumps(payload, indent=2, ensure_ascii=True) + "\n"
        temporary.write_text(serialized, encoding="utf-8")
        if path.exists():
            backup = path.with_name(path.name + ".bak")
            backup.write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
        os.replace(str(temporary), str(path))

    def load_state(self) -> Dict[str, Any]:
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

    def load_store(self) -> Dict[str, Any]:
        try:
            store = json.loads(self.store_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise StateCorruptionError(
                "Store JSON is corrupted; restore from {}.bak or human-approved backup.".format(
                    self.store_path.name
                )
            ) from error
        validate_store(store)
        return store

    def save_state(self, state: Dict[str, Any]) -> None:
        validate_state(state)
        state["last_updated"] = utc_timestamp()
        self._atomic_write(self.state_path, state)

    def save_store(self, store: Dict[str, Any]) -> None:
        validate_store(store)
        self._atomic_write(self.store_path, store)

    def start_execution(self, execution_id: str, project_name: Optional[str] = None) -> Dict[str, Any]:
        state = self.load_state()
        state["execution_id"] = execution_id
        if project_name:
            state["project_name"] = project_name
        state["overall_workflow_status"] = "RUNNING"
        state["current_orchestrator_status"] = "RUNNING"
        state["recovery"]["history"] = []
        state["recovery"]["status"] = None
        state["recovery"]["resume_eligible"] = False
        self.save_state(state)

        store = self.load_store()
        store["executions"].append(
            {
                "execution_id": execution_id,
                "project_name": state["project_name"],
                "started_at": utc_timestamp(),
                "events": [
                    {
                        "event_id": "evt-" + secrets.token_hex(8),
                        "type": "EXECUTION_STARTED",
                        "timestamp": utc_timestamp(),
                        "details": {"project_name": state["project_name"]},
                    }
                ],
            }
        )
        self.save_store(store)
        return state

    def record_event(self, execution_id: str, event_type: str, details: Dict[str, Any]) -> None:
        store = self.load_store()
        for execution in store["executions"]:
            if execution["execution_id"] == execution_id:
                execution.setdefault("events", []).append(
                    {
                        "event_id": "evt-" + secrets.token_hex(8),
                        "type": event_type,
                        "timestamp": utc_timestamp(),
                        "details": details,
                    }
                )
                self.save_store(store)
                return
        raise ValueError("Unknown execution ID.")

    def enter_stage(self, stage: str, task_id: Optional[str] = None) -> Dict[str, Any]:
        state = self.load_state()
        state["current_workflow_stage"] = stage
        state["current_active_task"] = task_id
        state["current_orchestrator_status"] = "RUNNING"
        state["current_execution_checkpoint"] = "{}:{}".format(stage, task_id or "stage")
        self.save_state(state)
        if state["execution_id"]:
            self.record_event(
                state["execution_id"],
                "STAGE_ENTERED",
                {"stage": stage, "task_id": task_id},
            )
        return state

    def register_agent(
        self,
        agent_id: str,
        role: str,
        task_id: str,
        stage: str,
        parent_agent_id: Optional[str] = None,
        tools: Optional[list] = None,
    ) -> Dict[str, Any]:
        state = self.load_state()
        state["agents"][agent_id] = {
            "role": role,
            "task_id": task_id,
            "stage": stage,
            "parent_agent_id": parent_agent_id,
            "status": "CREATED",
            "dependencies": [],
            "tools": tools or [],
            "started_at": None,
            "completed_at": None,
            "error": None,
        }
        self.save_state(state)
        if state["execution_id"]:
            self.record_event(
                state["execution_id"],
                "AGENT_REGISTERED",
                {
                    "agent_id": agent_id,
                    "role": role,
                    "task_id": task_id,
                    "stage": stage,
                },
            )
        return state

    def set_agent_status(
        self,
        agent_id: str,
        status: str,
        error: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if status not in STATE_STATUSES:
            raise ValueError("Invalid agent status.")
        state = self.load_state()
        if agent_id not in state["agents"]:
            raise ValueError("Unknown agent ID.")
        agent = state["agents"][agent_id]
        agent["status"] = status
        if status == "RUNNING" and agent["started_at"] is None:
            agent["started_at"] = utc_timestamp()
        if status in {"COMPLETED", "FAILED", "BLOCKED", "CANCELLED"}:
            agent["completed_at"] = utc_timestamp()
        if error is not None:
            agent["error"] = error
        self.save_state(state)
        if state["execution_id"]:
            self.record_event(
                state["execution_id"],
                "AGENT_STATUS_CHANGED",
                {"agent_id": agent_id, "status": status, "error_id": error and error["error_id"]},
            )
        return state

    def record_error(self, error: Dict[str, Any]) -> Dict[str, Any]:
        state = self.load_state()
        state["failed_tasks"].append(error["task_id"])
        state["retry_count"] = (
            state["retry_count"] + 1 if error["retry_eligible"] else state["retry_count"]
        )
        state["recovery"]["status"] = "RECOVERING" if error["retry_eligible"] else "BLOCKED"
        state["recovery"]["last_error"] = error
        state["recovery"]["resume_eligible"] = error["retry_eligible"]
        state["recovery"]["history"].append(error)
        self.save_state(state)
        if state["execution_id"]:
            self.record_event(
                state["execution_id"],
                "ERROR_RECORDED",
                {
                    "error_id": error["error_id"],
                    "category": error["category"],
                    "retry_eligible": error["retry_eligible"],
                },
            )
        return state

    def restore_from_backup(self) -> str:
        for path in (self.state_path, self.store_path):
            backup = path.with_name(path.name + ".bak")
            if backup.exists():
                payload = json.loads(backup.read_text(encoding="utf-8"))
                if path == self.state_path:
                    validate_state(payload)
                else:
                    validate_store(payload)
                os.replace(str(backup), str(path))
                return "Restored {} from backup.".format(path.name)
        raise StateCorruptionError("No valid backup is available.")


def main() -> None:
    import argparse

    base = Path(__file__).resolve().parents[1] / ".github" / "sdlc"
    parser = argparse.ArgumentParser(description="Manage Copilot SDLC state")
    parser.add_argument(
        "command",
        choices=("init", "start", "status", "restore-backup"),
    )
    parser.add_argument("--execution-id")
    parser.add_argument("--project-name", default="Copilot_Capstone")
    arguments = parser.parse_args()

    manager = SdlcStateStore(
        base / "state.json",
        base / "store.json",
        arguments.project_name,
    )

    if arguments.command == "init":
        manager.initialize()
        print("Initialized {} and {}.".format(manager.state_path.name, manager.store_path.name))
    elif arguments.command == "start":
        if not arguments.execution_id:
            raise SystemExit("--execution-id is required")
        manager.initialize()
        manager.start_execution(arguments.execution_id, arguments.project_name)
        print("Started execution {}.".format(arguments.execution_id))
    elif arguments.command == "status":
        manager.initialize()
        state = manager.load_state()
        print(json.dumps(state, indent=2))
    elif arguments.command == "restore-backup":
        print(manager.restore_from_backup())


if __name__ == "__main__":
    main()
