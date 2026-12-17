"""PEP 8 layout rules, combining line, token and tree checks."""

from codeinspector.checks import layout, tokens
from codeinspector.findings import findings_in


def check(project, settings):
    """Return the formatting findings for every file."""
    return [
        finding
        for file in project.parsed
        for finding in _check_file((project, file), settings)
    ]


def _check_file(named_file, settings):
    project, file = named_file
    problems = layout.line_problems(file, settings)
    problems += tokens.token_problems(file.source)
    problems += layout.statement_problems(file)
    return findings_in(project.name_of(file.path), problems)
