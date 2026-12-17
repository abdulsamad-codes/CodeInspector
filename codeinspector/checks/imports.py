"""Imports whose names are never used."""

import ast

from codeinspector.findings import Finding

IMPORTS = (ast.Import, ast.ImportFrom)


def check(project, settings):
    """Return an unused-import finding for each unused name."""
    found = []
    for file in project.parsed:
        if file.path.name != "__init__.py":
            path = project.name_of(file.path)
            found += _unused_in(path, file.tree)
    return found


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
    """Yield each bound name; 'import x as x' is a re-export."""
    for node in filter(_is_checked_import, ast.walk(tree)):
        for alias in node.names:
            if alias.name != "*" and alias.asname != alias.name:
                name = alias.asname or alias.name.split(".")[0]
                yield name, node.lineno


def _is_checked_import(node):
    is_future = getattr(node, "module", None) == "__future__"
    return isinstance(node, IMPORTS) and not is_future


def _used_names(tree):
    used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    for text in _quoted_annotations(tree):
        used |= _names_in(text)
    return used | _exported(tree)


def _quoted_annotations(tree):
    for node in ast.walk(tree):
        for field_name in ("annotation", "returns"):
            annotation = getattr(node, field_name, None)
            if isinstance(annotation, ast.AST):
                yield from _strings_in(annotation)


def _strings_in(node):
    return [
        child.value
        for child in ast.walk(node)
        if isinstance(child, ast.Constant) and isinstance(child.value, str)
    ]


def _names_in(text):
    try:
        parsed = ast.parse(text, mode="eval")
    except SyntaxError:
        parsed = ast.Module(body=[], type_ignores=[])
    return {n.id for n in ast.walk(parsed) if isinstance(n, ast.Name)}


def _exported(tree):
    names = set()
    for node in tree.body:
        targets = getattr(node, "targets", [getattr(node, "target", None)])
        if any(getattr(t, "id", None) == "__all__" for t in targets):
            names.update(_strings_in(node.value))
    return names
