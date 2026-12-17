"""PEP 8 naming rules."""

import ast
import re

from codeinspector.findings import Finding

MIXED_CASE = re.compile(r"^_*[a-z][a-z0-9_]*[A-Z]")
CAP_WORDS = re.compile(r"^_*[A-Z][a-zA-Z0-9]*$")
MODULE_NAME = re.compile(r"^[a-z0-9_]+$")
FRAMEWORK_NAMES = {"setUp", "tearDown", "setUpClass", "tearDownClass"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
SNAKE_HINT = "Use lowercase words joined by underscores."


def check(project, settings):
    """Return the naming findings for every file."""
    found = _check_modules(project)
    for file in project.parsed:
        found += _check_file(project.name_of(file.path), file.tree)
    return found


def _check_modules(project):
    paths = [file.path.relative_to(project.root) for file in project.parsed]
    packages = {p.parent for p in paths if p.name == "__init__.py"}
    named = [(p, p.stem) for p in paths]
    named += [(folder, folder.name) for folder in packages if folder.name]
    return [
        Finding(
            "module-name",
            path.as_posix(),
            None,
            f"Module or package name '{name}' is not lowercase.",
            SNAKE_HINT,
        )
        for path, name in sorted(named)
        if not MODULE_NAME.match(name)
    ]


def _check_file(path, tree):
    constants = _constant_targets(tree)
    problems = [
        (node.lineno if hasattr(node, "lineno") else None, problem)
        for node in ast.walk(tree)
        if (problem := _problem_with(node, constants))
    ]
    return [
        Finding(rule, path, line, message, hint)
        for line, (rule, message, hint) in problems
    ]


def _constant_targets(tree):
    """Return the module-level names that are bound to literals."""
    return {
        target
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.value, ast.Constant)
        for target in node.targets
    }


def _problem_with(node, constants):
    problem = None
    if isinstance(node, FUNCTIONS):
        problem = _function_problem(node.name)
    elif isinstance(node, ast.ClassDef):
        problem = _class_problem(node.name)
    elif isinstance(node, ast.arg):
        problem = _mixed("argument-name", node.arg)
    elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
        rule = "constant-name" if node in constants else "variable-name"
        problem = _mixed(rule, node.id)
    return problem


def _function_problem(name):
    is_special = name.startswith("__") and name.endswith("__")
    is_fine = name == name.lower() or is_special or name in FRAMEWORK_NAMES
    message = f"Function name '{name}' is not snake_case."
    return None if is_fine else ("function-name", message, SNAKE_HINT)


def _class_problem(name):
    message = f"Class name '{name}' is not CapWords."
    hint = "Start each word with a capital letter."
    return None if CAP_WORDS.match(name) else ("class-name", message, hint)


def _mixed(rule, name):
    hint = SNAKE_HINT
    if rule == "constant-name":
        hint = "Write constants in UPPER_SNAKE_CASE."
    problem = rule, f"Name '{name}' uses mixed case.", hint
    return problem if MIXED_CASE.match(name) else None
