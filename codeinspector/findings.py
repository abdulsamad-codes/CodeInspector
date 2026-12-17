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
