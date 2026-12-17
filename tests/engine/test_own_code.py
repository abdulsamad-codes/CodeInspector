from pathlib import Path

from codeinspector.engine import analyze

PACKAGE = Path(__file__).parents[2] / "codeinspector"
PROJECT_WIDE = {"missing-readme", "missing-tests"}


def test_the_engine_follows_its_own_rules():
    findings = analyze(PACKAGE)["findings"]

    broken = [f for f in findings if f["rule"] not in PROJECT_WIDE]

    assert [(f["path"], f["line"], f["rule"]) for f in broken] == []
