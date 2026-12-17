"""Functions that repeat the same code."""

import ast

from codeinspector.checks.nodes import body_without_docstring, functions_in
from codeinspector.findings import Finding

MINIMUM_STATEMENTS = 3


def check(project, settings):
    """Report each later copy of a function body."""
    first_seen = {}
    pairs = [
        (copy, first_seen.setdefault(_shape(copy[1]), copy))
        for copy in _candidates(project)
    ]
    return [
        _duplicate(copy, original)
        for copy, original in pairs
        if original[1] is not copy[1]
    ]


def _candidates(project):
    return [
        (project.name_of(file.path), function)
        for file in project.parsed
        for function in sorted(functions_in(file.tree), key=_line_of)
        if len(body_without_docstring(function)) >= MINIMUM_STATEMENTS
    ]


def _line_of(function):
    return function.lineno


def _shape(function):
    body = body_without_docstring(function)
    return "".join(ast.dump(statement) for statement in body)


def _duplicate(copy, original):
    path, function = copy
    other_path, other = original
    message = (
        f"Function '{function.name}' repeats '{other.name}' "
        f"({other_path}:{other.lineno})."
    )
    hint = "Keep one version and call it from both places."
    line = function.lineno
    return Finding("duplicate-function", path, line, message, hint)
