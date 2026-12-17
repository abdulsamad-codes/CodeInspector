from codeinspector.engine import analyze
from codeinspector.export import to_html, to_text


def test_text_groups_findings_and_shows_the_arithmetic(tmp_path):
    (tmp_path / "a.py").write_text("def doIt():\n    pass\n", "utf-8")

    text = to_text(analyze(tmp_path))

    assert "PEP 8: 99  (100 - 1 x 100 / 100)" in text
    assert "a.py:1  function-name" in text
    assert "Completeness" in text and "Grade: A" in text


def test_html_escapes_report_text(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n", "utf-8")
    report = analyze(tmp_path)
    report["findings"][0]["message"] = "<script>alert(1)</script>"

    page = to_html(report)

    assert "<script>" not in page and "&lt;script&gt;" in page
