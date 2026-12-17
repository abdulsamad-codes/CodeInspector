"""Read and parse Python files without running them."""

import ast
import tokenize
import warnings
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ParsedFile:
    """The source text and syntax tree of one file."""

    path: Path
    source: str
    tree: ast.Module


@dataclass
class ParseFailure:
    """A file that could not be checked, and why."""

    path: Path
    line: int | None
    message: str


@dataclass
class ParseResult:
    """The files that were parsed, and the ones that could not be."""

    parsed: list[ParsedFile] = field(default_factory=list)
    failures: list[ParseFailure] = field(default_factory=list)


def parse_files(paths):
    """Parse each file in paths."""
    result = ParseResult()
    for path in paths:
        _add_file(path, result)
    return result


def _add_file(path, result):
    try:
        result.parsed.append(_parse_file(path))
    except SyntaxError as error:
        message = f"Syntax error: {error.msg}"
        result.failures.append(ParseFailure(path, error.lineno, message))
    except (OSError, ValueError) as error:
        message = f"Could not read: {error}"
        result.failures.append(ParseFailure(path, None, message))
    except (RecursionError, MemoryError):
        message = "Too complex to parse"
        result.failures.append(ParseFailure(path, None, message))


def _parse_file(path):
    with tokenize.open(path) as file:
        source = file.read()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tree = ast.parse(source, filename=str(path))
    return ParsedFile(path, source, tree)
