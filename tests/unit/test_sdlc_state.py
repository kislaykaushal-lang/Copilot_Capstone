import sys
from pathlib import Path

import pytest

import error_handling
from error_handling import classify_error
from scripts.sdlc_state import (
    SdlcStateStore,
    StateCorruptionError,
    build_context,
    run_with_retry,
)

# Every transient error: retried automatically, up to 3 times.
TRANSIENT_ERRORS = [
    ("network", "fatal: unable to access 'https://github.com/o/r.git/': Could not resolve host: github.com"),
    ("network", "curl: (7) Failed to connect to kb.epam.com port 443"),
    ("network", "Connection refused"),
    ("network", "Connection reset by peer"),
    ("network", "Network is unreachable"),
    ("network", "java.net.UnknownHostException: repo.maven.apache.org"),
    ("network", "Temporary failure in name resolution"),
    ("network", "The routing service is unavailable (a network error after 2 attempts)"),
    ("timeout", "Read timed out"),
    ("timeout", "504 Gateway Timeout"),
    ("rate-limit", "HTTP 429 Too Many Requests"),
    ("rate-limit", "API rate limit exceeded"),
    ("service-unavailable", "HTTP/1.1 503 Service Unavailable"),
    ("service-unavailable", "The requested URL returned error: 502"),
    ("service-unavailable", "The MCP server is not currently available"),
    ("agent-failure", "Subagent execution failed"),
    ("agent-failure", "Auto couldn't pick a model"),
]

# Every permission error: never retried, the user is told permission is required.
PERMISSION_ERRORS = [
    ("permission", "git@github.com: Permission denied (publickey)."),
    ("permission", "The requested URL returned error: 403"),
    ("permission", "java.nio.file.AccessDeniedException: target"),
    ("permission", "EACCES: operation not permitted"),
    ("permission", "remote: Write access to repository not granted."),
    ("permission", "MCP server 'mcp.epam.com/kb' is blocked by policy"),
    ("permission", "You are not authorized to view this page"),
    ("permission", "Insufficient permissions for this space"),
    ("authentication", "fatal: Authentication failed for 'https://github.com/o/r.git/'"),
    ("authentication", "fatal: could not read Username for 'https://github.com'"),
    ("authentication", "401 Unauthorized: status 401"),
    ("authentication", "Bad credentials"),
    ("authentication", "Your token has expired"),
]


@pytest.fixture
def store(tmp_path: Path) -> SdlcStateStore:
    manager = SdlcStateStore(tmp_path / "state.json", tmp_path / "audit-report.md")
    manager.initialize()
    manager.start_run("RUN-1", "Leave system", "feature/x")
    return manager


def test_report_shows_who_approved_with_comment(store: SdlcStateStore) -> None:
    store.record("agent", "completed", "requirements", who="requirements-agent")
    store.record(
        "approval", "approved", "requirements", who="Asha Rao", comment="ok | ship\nit"
    )

    report = store.report_path.read_text(encoding="utf-8")

    assert "| Requirements | - | completed (requirements-agent) | approved | Asha Rao |" in report
    assert "ok \\| ship it" in report


@pytest.mark.parametrize(
    "event_type, result, who, comment",
    [
        ("approval", "approved", "  ", ""),
        ("approval", "rejected", "Asha Rao", ""),
        ("agent", "failed", "requirements-agent", " "),
    ],
)
def test_unattributed_or_unexplained_events_are_rejected(
    store: SdlcStateStore, event_type: str, result: str, who: str, comment: str
) -> None:
    with pytest.raises(ValueError):
        store.record(event_type, result, "requirements", who=who, comment=comment)

    assert store.load()["runs"][0]["events"] == []


def test_failure_holds_run_until_that_task_succeeds(store: SdlcStateStore) -> None:
    store.record(
        "agent",
        "failed",
        "implementation",
        who="a",
        task="T-01",
        comment="bad input",
        error_type="invalid-input",
    )
    run = store.record("agent", "completed", "implementation", who="b", task="T-02")

    assert (run["status"], run["stopped_at"], run["reason"]) == (
        "Stopped",
        "Implementation T-01",
        "bad input",
    )

    run = store.record("agent", "completed", "implementation", who="b", task="T-01")

    assert (run["status"], run["stopped_at"]) == ("In progress", None)
    assert "bad input | Resolved |" in store.report_path.read_text(encoding="utf-8")


