"""The limits and switches that control the checks."""

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

from codeinspector.rules import RULES

SETTINGS_FILE = "codeinspector.toml"


class SettingsError(Exception):
    """The settings file cannot be used."""


@dataclass(frozen=True)
class Settings:
    """Disabled rules and the configurable limits."""

    disabled: frozenset[str] = frozenset()
    max_line_length: int = 79
    max_doc_length: int = 72
    max_function_lines: int = 20
    max_depth: int = 2
    max_parameters: int = 2


def load_settings(root):
    """Read codeinspector.toml from the project, if it has one."""
    path = Path(root) / SETTINGS_FILE
    values = _read(path) if path.is_file() else {}
    known = {item.name for item in fields(Settings)}
    for item in values.items():
        _validate(item, known)
    if "disabled" in values:
        values["disabled"] = frozenset(values["disabled"])
    return Settings(**values)


def _read(path):
    try:
        return tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        raise SettingsError(f"Cannot read {SETTINGS_FILE}: {error}")


def _validate(item, known):
    name, value = item
    if name not in known:
        raise SettingsError(f"Unknown setting: {name}")
    if name == "disabled":
        _validate_disabled(value)
    elif type(value) is not int or value < 1:
        raise SettingsError(f"{name} must be a whole number above 0")


def _validate_disabled(value):
    is_names = isinstance(value, list) and all(
        isinstance(item, str) for item in value
    )
    if not is_names:
        raise SettingsError("disabled must be a list of rule names")
    unknown = sorted(set(value) - set(RULES))
    if unknown:
        raise SettingsError(f"Unknown rule: {', '.join(unknown)}")
