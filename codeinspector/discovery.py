"""Find the Python files inside a project folder."""

import os
from dataclasses import dataclass, field
from pathlib import Path

SKIPPED_FOLDERS = {
    ".git", ".claude", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".ruff_cache", ".mypy_cache", "node_modules", "build", "dist",
}
SKIPPED_SUFFIX = ".egg-info"
JUNCTION_TAG = 0xA0000003


class InvalidFolderError(Exception):
    """The given path is not a folder that can be scanned."""


@dataclass
class DiscoveryResult:
    """Python files found and folders that could not be read."""

    files: list[Path] = field(default_factory=list)
    unreadable: list[Path] = field(default_factory=list)


def find_python_files(root):
    """Return the Python files under root, without following links."""
    if not os.path.isdir(root):
        raise InvalidFolderError(f"Not a folder: {root}")
    result = DiscoveryResult()
    pending = [Path(root)]
    while pending:
        _scan_folder(pending, result)
    result.files.sort(key=Path.as_posix)
    result.unreadable.sort(key=Path.as_posix)
    return result


def _scan_folder(pending, result):
    folder = pending.pop()
    try:
        entries = _list_entries(folder)
    except OSError:
        entries = []
        result.unreadable.append(folder)
    for entry in entries:
        _sort_entry(entry, (pending, result))


def _list_entries(folder):
    with os.scandir(folder) as entries:
        return list(entries)


def _sort_entry(entry, found):
    pending, result = found
    path = Path(entry.path)
    if _is_link(entry):
        return
    if entry.is_dir() and not _is_excluded(entry.name):
        pending.append(path)
    elif entry.is_file() and path.suffix.lower() == ".py":
        result.files.append(path)


def _is_link(entry):
    info = entry.stat(follow_symlinks=False)
    is_junction = getattr(info, "st_reparse_tag", 0) == JUNCTION_TAG
    return is_junction or entry.is_symlink()


def _is_excluded(folder_name):
    is_listed = folder_name in SKIPPED_FOLDERS
    return is_listed or folder_name.endswith(SKIPPED_SUFFIX)
