"""Command line entry point: python -m codeinspector <folder>."""

import argparse
import sys
from pathlib import Path

from codeinspector.discovery import InvalidFolderError, find_python_files
from codeinspector.parsing import parse_files


def main(arguments=None):
    """List and parse the Python files in a folder; return the exit code."""
    root = _parse_folder(arguments)
    try:
        result = find_python_files(root)
    except InvalidFolderError as error:
        print(error, file=sys.stderr)
        exit_code = 2
    else:
        _print_result(root, result)
        _print_failures(root, parse_files(result.files).failures)
        exit_code = 0
    return exit_code


def _parse_folder(arguments):
    parser = argparse.ArgumentParser(prog="codeinspector")
    parser.add_argument("folder", type=Path, help="project folder to check")
    return parser.parse_args(arguments).folder


def _print_result(root, result):
    for path in result.files:
        print(path.relative_to(root).as_posix())
    for folder in result.unreadable:
        print(f"Could not read folder: {folder}", file=sys.stderr)


def _print_failures(root, failures):
    for failure in failures:
        name = failure.path.relative_to(root).as_posix()
        place = name if failure.line is None else f"{name}:{failure.line}"
        print(f"{place}: {failure.message}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
