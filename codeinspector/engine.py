"""Run every check on a project and build the report."""

from dataclasses import asdict
from pathlib import Path

from codeinspector.checks import (
    completeness,
    duplicates,
    defensive,
    formatting,
    functions,
    imports,
    naming,
)
from codeinspector.project import load_project
from codeinspector.rules import RULES
from codeinspector.scoring import grade_for, score_report
from codeinspector.settings import load_settings

CHECKS = (
    naming, formatting, functions, completeness, imports, duplicates, defensive
)
REPORT_VERSION = 1


def analyze(root, settings=None):
    """Return the report dictionary for the project in root."""
    project = load_project(root)
    settings = settings or load_settings(project.root)
    findings = _run_checks(project, settings)
    lines = _count_lines(project)
    scores = score_report(findings, (lines, settings.disabled))
    return {
        "version": REPORT_VERSION,
        "name": Path(project.root).resolve().name,
        "files": len(project.parsed),
        "lines": lines or 0,
        "incomplete": not project.parsed or bool(project.failures),
        "disabled": sorted(settings.disabled),
        "findings": [_finding_entry(f) for f in findings],
        "failures": [_failure_entry(project, f) for f in project.failures],
        "scores": scores,
        "grade": grade_for(scores["overall"]),
    }


def _count_lines(project):
    """Total lines, or None when no file could be parsed."""
    total = sum(len(f.source.splitlines()) for f in project.parsed)
    return total if project.parsed else None


def _run_checks(project, settings):
    found = []
    for module in CHECKS:
        found += module.check(project, settings)
    enabled = [f for f in found if f.rule not in settings.disabled]
    return sorted(enabled, key=lambda f: (f.path, f.line or 0, f.rule))


def _finding_entry(finding):
    return {**asdict(finding), "category": RULES[finding.rule].category}


def _failure_entry(project, failure):
    return {
        "path": project.name_of(failure.path),
        "line": failure.line,
        "message": failure.message,
    }
