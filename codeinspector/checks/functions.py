"""Course rules about functions and loops."""

import ast

from codeinspector.checks.nodes import functions_in, own_nodes
from codeinspector.findings import Finding

BLOCK_FIELDS = ("body", "orelse", "finalbody", "handlers", "cases")


def check(project, settings):
    """Return the course rule findings for every file."""
    found = []
    for file in project.parsed:
        problems = _loop_control(file.tree)
        for function in functions_in(file.tree):
            problems += _function_problems(function, settings)
        path = project.name_of(file.path)
        found += [
            Finding(rule, path, line, message, hint)
            for rule, line, message, hint in problems
        ]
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
    if size <= settings.max_function_lines:
        return []
    message = (
        f"Function '{function.name}' has {size} lines "
        f"(limit {settings.max_function_lines})."
    )
    hint = "Move a part into its own function."
    return [("function-length", function.lineno, message, hint)]


def _depth(function, settings):
    depth = nesting_depth(function)
    if depth <= settings.max_depth:
        return []
    message = (
        f"Function '{function.name}' nests {depth} levels "
        f"(limit {settings.max_depth})."
    )
    hint = "Extract the inner block or return early."
    return [("nesting-depth", function.lineno, message, hint)]


def nesting_depth(function):
    """Return the deepest block level; the function body is level 1."""
    pending = [(statement, 1) for statement in function.body]
    deepest = 1
    while pending:
        node, depth = pending.pop()
        deepest = max(deepest, depth)
        if not isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            pending += _children(node, depth)
    return deepest


def _children(node, depth):
    found = []
    for name in BLOCK_FIELDS:
        block = getattr(node, name, [])
        step = 0 if _is_elif(node, block, name) else 1
        for child in block:
            found += _placed(child, depth + step)
    return found


def _placed(child, depth):
    """Except and case clauses hold statements at their own level."""
    if isinstance(child, (ast.ExceptHandler, ast.match_case)):
        return [(statement, depth) for statement in child.body]
    return [(child, depth)]


def _is_elif(node, block, name):
    if name != "orelse" or not isinstance(node, ast.If) or len(block) != 1:
        return False
    child = block[0]
    return isinstance(child, ast.If) and child.col_offset == node.col_offset


def _parameters(function, settings):
    arguments = function.args
    listed = arguments.posonlyargs + arguments.args + arguments.kwonlyargs
    listed += [a for a in (arguments.vararg, arguments.kwarg) if a]
    if listed and listed[0].arg in ("self", "cls"):
        listed = listed[1:]
    if len(listed) <= settings.max_parameters:
        return []
    message = (
        f"Function '{function.name}' takes {len(listed)} parameters "
        f"(limit {settings.max_parameters})."
    )
    hint = "Group related values into one object."
    return [("parameter-count", function.lineno, message, hint)]


def _returns(function):
    count = sum(isinstance(n, ast.Return) for n in own_nodes(function))
    if count <= 1:
        return []
    message = f"Function '{function.name}' has {count} return statements."
    hint = "Store the result and return it once."
    return [("multiple-returns", function.lineno, message, hint)]


def _recursion(function):
    nodes = list(own_nodes(function))
    tails = {n.value for n in nodes if isinstance(n, ast.Return)}
    found = []
    for node in nodes:
        if isinstance(node, ast.Call) and _calls_itself(node, function.name):
            kind = "a tail call" if node in tails else "recursion"
            message = f"Function '{function.name}' calls itself ({kind})."
            hint = "Use a loop instead; Python keeps every call."
            found.append(("recursion", node.lineno, message, hint))
    return found


def _calls_itself(call, name):
    target = call.func
    if isinstance(target, ast.Name):
        return target.id == name
    if not isinstance(target, ast.Attribute) or target.attr != name:
        return False
    owner = target.value
    return isinstance(owner, ast.Name) and owner.id in ("self", "cls")
