import pytest

from codeinspector.checks import naming
from codeinspector.settings import Settings


def found_rules(project):
    return [(f.rule, f.line) for f in naming.check(project, Settings())]


@pytest.mark.parametrize(
    "code, rule, line",
    [
        ("def doThing():\n    pass\n", "function-name", 1),
        ("class my_class:\n    pass\n", "class-name", 1),
        ("def f():\n    userName = 1\n", "variable-name", 2),
        ("def f(userName):\n    pass\n", "argument-name", 1),
        ("maxSize = 10\n", "constant-name", 1),
    ],
)
def test_flags_each_naming_rule(make_project, code, rule, line):
    assert found_rules(make_project({"a.py": code})) == [(rule, line)]


def test_flags_module_and_package_names(make_project):
    project = make_project({"MyPkg/__init__.py": "", "MyPkg/BadName.py": ""})

    assert found_rules(project) == [("module-name", None)] * 2


def test_allows_special_and_conventional_names(make_project):
    code = (
        "MAX_SIZE = 1\nPoint = tuple\n_private = 2\n\n\n"
        "class A:\n    def __init__(self):\n        self.x = 1\n\n"
        "    def setUp(self):\n        pass\n\n"
        "    @classmethod\n    def make(cls):\n        return cls()\n"
    )
    project = make_project({"__init__.py": "", "test_app.py": code})

    assert found_rules(project) == []
