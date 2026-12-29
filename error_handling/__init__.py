"""Error handling shared by the SDLC agents and the orchestrator."""

from .errors import (
    ERROR_TYPES,
    PERMISSION_ERRORS,
    TRANSIENT_ERRORS,
    classify_error,
    failure_reason,
    redact,
)
from .recovery import RETRY_DELAYS, can_retry, recovery, retry_command

__all__ = [
    "ERROR_TYPES",
    "PERMISSION_ERRORS",
    "RETRY_DELAYS",
    "TRANSIENT_ERRORS",
    "can_retry",
    "classify_error",
    "failure_reason",
    "recovery",
    "redact",
    "retry_command",
]
