import pytest

from codeinspector.checks import completeness, duplicates, imports
from codeinspector.settings import Settings


def rules_from(module, project):
    return [f.rule for f in module.check(project, Settings())]


def test_reports_missing_readme_and_tests(make_project):
    project = make_project({"a.py": "x = 1\n"})

    found = rules_from(completeness, project)

    assert found == ["missing-readme", "missing-tests"]


@pytest.mark.parametrize(
    "readme, test_name",
    [("README.md", "test_a.py"), ("readme.rst", "a_test.py")],
)
def test_recognizes_readme_and_test_files(make_project, readme, test_name):
    project = make_project({readme: "hi", test_name: ""})

    assert rules_from(completeness, project) == []


@pytest.mark.parametrize("body", ["pass", "...", '"""Later."""'])
def test_flags_empty_functions(make_project, body):
    files = {"README.md": "", "test_a.py": f"def f():\n    {body}\n"}

    project = make_project(files)

    assert rules_from(completeness, project) == ["empty-function"]


def test_abstract_methods_are_not_empty(make_project):
    code = "class A:\n    @abstractmethod\n    def f(self):\n        pass\n"
    project = make_project({"README.md": "", "test_a.py": code})

    assert rules_from(completeness, project) == []


def test_flags_an_unused_import(make_project):
    project = make_project({"a.py": "import os\nimport sys\nsys.exit()\n"})

    found = imports.check(project, Settings())

    assert [(f.rule, f.line) for f in found] == [("unused-import", 1)]


@pytest.mark.parametrize(
    "name, code",
    [
        ("a.py", "from __future__ import annotations\n"),
        ("__init__.py", "import os\n"),
        ("a.py", "from os import sep\n__all__ = ['sep']\n"),
        ("a.py", "from x import T\ndef f(a: 'list[T]'):\n    pass\n"),
        ("a.py", "import os.path\nos.getcwd()\n"),
    ],
)
def test_used_or_exported_imports_are_fine(make_project, name, code):
    assert rules_from(imports, make_project({name: code})) == []


def test_flags_the_second_copy_of_a_function(make_project):
    body = "    total = 0\n    total += 1\n    return total\n"
    code = f"def first():\n{body}\n\ndef second():\n{body}"

    found = duplicates.check(make_project({"a.py": code}), Settings())

    assert [(f.rule, f.line) for f in found] == [("duplicate-function", 7)]
    assert "first" in found[0].message


def test_short_functions_are_not_duplicates(make_project):
    code = "def a():\n    return 1\n\n\ndef b():\n    return 1\n"

    assert rules_from(duplicates, make_project({"a.py": code})) == []
