"""The limits and switches that control the checks."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Disabled rules and the configurable limits."""

    disabled: frozenset[str] = frozenset()
    max_line_length: int = 79
    max_doc_length: int = 72
    max_function_lines: int = 20
    max_depth: int = 2
    max_parameters: int = 2
