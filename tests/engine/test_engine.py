from codeinspector.engine import analyze
from codeinspector.rules import RULES
from codeinspector.scoring import category_score, grade_for
from codeinspector.settings import Settings


def test_penalty_is_scaled_by_size():
    assert category_score(penalty=7, lines=120) == 94
    assert category_score(penalty=500, lines=10) == 0


def test_grade_boundaries():
    scores = [90, 89, 70, 60, 59]

    assert [grade_for(s) for s in scores] == ["A", "B", "C", "D", "F"]


def test_report_holds_findings_scores_and_grade(tmp_path):
    (tmp_path / "a.py").write_text("def doIt():\n    pass\n", "utf-8")

    report = analyze(tmp_path)

    assert report["files"] == 1 and report["lines"] == 2
    assert {f["rule"] for f in report["findings"]} == {
        "function-name", "missing-readme", "missing-tests", "empty-function"
    }
    assert {f["category"] for f in report["findings"]} == {
        "pep8", "completeness"
    }
    assert report["scores"]["pep8"] == {
        "score": 99, "penalty": 1, "lines": 2
    }
    assert report["scores"]["course"]["score"] == 100
    assert report["grade"] == "A"


def test_empty_project_has_no_score(tmp_path):
    report = analyze(tmp_path)

    assert report["grade"] is None and report["incomplete"] is True
    assert report["scores"]["overall"] is None


def test_a_broken_file_marks_the_report_incomplete(tmp_path):
    (tmp_path / "bad.py").write_text("def (:\n", "utf-8")

    report = analyze(tmp_path)

    assert report["incomplete"] is True and report["grade"] is None
    assert report["failures"][0]["path"] == "bad.py"


def test_disabled_rules_do_not_lower_scores(tmp_path):
    (tmp_path / "a.py").write_text("def doIt():\n    pass\n", "utf-8")
    completeness = {
        key for key, r in RULES.items() if r.category == "completeness"
    }
    settings = Settings(disabled=frozenset(completeness | {"function-name"}))

    report = analyze(tmp_path, settings)

    assert report["findings"] == []
    assert report["scores"]["completeness"] is None
    assert report["scores"]["overall"] == 100
    assert "function-name" in report["disabled"]


def test_any_penalty_keeps_the_score_below_100():
    assert category_score(penalty=1, lines=2873) == 99
