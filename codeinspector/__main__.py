"""Command line entry point: python -m codeinspector <folder>."""

import argparse
import json
import sys
from pathlib import Path

from codeinspector.discovery import InvalidFolderError
from codeinspector.engine import analyze
from codeinspector.export import to_html, to_text
from codeinspector.settings import SettingsError
from codeinspector.share import ShareError, share_report


def main(arguments=None):
    """Check a folder, print the report and return the exit code."""
    options = _parse_options(arguments)
    asked = options.folder is None
    if asked:
        options.folder = _ask_for_folder()
    exit_code = _run(options)
    if asked:
        _pause()
    return exit_code


def _run(options):
    try:
        report = analyze(options.folder)
        _write_files(report, options)
    except (InvalidFolderError, SettingsError, OSError) as error:
        print(error, file=sys.stderr)
        exit_code = 2
    else:
        print(to_text(report), end="")
        _share(report, options)
        exit_code = 0
    return exit_code


def _ask_for_folder():
    """Used on double-click; pasted paths often come with quotes."""
    answer = _read_line("Folder to check: ")
    return Path(answer.strip().strip('"') or ".")


def _pause():
    """Keep a double-clicked window open until the report is read."""
    _read_line("Press Enter to close.")


def _read_line(prompt):
    try:
        answer = input(prompt)
    except (EOFError, KeyboardInterrupt):
        answer = ""
    return answer


def _share(report, options):
    if not options.share:
        return
    try:
        print(f"Report link: {share_report(report, options.server)}")
    except ShareError as error:
        print(error, file=sys.stderr)


def _parse_options(arguments):
    parser = argparse.ArgumentParser(prog="codeinspector")
    parser.add_argument(
        "folder", type=Path, nargs="?", help="project folder to check"
    )
    parser.add_argument("--json", type=Path, help="save the report as JSON")
    parser.add_argument("--html", type=Path, help="save the report as HTML")
    parser.add_argument(
        "--share", action="store_true", help="upload the report, not code"
    )
    parser.add_argument("--server", help="address of the CodeInspector site")
    return parser.parse_args(arguments)


def _write_files(report, options):
    if options.json:
        text = json.dumps(report, indent=2)
        options.json.write_text(text, encoding="utf-8")
    if options.html:
        options.html.write_text(to_html(report), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