def test_rejection_is_cleared_only_by_a_new_decision(store: SdlcStateStore) -> None:
    run = store.record("approval", "rejected", "architecture", who="Asha", comment="no audit")
    assert run["status"] == "Stopped"

    run = store.record("agent", "completed", "architecture", who="architecture-agent")
    assert run["status"] == "In progress"
    assert "no audit | Open |" in store.report_path.read_text(encoding="utf-8")

    run = store.record("approval", "pending", "architecture")
    assert run["status"] == "Waiting for approval"

    run = store.record("approval", "approved", "architecture", who="Asha")
    assert "no audit | Resolved |" in store.report_path.read_text(encoding="utf-8")


def test_changes_requested_on_review_are_handed_to_the_rework(store: SdlcStateStore) -> None:
    for stage in ("requirements", "architecture", "design-review", "plan"):
        store.record("approval", "approved", stage, who="Asha")
    store.record("approval", "approved", "implementation", who="Asha", task="T-01")
    store.record("agent", "completed", "implementation", who="dev", task="T-01")
    store.record("agent", "completed", "code-review", who="reviewer")
    store.record("approval", "changes-requested", "code-review", who="Asha", comment="fix //")

    run = start(store, "implementation", task="T-01")
    assert "fix //" in build_context(run, "implementation", "T-01")
    run = store.record("agent", "completed", "implementation", who="dev", task="T-01")

    assert run["next_step"] == "Start code-review-agent for Code review."


def test_manual_stop_stays_until_resumed(store: SdlcStateStore) -> None:
    store.record("agent", "completed", "plan", who="implementation-agent")
    run = store.record("run", "stopped", comment="waiting on business")

    assert (run["status"], run["stopped_at"]) == ("Stopped", "Implementation plan")
    assert "waiting on business | Open |" in store.report_path.read_text(encoding="utf-8")

    run = store.record("run", "resumed")

    assert run["status"] == "In progress"


def test_run_cannot_complete_with_open_items_or_change_afterwards(
    store: SdlcStateStore,
) -> None:
    store.record("approval", "pending", "pr")
    with pytest.raises(ValueError, match="Cannot complete"):
        store.record("run", "completed")

    store.record("approval", "approved", "pr", who="Asha")
    assert store.record("run", "completed")["status"] == "Completed"

    with pytest.raises(ValueError, match="start a new run"):
        store.record("agent", "started", "pr", who="pr-agent")


def test_corrupted_state_is_not_replaced_and_can_be_restored(store: SdlcStateStore) -> None:
    store.record("agent", "completed", "requirements", who="requirements-agent")
    store.state_path.write_text("{bad json", encoding="utf-8")

    with pytest.raises(StateCorruptionError, match="restore"):
        store.record("run", "resumed")
    assert store.state_path.read_text(encoding="utf-8") == "{bad json"

    store.restore_from_backup()

    assert store.load()["runs"][0]["run_id"] == "RUN-1"


def start(store: SdlcStateStore, stage: str = "requirements", **kwargs):
    return store.record("agent", "started", stage, who="agent", **kwargs)


def fail(store: SdlcStateStore, error_type: str, comment: str = "boom"):
    return store.record(
        "agent", "failed", "requirements", who="agent", comment=comment, error_type=error_type
    )


def test_every_error_type_has_an_example() -> None:
    assert {kind for kind, _ in TRANSIENT_ERRORS} == set(error_handling.TRANSIENT_ERRORS)
    assert {kind for kind, _ in PERMISSION_ERRORS} == set(error_handling.PERMISSION_ERRORS)


@pytest.mark.parametrize("error_type, message", TRANSIENT_ERRORS)
def test_transient_errors_are_recognised_and_retried(
    store: SdlcStateStore, error_type: str, message: str
) -> None:
    assert classify_error(message) == error_type

    assert fail(store, error_type, message)["status"] == "Retry pending"


def test_transient_error_is_retried_three_times_then_escalated(store: SdlcStateStore) -> None:
    error_type, message = TRANSIENT_ERRORS[0]
    start(store)
    for attempt in (1, 2, 3):
        run = fail(store, error_type, message)
        assert run["status"] == "Retry pending"
        assert "retry {} of 3".format(attempt) in run["next_step"]
        assert start(store)["status"] == "In progress"

    run = fail(store, error_type, message)

    assert run["status"] == "Stopped"
    assert "All 3 retries failed" in run["next_step"]
    with pytest.raises(ValueError, match="Cannot start"):
        start(store)

    store.record("resolution", "resolved", "requirements", who="Asha", comment="VPN restored")

    assert start(store)["status"] == "In progress"


