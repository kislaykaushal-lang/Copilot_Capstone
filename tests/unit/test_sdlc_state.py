import json
from pathlib import Path

import pytest

from scripts.sdlc_state import (
    SdlcStateStore,
    StateCorruptionError,
    create_error,
    initial_state,
    retry_is_allowed,
)


def test_initial_state_is_valid_and_idle(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)

    manager.initialize()

    state = manager.load_state()
    store = manager.load_store()
    assert state["overall_workflow_status"] == "IDLE"
    assert state["agents"] == {}
    assert store["executions"] == []


def test_start_execution_persists_state_and_history(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()

    state = manager.start_execution("exec-123")
    manager.record_event("exec-123", "STAGE_ENTERED", {"stage": "REQUIREMENTS"})

    store = manager.load_store()
    assert state["execution_id"] == "exec-123"
    assert state["overall_workflow_status"] == "RUNNING"
    assert store["executions"][0]["events"][-1]["type"] == "STAGE_ENTERED"


def test_atomic_update_preserves_previous_state_as_backup(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()
    original = manager.load_state()

    updated = initial_state()
    updated["overall_workflow_status"] = "BLOCKED"
    manager.save_state(updated)

    assert state_path.exists()
    assert state_path.with_name("state.json.bak").exists()
    assert json.loads(state_path.read_text(encoding="utf-8"))["overall_workflow_status"] == "BLOCKED"
    assert json.loads(state_path.with_name("state.json.bak").read_text(encoding="utf-8")) == original


def test_corrupted_state_is_not_silently_replaced(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()
    state_path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(StateCorruptionError, match="restore"):
        manager.load_state()


def test_backup_can_restore_corrupted_state(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()
    valid = manager.load_state()
    manager.save_state(valid)
    state_path.write_text("{bad json", encoding="utf-8")

    result = manager.restore_from_backup()

    assert "Restored state.json" in result
    assert manager.load_state()["overall_workflow_status"] == "IDLE"


@pytest.mark.parametrize(
    "category",
    [
        "NETWORK_CONNECTIVITY_FAILURE",
        "RATE_LIMIT",
        "MCP_SERVER_UNAVAILABLE",
        "EXECUTION_TIMEOUT",
    ],
)
def test_transient_error_categories_are_retry_eligible(category: str) -> None:
    assert retry_is_allowed(category)


@pytest.mark.parametrize(
    "category",
    [
        "AUTHENTICATION_FAILURE",
        "PERMISSION_OR_AUTHORIZATION_ERROR",
        "INVALID_OUTPUT",
        "VALIDATION_OR_QUALITY_GATE_FAILURE",
    ],
)
def test_blocking_error_categories_are_not_retry_eligible(category: str) -> None:
    assert not retry_is_allowed(category)


def test_error_record_contains_traceable_recovery_fields() -> None:
    error = create_error(
        "MCP_SERVER_UNAVAILABLE",
        "MCP server disconnected",
        "requirements-agent",
        "task-1",
        "REQUIREMENTS",
        "jira",
    )

    assert error["error_id"].startswith("err-")
    assert error["retry_eligible"] is True
    assert error["recovery_strategy"] == "RETRY_WITH_BACKOFF"
    assert error["tool_name"] == "jira"


def test_agent_registration_and_status_are_persisted(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()
    manager.start_execution("exec-agent")

    manager.enter_stage("REQUIREMENTS", "task-1")
    manager.register_agent(
        "requirements-agent",
        "Requirements Analyst",
        "task-1",
        "REQUIREMENTS",
        tools=["read", "search"],
    )
    manager.set_agent_status("requirements-agent", "RUNNING")
    state = manager.set_agent_status("requirements-agent", "COMPLETED")

    assert state["current_workflow_stage"] == "REQUIREMENTS"
    assert state["agents"]["requirements-agent"]["status"] == "COMPLETED"
    assert state["agents"]["requirements-agent"]["started_at"] is not None
    assert state["agents"]["requirements-agent"]["completed_at"] is not None


def test_recorded_error_is_visible_in_snapshot_and_history(tmp_path: Path) -> None:
    state_path = tmp_path / "state.json"
    store_path = tmp_path / "store.json"
    manager = SdlcStateStore(state_path, store_path)
    manager.initialize()
    manager.start_execution("exec-error")
    error = create_error(
        "VALIDATION_OR_QUALITY_GATE_FAILURE",
        "Acceptance criteria not covered",
        "verification-agent",
        "task-2",
        "VERIFICATION",
    )

    state = manager.record_error(error)
    store = manager.load_store()

    assert "task-2" in state["failed_tasks"]
    assert state["recovery"]["resume_eligible"] is False
    assert state["recovery"]["last_error"]["error_id"] == error["error_id"]
    assert store["executions"][0]["events"][-1]["type"] == "ERROR_RECORDED"
