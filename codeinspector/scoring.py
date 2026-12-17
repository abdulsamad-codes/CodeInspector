"""Turn findings into scores with a calculation anyone can redo."""

from codeinspector.rules import CATEGORIES, RULES

SMALLEST_SIZE = 100
GRADES = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "F"))


def category_score(penalty, lines):
    """100 minus the penalty points per 100 lines of code."""
    per_hundred = penalty * 100 / max(lines, SMALLEST_SIZE)
    return max(0, round(100 - per_hundred))


def grade_for(score):
    """Return the letter for a score, or None without a score."""
    if score is None:
        return None
    return next(letter for limit, letter in GRADES if score >= limit)


def score_report(findings, context):
    """Score each category that has at least one enabled rule."""
    lines, disabled = context
    scores = {}
    for category in CATEGORIES:
        scores[category] = None
        if lines is not None and _is_enabled(category, disabled):
            points = _penalty(findings, category)
            score = category_score(points, lines)
            entry = {"score": score, "penalty": points, "lines": lines}
            scores[category] = entry
    values = [entry["score"] for entry in scores.values() if entry]
    overall = round(sum(values) / len(values)) if values else None
    return {**scores, "overall": overall}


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
