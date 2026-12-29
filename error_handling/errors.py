"""Every error type the workflow knows, and the messages that identify each one."""

import re

_HTTP = r"(?:http|status(?: code)?|error)[\s/.:\d]{0,8}\b"

# Not retried: the user has to grant access or supply a valid credential.
PERMISSION_ERRORS = {
    "permission": [
        r"permission denied",
        r"access ?(is )?denied",
        r"not authorized",
        r"forbidden",
        r"not granted",
        r"blocked by policy",
        r"insufficient permissions?",
        r"\bEACCES\b",
        _HTTP + "403",
    ],
    "authentication": [
        r"authentication failed",
        r"unauthorized",
        r"could not read username",
        r"invalid (token|credentials)",
        r"bad credentials",
        r"(token|credentials|session) (has )?expired",
        _HTTP + "401",
    ],
}

# Retried automatically: the same request can succeed a little later.
TRANSIENT_ERRORS = {
    "rate-limit": [r"rate limit", r"too many requests", _HTTP + "429"],
    "timeout": [r"timed? ?out"],
    "network": [
        r"could not resolve (host|proxy)",
        r"connection (refused|reset|closed)",
        r"network is unreachable",
        r"network error",
        r"failed to connect",
        r"unknown ?host",
        r"name resolution",
    ],
    "service-unavailable": [
        r"service (is )?unavailable",
        r"server is not (currently )?available",
        r"bad gateway",
        _HTTP + "50[234]",
    ],
    "agent-failure": [
        r"agent (execution )?(failed|terminated|crashed)",
        r"could(n't| not) pick a model",
    ],
}

# Not retried: something has to be fixed first.
OTHER_ERRORS = ("invalid-input", "invalid-output", "validation", "file-access", "other")

ERROR_TYPES = tuple(PERMISSION_ERRORS) + tuple(TRANSIENT_ERRORS) + OTHER_ERRORS

# Checked in order: a failed test or a permission failure must never look transient.
_CHECKS = [("validation", [r"there are test failures", r"tests? failed", r"assertion"])]
_CHECKS += list(PERMISSION_ERRORS.items()) + list(TRANSIENT_ERRORS.items())


def classify_error(message: str) -> str:
    for error_type, patterns in _CHECKS:
        if any(re.search(pattern, message, re.IGNORECASE) for pattern in patterns):
            return error_type
    return "other"


def redact(text: str) -> str:
    """Remove credentials before a message is written to the audit log."""
    text = re.sub(r"://[^/\s@]+@", "://***@", text)
    return re.sub(
        r"(?i)((?:token|password|secret|api[-_]?key|authorization)\w*\s*[:=]\s*"
        r"(?:(?:bearer|basic)\s+)?)\S+",
        r"\1***",
        text,
    )


def failure_reason(output: str, code: int) -> str:
    """Pick the most telling line of a failed command's output."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    telling = [line for line in lines if classify_error(line) != "other"]
    line = (telling or lines or ["no output"])[-1]
    return "exit {}: {}".format(code, redact(line)[:200])
