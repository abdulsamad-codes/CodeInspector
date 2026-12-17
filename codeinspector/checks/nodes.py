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
        pending += _inner_nodes(node)


def _inner_nodes(node):
    return [] if isinstance(node, SCOPES) else ast.iter_child_nodes(node)


def body_without_docstring(node):
    """Return the statements after the docstring, if there is one."""
    start = 1 if ast.get_docstring(node, clean=False) is not None else 0
    return node.body[start:]


def docstring_lines(tree):
    """Return the line numbers covered by docstrings."""
    return {
        line
        for node in ast.walk(tree)
        if _has_docstring(node)
        for line in range(node.body[0].lineno, node.body[0].end_lineno + 1)
    }


def _has_docstring(node):
    owners = (ast.Module, ast.ClassDef, *FUNCTIONS)
    return isinstance(node, owners) and ast.get_docstring(node) is not None
