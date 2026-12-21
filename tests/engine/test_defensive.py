from codeinspector.checks import defensive


def test_reports_unvalidated_input_and_mutable_defaults(make_project):
    project = make_project({
        "main.py": "def ask(values=[]):\n    answer = input('Number: ')\n    return answer\n",
    })

    rules = [finding.rule for finding in defensive.check(project, None)]

    assert rules == ["raw-input", "mutable-default"]


def test_reports_numeric_input_without_error_handling(make_project):
    project = make_project({"main.py": "number = int(input('Number: '))\n"})

    findings = defensive.check(project, None)

    assert [finding.rule for finding in findings] == ["conversion-without-guard"]


def test_accepts_specific_handled_conversion(make_project):
    project = make_project({
        "main.py": "try:\n    number = int(input('Number: '))\nexcept ValueError:\n    number = 0\n",
    })

    assert defensive.check(project, None) == []
