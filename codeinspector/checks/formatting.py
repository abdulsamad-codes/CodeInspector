"""PEP 8 layout rules, combining line, token and tree checks."""

from codeinspector.checks import layout, tokens
from codeinspector.findings import Finding


def check(project, settings):
    """Return the formatting findings for every file."""
    found = []
    for file in project.parsed:
        problems = layout.line_problems(file, settings)
        problems += tokens.token_problems(file.source)
        problems += layout.statement_problems(file)
        path = project.name_of(file.path)
        found += [
            Finding(rule, path, line, message, hint)
            for rule, line, message, hint in problems
        ]
    return found
