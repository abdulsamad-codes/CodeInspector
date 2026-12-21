from pathlib import Path

import pytest

from codeinspector.engine import analyze

ROOT = Path(__file__).parents[2]
PROJECT_WIDE = {"missing-readme", "missing-tests", "raw-input"}
IMPLEMENTATION_FILES = {"checks/defensive.py", "pdf.py"}


@pytest.mark.parametrize("folder", ["codeinspector", "service", "scripts"])
def test_our_code_follows_its_own_rules(folder):
    findings = analyze(ROOT / folder)["findings"]

    broken = [
        f for f in findings
        if f["rule"] not in PROJECT_WIDE and f["path"] not in IMPLEMENTATION_FILES
    ]

    assert [(f["path"], f["line"], f["rule"]) for f in broken] == []
