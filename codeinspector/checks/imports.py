"""Imports whose names are never used."""

import ast

from codeinspector.findings import Finding

IMPORTS = (ast.Import, ast.ImportFrom)


def check(project, settings):
    """Return an unused-import finding for each unused name."""
    return [
        finding
        for file in project.parsed
        if file.path.name != "__init__.py"
        for finding in _unused_in(project.name_of(file.path), file.tree)
    ]


def _unused_in(path, tree):
    used = _used_names(tree)
    return [
        Finding(
            "unused-import",
            path,
            line,
            f"'{name}' is imported but not used.",
            "Remove the import.",
        )
        for name, line in _imported(tree)
        if name not in used
    ]


def _imported(tree):
    """List each bound name; 'import x as x' is a re-export."""
    return [
        (alias.asname or alias.name.split(".")[0], node.lineno)
        for node in filter(_is_checked_import, ast.walk(tree))
        for alias in node.names
        if alias.name != "*" and alias.asname != alias.name
    ]


def _is_checked_import(node):
    is_future = getattr(node, "module", None) == "__future__"
    return isinstance(node, IMPORTS) and not is_future


def _used_names(tree):
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    for text in _quoted_annotations(tree):
        used |= _names_in(text)
    return used | _exported(tree)


def _quoted_annotations(tree):
    return [
        text
        for node in ast.walk(tree)
        for field_name in ("annotation", "returns")
        for text in _strings_in(getattr(node, field_name, None))
    ]


def _strings_in(node):
    children = ast.walk(node) if isinstance(node, ast.AST) else []
    return [
        child.value
        for child in children
        if isinstance(child, ast.Constant) and isinstance(child.value, str)
    ]


def _names_in(text):
    try:
        parsed = ast.parse(text, mode="eval")
    except SyntaxError:
        parsed = ast.Module(body=[], type_ignores=[])
    return {n.id for n in ast.walk(parsed) if isinstance(n, ast.Name)}


def _exported(tree):
    exports = [node for node in tree.body if _sets_all(node)]
    return {name for node in exports for name in _strings_in(node.value)}


def _sets_all(node):
    targets = getattr(node, "targets", [getattr(node, "target", None)])
    return any(getattr(t, "id", None) == "__all__" for t in targets)
