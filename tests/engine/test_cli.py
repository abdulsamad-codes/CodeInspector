import json

from codeinspector.__main__ import main


def test_prints_the_report(tmp_path, capsys):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "app.py").write_text("x = 1 \n", encoding="utf-8")

    assert main([str(tmp_path)]) == 0
    assert "pkg/app.py:1  trailing-space" in capsys.readouterr().out


def test_saves_json_and_html(tmp_path, capsys):
    saved = tmp_path / "out.json"
    page = tmp_path / "out.html"

    main([str(tmp_path), "--json", str(saved), "--html", str(page)])

    assert json.loads(saved.read_text("utf-8"))["version"] == 1
    assert page.read_text("utf-8").startswith("<!DOCTYPE html>")


def test_reports_bad_settings(tmp_path, capsys):
    (tmp_path / "codeinspector.toml").write_text("nope = 1", "utf-8")

    assert main([str(tmp_path)]) == 2
    assert "Unknown setting" in capsys.readouterr().err


def test_reports_an_invalid_folder(tmp_path, capsys):
    assert main([str(tmp_path / "missing")]) == 2
    assert "Not a folder" in capsys.readouterr().err


def test_never_runs_the_code_it_finds(tmp_path, capsys):
    marker = tmp_path / "ran.txt"
    code = f"open({str(marker)!r}, 'w').close()\n"
    (tmp_path / "evil.py").write_text(code, encoding="utf-8")

    main([str(tmp_path)])

    assert not marker.exists()


def test_reports_files_that_cannot_be_parsed(tmp_path, capsys):
    (tmp_path / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    (tmp_path / "good.py").write_text("x = 1\n", encoding="utf-8")

    assert main([str(tmp_path)]) == 0

    assert "bad.py:1  Syntax error: " in capsys.readouterr().out
