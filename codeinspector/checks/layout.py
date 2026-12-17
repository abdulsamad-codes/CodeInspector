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
        limit = settings.max_line_length
        rule = "line-length"
        if is_doc:
            limit, rule = settings.max_doc_length, "doc-length"
        if len(line) > limit and not _is_link_only(line):
            message = f"Line has {len(line)} characters (limit {limit})."
            found.append((rule, number, message, "Wrap the line."))
        if line != line.rstrip(" \t"):
            message = "Line ends with spaces."
            hint = "Delete the trailing spaces."
            found.append(("trailing-space", number, message, hint))
    return found


def _is_link_only(line):
    words = line.strip().lstrip("#").split()
    return len(words) == 1 and "://" in words[0]


def statement_problems(file):
    """Return blank line and import problems."""
    lines = file.source.split("\n")
    found = _import_position(file.tree)
    for node, wanted in _spaced_definitions(file.tree):
        found += _blank_lines(lines, (node, wanted))
    for node in ast.walk(file.tree):
        if isinstance(node, ast.Import) and len(node.names) > 1:
            message = "Several modules imported on one line."
            hint = "Write one import per line."
            found.append(("one-import-per-line", node.lineno, message, hint))
    return found


def _spaced_definitions(tree):
    """Yield definitions with the blank lines each needs above it."""
    for node in tree.body:
        if isinstance(node, DEFINITIONS):
            yield node, 2
        if isinstance(node, ast.ClassDef):
            yield from _methods_after_first(node)


def _methods_after_first(node):
    for child in node.body[1:]:
        if isinstance(child, DEFINITIONS):
            yield child, 1


def _blank_lines(lines, spaced):
    node, wanted = spaced
    starts = [node.lineno] + [d.lineno for d in node.decorator_list]
    index = min(starts) - 2
    while index >= 0 and lines[index].lstrip().startswith("#"):
        index -= 1
    blanks = 0
    while index >= 0 and not lines[index].strip():
        index, blanks = index - 1, blanks + 1
    if index < 0 or blanks >= wanted:
        return []
    message = f"Expected {wanted} blank line(s) before '{node.name}'."
    hint = "Add blank lines above the definition."
    return [("blank-lines", node.lineno, message, hint)]


def _import_position(tree):
    found, code_seen = [], False
    for node in tree.body:
        is_import = isinstance(node, (ast.Import, ast.ImportFrom))
        if is_import and code_seen:
            message = "Import is not at the top of the file."
            hint = "Move imports above the other code."
            found.append(("import-position", node.lineno, message, hint))
        code_seen = code_seen or not _may_precede_imports(node)
    return found


def _may_precede_imports(node):
    if isinstance(node, BEFORE_IMPORTS):
        return True
    targets = getattr(node, "targets", [])
    return any(
        isinstance(t, ast.Name) and t.id.startswith("__") for t in targets
    )
