"""Line lengths, trailing spaces, blank lines and import layout."""

import ast

from codeinspector.checks.nodes import FUNCTIONS, docstring_lines

DEFINITIONS = (*FUNCTIONS, ast.ClassDef)
BEFORE_IMPORTS = (ast.Import, ast.ImportFrom, ast.If, ast.Try, ast.Expr)


def line_problems(file, settings):
    """Return long lines and trailing spaces."""
    documented = docstring_lines(file.tree)
    found = []
    for number, line in enumerate(file.source.split("\n"), start=1):
        is_doc = number in documented or line.lstrip().startswith("#")
        found += _long_line((number, line), _limit_for(is_doc, settings))
        found += _trailing_space((number, line))
    return found


def _limit_for(is_doc, settings):
    code = ("line-length", settings.max_line_length)
    return ("doc-length", settings.max_doc_length) if is_doc else code


def _long_line(numbered, rule_limit):
    number, line = numbered
    rule, limit = rule_limit
    found = []
    if len(line) > limit and not _is_link_only(line):
        message = f"Line has {len(line)} characters (limit {limit})."
        found = [(rule, number, message, "Wrap the line.")]
    return found


def _trailing_space(numbered):
    number, line = numbered
    found = []
    if line != line.rstrip(" \t"):
        hint = "Delete the trailing spaces."
        found = [("trailing-space", number, "Line ends with spaces.", hint)]
    return found


def _is_link_only(line):
    words = line.strip().lstrip("#").split()
    return len(words) == 1 and "://" in words[0]


def statement_problems(file):
    """Return blank line and import problems."""
    lines = file.source.split("\n")
    found = _import_position(file.tree) + _joined_imports(file.tree)
    for node, wanted in _spaced_definitions(file.tree):
        found += _blank_lines(lines, (node, wanted))
    return found


def _joined_imports(tree):
    message = "Several modules imported on one line."
    hint = "Write one import per line."
    return [
        ("one-import-per-line", node.lineno, message, hint)
        for node in ast.walk(tree)
        if isinstance(node, ast.Import) and len(node.names) > 1
    ]


def _spaced_definitions(tree):
    """List definitions with the blank lines each needs above it."""
    top = [(n, 2) for n in tree.body if isinstance(n, DEFINITIONS)]
    methods = [
        (child, 1)
        for node in tree.body
        if isinstance(node, ast.ClassDef)
        for child in node.body[1:]
        if isinstance(child, DEFINITIONS)
    ]
    return top + methods


def _blank_lines(lines, spaced):
    node, wanted = spaced
    starts = [node.lineno] + [d.lineno for d in node.decorator_list]
    index = min(starts) - 2
    while index >= 0 and lines[index].lstrip().startswith("#"):
        index -= 1
    blanks = 0
    while index >= 0 and not lines[index].strip():
        index, blanks = index - 1, blanks + 1
    found = []
    if index >= 0 and blanks < wanted:
        message = f"Expected {wanted} blank line(s) before '{node.name}'."
        hint = "Add blank lines above the definition."
        found = [("blank-lines", node.lineno, message, hint)]
    return found


def _import_position(tree):
    body = tree.body
    code_starts = (
        index
        for index, node in enumerate(body)
        if not _may_precede_imports(node)
    )
    message = "Import is not at the top of the file."
    hint = "Move imports above the other code."
    return [
        ("import-position", node.lineno, message, hint)
        for node in body[next(code_starts, len(body)):]
        if isinstance(node, (ast.Import, ast.ImportFrom))
    ]


def _may_precede_imports(node):
    targets = getattr(node, "targets", [])
    sets_dunder = any(
        isinstance(t, ast.Name) and t.id.startswith("__") for t in targets
    )
    return isinstance(node, BEFORE_IMPORTS) or sets_dunder
