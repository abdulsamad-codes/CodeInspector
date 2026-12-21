"""Conservative checks for input validation and failure handling."""

import ast

from codeinspector.checks.nodes import functions_in
from codeinspector.findings import Finding


def check(project, settings):
    """Return warnings for common defensive-programming gaps."""
    found = []
    for file in project.parsed:
        path = project.name_of(file.path)
        parents = _parents(file.tree)
        found += _exception_findings(file.tree, path)
        found += _input_findings(file.tree, path, parents)
        found += _default_findings(file.tree, path)
    return found


def _parents(tree):
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    return parents


def _exception_findings(tree, path):
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.ExceptHandler):
            continue
        if node.type is None:
            found.append(Finding(
                "bare-except", path, node.lineno,
                "A bare except catches every error, including system exits.",
                "Catch the specific exception types the code can recover from.",
            ))
        if node.body and all(isinstance(statement, ast.Pass) for statement in node.body):
            found.append(Finding(
                "except-pass", path, node.lineno,
                "The exception is caught and then silently ignored.",
                "Log it, return a safe result, or explain why ignoring it is safe.",
            ))
    return found


def _input_findings(tree, path, parents):
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not _named(node.func, "input"):
            continue
        parent = parents.get(node)
        if isinstance(parent, ast.Call) and _named(parent.func, {"int", "float", "bool"}):
            if not _inside_try(node, parents):
                found.append(Finding(
                    "conversion-without-guard", path, node.lineno,
                    "User input is converted without handling invalid values.",
                    "Wrap the conversion in try/except (for example ValueError) and show a useful message.",
                ))
        else:
            found.append(Finding(
                "raw-input", path, node.lineno,
                "input() returns unchecked text from the user.",
                "Validate the value and convert it to the required type before using it.",
            ))
    return found


def _inside_try(node, parents):
    current = parents.get(node)
    while current is not None:
        if isinstance(current, ast.Try):
            return True
        current = parents.get(current)
    return False


def _default_findings(tree, path):
    found = []
    for function in functions_in(tree):
        defaults = [*function.args.defaults, *(d for d in function.args.kw_defaults if d)]
        for default in defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                found.append(Finding(
                    "mutable-default", path, function.lineno,
                    f"Function '{function.name}' uses a mutable default parameter.",
                    "Use None as the default and create the list, dictionary, or set inside the function.",
                ))
                break
    return found


def _named(node, names):
    names = {names} if isinstance(names, str) else names
    return isinstance(node, ast.Name) and node.id in names
