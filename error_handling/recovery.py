"""What to do about each error: retry it, ask for permission, or stop."""

import random
import shutil
import subprocess
import time
from typing import Any, Callable, Dict, List, Tuple

from .errors import PERMISSION_ERRORS, TRANSIENT_ERRORS, classify_error, failure_reason

RETRY_DELAYS = (5, 15, 45)  # seconds before each of the allowed retries

Problem = Dict[str, Any]


def can_retry(problem: Problem) -> bool:
    return (
        problem.get("error_type") in TRANSIENT_ERRORS
        and problem.get("attempt", 1) <= len(RETRY_DELAYS)
    )


def recovery(problem: Problem, where: str) -> Tuple[str, str]:
    """Return the run status and next action for a failed step."""
    error_type = problem.get("error_type")
    if error_type in PERMISSION_ERRORS:
        return "Permission required", (
            "Tell the user that permission is required for {}. After they grant it, "
            "record `resolve` and start the step again.".format(where)
        )
    if can_retry(problem):
        attempt = problem.get("attempt", 1)
        return "Retry pending", "Wait {}s, then retry {} for {} (retry {} of {}).".format(
            RETRY_DELAYS[attempt - 1], problem["who"], where, attempt, len(RETRY_DELAYS)
        )
    if error_type in TRANSIENT_ERRORS:
        return "Stopped", (
            "All {} retries failed for {}. Ask the user how to proceed, then record "
            "`resolve`.".format(len(RETRY_DELAYS), where)
        )
    return "Stopped", "Ask the user to help fix the problem at {}, then record `resolve`.".format(
        where
    )


def retry_command(
    command: List[str],
    where: str,
    on_success: Callable[[], Any],
    on_failure: Callable[[str, str], Problem],
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    """Run a command that is safe to repeat, retrying only transient failures.

    ``on_failure(reason, error_type)`` records the failure and returns it with
    its attempt number.
    """
    executable = shutil.which(command[0]) or command[0]
    while True:
        try:
            done = subprocess.run(
                [executable] + command[1:], capture_output=True, text=True, errors="replace"
            )
            code, output = done.returncode, done.stdout + done.stderr
        except OSError as error:
            code, output = 127, str(error)
        print(output, end="")
        if code == 0:
            on_success()
            return 0
        problem = on_failure(failure_reason(output, code), classify_error(output))
        if not can_retry(problem):
            print("{}: {}".format(*recovery(problem, where)))
            return code
        delay = RETRY_DELAYS[problem["attempt"] - 1]
        print(
            "Transient {} error; retry {} of {} in {}s.".format(
                problem["error_type"], problem["attempt"], len(RETRY_DELAYS), delay
            )
        )
        sleep(delay + random.random())
