"""Every rule, its category, its weight and its PEP 8 section."""

from dataclasses import dataclass

CATEGORIES = {
    "pep8": "PEP 8",
    "course": "Course rules",
    "completeness": "Completeness",
}
WEIGHTS = {"pep8": 1, "course": 3, "completeness": 5}


@dataclass(frozen=True)
class Rule:
    """One check the tool performs."""

    rule_id: str
    category: str
    title: str
    weight: int
    pep8_anchor: str | None


PEP8_RULES = [
    ("function-name", "Function names", "function-and-variable-names"),
    ("class-name", "Class names", "class-names"),
    ("variable-name", "Variable names", "function-and-variable-names"),
    ("argument-name", "Argument names", "function-and-method-arguments"),
    ("constant-name", "Constant names", "constants"),
    ("module-name", "Module names", "package-and-module-names"),
    ("indent-width", "Indentation", "indentation"),
    ("line-length", "Code line length", "maximum-line-length"),
    ("doc-length", "Comment line length", "maximum-line-length"),
    ("trailing-space", "Trailing spaces", "other-recommendations"),
    ("space-before-punctuation", "Extra spaces", "pet-peeves"),
    ("blank-lines", "Blank lines", "blank-lines"),
    ("one-import-per-line", "One import per line", "imports"),
    ("import-position", "Imports at the top", "imports"),
]
COURSE_RULES = [
    ("function-length", "Short functions"),
    ("nesting-depth", "Shallow nesting"),
    ("parameter-count", "Few parameters"),
    ("multiple-returns", "One return"),
    ("loop-control", "No break or continue"),
    ("recursion", "No direct recursion"),
]
COMPLETENESS_RULES = [
    ("missing-readme", "README file"),
    ("missing-tests", "Test files"),
    ("empty-function", "No empty functions"),
    ("unused-import", "No unused imports"),
    ("duplicate-function", "No duplicate functions"),
]


def _build_rules():
    listed = [(i, "pep8", title, anchor) for i, title, anchor in PEP8_RULES]
    listed += [(i, "course", title, None) for i, title in COURSE_RULES]
    listed += [
        (i, "completeness", title, None) for i, title in COMPLETENESS_RULES
    ]
    return {
        rule_id: Rule(rule_id, group, title, WEIGHTS[group], anchor)
        for rule_id, group, title, anchor in listed
    }


RULES = _build_rules()
