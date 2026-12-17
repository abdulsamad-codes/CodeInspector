"""Turn findings into scores with a calculation anyone can redo."""

import math

from codeinspector.rules import CATEGORIES, RULES

SMALLEST_SIZE = 100
GRADES = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F"))


def category_score(penalty, lines):
    """100 minus the penalty points per 100 lines, rounded down."""
    per_hundred = penalty * 100 / max(lines, SMALLEST_SIZE)
    return max(0, math.floor(100 - per_hundred))


def grade_for(score):
    """Return the letter for a score, or None without a score."""
    reached = (
        letter
        for limit, letter in GRADES
        if score is not None and score >= limit
    )
    return next(reached, None)


def score_report(findings, context):
    """Score each category that has at least one enabled rule."""
    scores = {
        category: _entry(findings, (category, context))
        for category in CATEGORIES
    }
    values = [entry["score"] for entry in scores.values() if entry]
    overall = sum(values) // len(values) if values else None
    return {**scores, "overall": overall}


def _entry(findings, scope):
    category, (lines, disabled) = scope
    entry = None
    if lines is not None and _is_enabled(category, disabled):
        points = _penalty(findings, category)
        score = category_score(points, lines)
        entry = {"score": score, "penalty": points, "lines": lines}
    return entry


def _is_enabled(category, disabled):
    return any(
        rule.category == category and rule.rule_id not in disabled
        for rule in RULES.values()
    )


def _penalty(findings, category):
    return sum(
        RULES[finding.rule].weight
        for finding in findings
        if RULES[finding.rule].category == category
    )
