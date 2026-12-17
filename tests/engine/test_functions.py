import pytest

from codeinspector.checks import functions
from codeinspector.settings import Settings


def found_rules(project, settings=Settings()):
    return [(f.rule, f.line) for f in functions.check(project, settings)]


def function_of(lines):
    return "def f():\n" + "    x = 1\n" * (lines - 1)


def test_twenty_lines_pass_and_twenty_one_fail(make_project):
    project = make_project({"a.py": function_of(20), "b.py": function_of(21)})

    found = functions.check(project, Settings())

    assert [(f.rule, f.path) for f in found] == [("function-length", "b.py")]


@pytest.mark.parametrize(
    "code",
    [
        "def f(x):\n    if x:\n        x = 1\n    elif x:\n        x = 2\n",
        "def f(self, a, b):\n    pass\n",
        "def f():\n    def g():\n        return 1\n    return g\n",
    ],
)
def test_accepts_code_within_the_rules(make_project, code):
    assert found_rules(make_project({"a.py": code})) == []


@pytest.mark.parametrize(
    "code, rule, line",
    [
        (
            "def f(x):\n    for a in x:\n        if a:\n            pass\n",
            "nesting-depth",
            1,
        ),
        ("def f(self, a, b, c):\n    pass\n", "parameter-count", 1),
        (
            "def f(x):\n    if x:\n        return 1\n    return 2\n",
            "multiple-returns",
            1,
        ),
        ("for x in []:\n    break\n", "loop-control", 2),
        ("for x in []:\n    continue\n", "loop-control", 2),
        ("def f(n):\n    n = f(n - 1)\n", "recursion", 2),
    ],
)
def test_flags_each_course_rule(make_project, code, rule, line):
    assert found_rules(make_project({"a.py": code})) == [(rule, line)]


def test_a_tail_call_is_named_in_the_message(make_project):
    project = make_project({"a.py": "def f(n):\n    return f(n - 1)\n"})

    assert "tail" in functions.check(project, Settings())[0].message


def test_limits_come_from_settings(make_project):
    project = make_project({"a.py": "def f(a, b, c):\n    pass\n"})

    assert found_rules(project, Settings(max_parameters=3)) == []
