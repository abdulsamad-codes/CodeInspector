"""One problem found in a project."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """A broken rule, where it is and how to fix it."""

    rule: str
    path: str
    line: int | None
    message: str
    suggestion: str


def findings_in(path, problems):
    """Make findings from (rule, line, message, suggestion) rows."""
    return [
        Finding(rule, path, line, message, suggestion)
        for rule, line, message, suggestion in problems
    ]
