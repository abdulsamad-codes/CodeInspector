"""Small helpers for walking syntax trees."""

import ast

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPES = (*FUNCTIONS, ast.ClassDef, ast.Lambda)


def functions_in(tree):
    """Return every function and method in the tree."""
    return [node for node in ast.walk(tree) if isinstance(node, FUNCTIONS)]


def own_nodes(function):
    """Yield the nodes of a function, leaving out nested scopes."""
    pending = list(function.body)
    while pending:
        node = pending.pop()
        yield node
        if not isinstance(node, SCOPES):
            pending += ast.iter_child_nodes(node)


def body_without_docstring(node):
    """Return the statements after the docstring, if there is one."""
    start = 1 if ast.get_docstring(node, clean=False) is not None else 0
    return node.body[start:]


def docstring_lines(tree):
    """Return the line numbers covered by docstrings."""
    owners = (ast.Module, ast.ClassDef, *FUNCTIONS)
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, owners) and ast.get_docstring(node) is not None:
            first = node.body[0]
            lines.update(range(first.lineno, first.end_lineno + 1))
    return lines
