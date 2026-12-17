"""Missing README or tests, and functions with no code."""

import ast

from codeinspector.checks.nodes import body_without_docstring, functions_in
from codeinspector.findings import Finding

READMES = {"readme", "readme.md", "readme.rst", "readme.txt"}


def check(project, settings):
    """Return the completeness findings for the project."""
    found = _missing_files(project)
    for file in project.parsed:
        path = project.name_of(file.path)
        found += [
            _empty(path, function)
            for function in functions_in(file.tree)
            if _is_empty(function)
        ]
    return found


def _missing_files(project):
    found = []
    if not any(p.name.lower() in READMES for p in project.root.iterdir()):
        message = "The project has no README file."
        hint = "Add README.md saying what it does and how to run it."
        found.append(Finding("missing-readme", ".", None, message, hint))
    paths = [f.path for f in project.parsed + project.failures]
    if not any(_is_test(path.name) for path in paths):
        message = "No test files were found."
        hint = "Add files named test_*.py or *_test.py."
        found.append(Finding("missing-tests", ".", None, message, hint))
    return found


def _is_test(name):
    name = name.lower()
    is_named = name.startswith("test_") or name.endswith("_test.py")
    return name.endswith(".py") and is_named


def _is_empty(function):
    marks = [ast.unparse(d) for d in function.decorator_list]
    is_contract = any("abstract" in m or "overload" in m for m in marks)
    body = body_without_docstring(function)
    return not is_contract and all(_does_nothing(s) for s in body)


def _does_nothing(statement):
    value = getattr(statement, "value", None)
    is_ellipsis = (
        isinstance(statement, ast.Expr)
        and isinstance(value, ast.Constant)
        and value.value is ...
    )
    return isinstance(statement, ast.Pass) or is_ellipsis


def _empty(path, function):
    message = f"Function '{function.name}' is empty."
    hint = "Write its code or remove it."
    return Finding("empty-function", path, function.lineno, message, hint)
