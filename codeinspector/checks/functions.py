"""Course rules about functions and loops."""

import ast

from codeinspector.checks.nodes import SCOPES, functions_in, own_nodes
from codeinspector.findings import findings_in

BLOCK_FIELDS = ("body", "orelse", "finalbody", "handlers", "cases")


def check(project, settings):
    """Return the course rule findings for every file."""
    return [
        finding
        for file in project.parsed
        for finding in findings_in(
            project.name_of(file.path), _file_problems(file.tree, settings)
        )
    ]


def _file_problems(tree, settings):
    found = _loop_control(tree)
    for function in functions_in(tree):
        found += _function_problems(function, settings)
    return found


def _loop_control(tree):
    hint = "Use the loop condition or a helper function instead."
    return [
        (
            "loop-control",
            node.lineno,
            f"'{type(node).__name__.lower()}' changes the loop flow.",
            hint,
        )
        for node in ast.walk(tree)
        if isinstance(node, (ast.Break, ast.Continue))
    ]


def _function_problems(function, settings):
    found = _length(function, settings) + _depth(function, settings)
    found += _parameters(function, settings) + _returns(function)
    return found + _recursion(function)


def _length(function, settings):
    size = function.end_lineno - function.lineno + 1
    found = []
    if size > settings.max_function_lines:
        message = (
            f"Function '{function.name}' has {size} lines "
            f"(limit {settings.max_function_lines})."
        )
        hint = "Move a part into its own function."
        found = [("function-length", function.lineno, message, hint)]
    return found


def _depth(function, settings):
    depth = nesting_depth(function)
    found = []
    if depth > settings.max_depth:
        message = (
            f"Function '{function.name}' nests {depth} levels "
            f"(limit {settings.max_depth})."
        )
        hint = "Extract the inner block or return early."
        found = [("nesting-depth", function.lineno, message, hint)]
    return found


def nesting_depth(function):
    """Return the deepest block level; the function body is level 1."""
    pending = [(statement, 1) for statement in function.body]
    deepest = 1
    while pending:
        node, depth = pending.pop()
        deepest = max(deepest, depth)
        pending += _children(node, depth)
    return deepest


def _children(node, depth):
    """Statements inside node's blocks; nested scopes count alone."""
    fields = () if isinstance(node, SCOPES) else BLOCK_FIELDS
    return [
        placed
        for name in fields
        for child in getattr(node, name, [])
        for placed in _placed(child, depth + _step(node, name))
    ]


def _step(node, name):
    """An elif stays on the level of its if."""
    block = getattr(node, name)
    is_elif = (
        name == "orelse"
        and isinstance(node, ast.If)
        and len(block) == 1
        and isinstance(block[0], ast.If)
        and block[0].col_offset == node.col_offset
    )
    return 0 if is_elif else 1


def _placed(child, depth):
    """Except and case clauses hold statements at their own level."""
    holds = isinstance(child, (ast.ExceptHandler, ast.match_case))
    statements = child.body if holds else [child]
    return [(statement, depth) for statement in statements]


def _parameters(function, settings):
    arguments = function.args
    listed = arguments.posonlyargs + arguments.args + arguments.kwonlyargs
    listed += [a for a in (arguments.vararg, arguments.kwarg) if a]
    if listed and listed[0].arg in ("self", "cls"):
        listed = listed[1:]
    found = []
    if len(listed) > settings.max_parameters:
        message = (
            f"Function '{function.name}' takes {len(listed)} parameters "
            f"(limit {settings.max_parameters})."
        )
        hint = "Group related values into one object."
        found = [("parameter-count", function.lineno, message, hint)]
    return found


def _returns(function):
    count = sum(isinstance(n, ast.Return) for n in own_nodes(function))
    found = []
    if count > 1:
        message = f"Function '{function.name}' has {count} return statements."
        hint = "Store the result and return it once."
        found = [("multiple-returns", function.lineno, message, hint)]
    return found


def _recursion(function):
    nodes = list(own_nodes(function))
    tails = {n.value for n in nodes if isinstance(n, ast.Return)}
    return [
        _self_call(function.name, (node, node in tails))
        for node in nodes
        if isinstance(node, ast.Call) and _calls_itself(node, function.name)
    ]


def _self_call(name, call):
    node, is_tail = call
    kind = "a tail call" if is_tail else "recursion"
    message = f"Function '{name}' calls itself ({kind})."
    hint = "Use a loop instead; Python keeps every call."
    return "recursion", node.lineno, message, hint


def _calls_itself(call, name):
    target = call.func
    is_plain = isinstance(target, ast.Name) and target.id == name
    is_method = (
        isinstance(target, ast.Attribute)
        and target.attr == name
        and isinstance(target.value, ast.Name)
        and target.value.id in ("self", "cls")
    )
    return is_plain or is_method
