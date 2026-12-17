import pytest

from codeinspector.checks import formatting
from codeinspector.settings import Settings


def found_rules(project, settings=Settings()):
    return [(f.rule, f.line) for f in formatting.check(project, settings)]


def test_line_length_limit_is_inclusive(make_project):
    code = f"a = '{'x' * 73}'\nb = '{'x' * 74}'\n"

    assert found_rules(make_project({"a.py": code})) == [("line-length", 2)]


def test_long_comments_and_docstrings_use_the_shorter_limit(make_project):
    code = f'"""{"word " * 15}"""\n# {"word " * 15}end\n'

    found = found_rules(make_project({"a.py": code}))

    assert found == [("doc-length", 1), ("doc-length", 2)]


def test_a_long_url_comment_is_allowed(make_project):
    code = f"# https://example.com/{'x' * 90}\n"

    assert found_rules(make_project({"a.py": code})) == []


@pytest.mark.parametrize(
    "code, rule, line",
    [
        ("def f():\n  pass\n", "indent-width", 2),
        ("def f():\n\tpass\n", "indent-width", 2),
        ("x = 1 \n", "trailing-space", 1),
        ("print(1 , 2)\n", "space-before-punctuation", 1),
        ("import os, sys\n", "one-import-per-line", 1),
        ("x = 1\nimport os\n", "import-position", 2),
        ("x = 1\n\ndef f():\n    pass\n", "blank-lines", 3),
        (
            "class A:\n    x = 1\n    def f(self):\n        pass\n",
            "blank-lines",
            3,
        ),
    ],
)
def test_flags_each_formatting_rule(make_project, code, rule, line):
    assert found_rules(make_project({"a.py": code})) == [(rule, line)]


def test_accepts_windows_endings_bom_and_aligned_lines(make_project):
    code = (
        b"\xef\xbb\xbfimport os\r\n\r\n\r\n# about f\r\n@property\r\n"
        b"def f(a,\r\n      b):\r\n    return os.sep[1 : 2]\r\n"
    )

    assert found_rules(make_project({"a.py": code})) == []


def test_limits_come_from_settings(make_project):
    project = make_project({"a.py": "value = 12345\n"})

    found = found_rules(project, Settings(max_line_length=10))

    assert found == [("line-length", 1)]
