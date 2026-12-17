"""Command line entry point: python -m codeinspector <folder>."""

import argparse
import json
import sys
from pathlib import Path

from codeinspector.discovery import InvalidFolderError
from codeinspector.engine import analyze
from codeinspector.export import to_html, to_text
from codeinspector.settings import SettingsError


def main(arguments=None):
    """Check a folder, print the report and return the exit code."""
    options = _parse_options(arguments)
    try:
        report = analyze(options.folder)
        _write_files(report, options)
    except (InvalidFolderError, SettingsError, OSError) as error:
        print(error, file=sys.stderr)
        exit_code = 2
    else:
        print(to_text(report), end="")
        exit_code = 0
    return exit_code


def _parse_options(arguments):
    parser = argparse.ArgumentParser(prog="codeinspector")
    parser.add_argument("folder", type=Path, help="project folder to check")
    parser.add_argument("--json", type=Path, help="save the report as JSON")
    parser.add_argument("--html", type=Path, help="save the report as HTML")
    return parser.parse_args(arguments)


def _write_files(report, options):
    if options.json:
        text = json.dumps(report, indent=2)
        options.json.write_text(text, encoding="utf-8")
    if options.html:
        options.html.write_text(to_html(report), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
