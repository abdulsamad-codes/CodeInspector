"""Functions that repeat the same code."""

import ast

from codeinspector.checks.nodes import body_without_docstring, functions_in
from codeinspector.findings import Finding

MINIMUM_STATEMENTS = 3


def check(project, settings):
    """Report each later copy of a function body."""
    first_seen, found = {}, []
    for path, function in _candidates(project):
        key = _shape(function)
        original = first_seen.setdefault(key, (path, function))
        if original[1] is not function:
            found.append(_duplicate((path, function), original))
    return found


def _candidates(project):
    for file in project.parsed:
        path = project.name_of(file.path)
        ordered = sorted(functions_in(file.tree), key=lambda f: f.lineno)
        for function in ordered:
            if len(body_without_docstring(function)) >= MINIMUM_STATEMENTS:
                yield path, function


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
