"""The files of one project, ready to be checked."""

from dataclasses import dataclass
from pathlib import Path

from codeinspector.discovery import find_python_files
from codeinspector.parsing import ParsedFile, ParseFailure, parse_files


@dataclass
class Project:
    """A project folder and what could be read from it."""

    root: Path
    parsed: list[ParsedFile]
    failures: list[ParseFailure]

    def name_of(self, path):
        """Return path relative to the project, with forward slashes."""
        return path.relative_to(self.root).as_posix()


def load_project(root):
    """Find and parse the Python files under root."""
    root = Path(root)
    found = find_python_files(root)
    result = parse_files(found.files)
    unreadable = [
        ParseFailure(folder, None, "Could not read folder")
        for folder in found.unreadable
    ]
    return Project(root, result.parsed, result.failures + unreadable)