@pytest.mark.parametrize("error_type, message", PERMISSION_ERRORS)
def test_permission_error_blocks_until_a_person_resolves_it(
    store: SdlcStateStore, error_type: str, message: str
) -> None:
    assert classify_error(message) == error_type

    run = fail(store, error_type, message)

    assert run["status"] == "Permission required"
    assert "Tell the user that permission is required" in run["next_step"]
    with pytest.raises(ValueError, match="permission is required"):
        start(store)

    store.record("resolution", "resolved", "requirements", who="Asha", comment="access granted")

    assert start(store)["status"] == "In progress"


def test_failed_tests_are_not_mistaken_for_permission_errors() -> None:
    message = "There are test failures: expected status 403 Forbidden"

    assert classify_error(message) == "validation"


def test_failure_without_an_error_type_is_rejected(store: SdlcStateStore) -> None:
    with pytest.raises(ValueError, match="error type"):
        store.record("agent", "failed", "requirements", who="agent", comment="boom")


def test_agents_follow_the_gates_and_resume_point(store: SdlcStateStore) -> None:
    with pytest.raises(ValueError, match="Requirements is not finished"):
        start(store, "architecture")

    run = start(store)
    assert "has no result yet" in run["next_step"]
    run = store.record("agent", "completed", "requirements", who="requirements-agent")
    assert run["next_step"] == "Ask the user to approve Requirements."
    run = store.record(
        "approval", "approved", "requirements", who="Asha", comment="keep it small"
    )
    assert run["next_step"] == "Start architecture-agent for Architecture."

    context = build_context(start(store, "architecture"), "architecture", None)
    assert "Requirements by Asha" in context
    assert "keep it small" in context
    assert "docs/requirements.md" in context


def test_implementation_task_needs_its_own_approval(store: SdlcStateStore) -> None:
    for stage in ("requirements", "architecture", "design-review", "plan"):
        store.record("approval", "approved", stage, who="Asha")

    with pytest.raises(ValueError, match="T-01 is not approved"):
        start(store, "implementation", task="T-01")

    run = store.record("approval", "approved", "implementation", who="Asha", task="T-01")

    assert run["next_step"] == "Start implementation-agent for Implementation T-01."
    start(store, "implementation", task="T-01")


def test_new_code_makes_an_earlier_review_stale(store: SdlcStateStore) -> None:
    for stage in ("requirements", "architecture", "design-review", "plan"):
        store.record("approval", "approved", stage, who="Asha")
    store.record("agent", "completed", "implementation", who="dev", task="T-01")
    store.record("agent", "completed", "code-review", who="reviewer")
    run = store.record("approval", "approved", "code-review", who="Asha")
    assert run["next_step"] == "Start verification-agent for Verification."

    run = store.record("agent", "completed", "implementation", who="dev", task="T-02")

    assert "start code review" not in run["next_step"]
    assert run["next_step"] == "Start code-review-agent for Code review."
    with pytest.raises(ValueError, match="Code review is not finished"):
        start(store, "verification")


def run_script(store: SdlcStateStore, script: str, *args: str):
    delays = []
    code = run_with_retry(
        store,
        [sys.executable, "-c", script, *args],
        "requirements",
        label="fetch",
        sleep=delays.append,
    )
    return code, len(delays), store.load()["runs"][0]


def test_command_is_retried_after_network_errors(store: SdlcStateStore, tmp_path: Path) -> None:
    script = (
        "import pathlib, sys\n"
        "count = pathlib.Path(sys.argv[1])\n"
        "tries = len(count.read_text()) + 1 if count.exists() else 1\n"
        "count.write_text('x' * tries)\n"
        "if tries < 3: sys.exit(sys.argv[2])\n"
    )

    code, retries, run = run_script(store, script, str(tmp_path / "count"), TRANSIENT_ERRORS[0][1])

    assert (code, retries, run["status"]) == (0, 2, "In progress")
    assert [e["result"] for e in run["events"]] == ["failed", "failed", "completed"]
    report = store.report_path.read_text(encoding="utf-8")
    assert "github.com | Retried |" in report
    assert "github.com | Resolved |" in report


def test_command_permission_error_is_not_retried_and_hides_secrets(
    store: SdlcStateStore,
) -> None:
    script = "import sys; sys.exit('403 Forbidden https://bob:hunter2@host token=abc123')"

    code, retries, run = run_script(store, script)

    assert (code, retries, run["status"]) == (1, 0, "Permission required")
    saved = store.state_path.read_text(encoding="utf-8")
    assert "hunter2" not in saved and "abc123" not in saved
