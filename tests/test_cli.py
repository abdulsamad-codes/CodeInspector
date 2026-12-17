from codeinspector.__main__ import main


def test_prints_found_files_relative_to_the_folder(tmp_path, capsys):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "app.py").write_text("", encoding="utf-8")

    assert main([str(tmp_path)]) == 0
    assert capsys.readouterr().out == "pkg/app.py\n"


def test_reports_an_invalid_folder(tmp_path, capsys):
    assert main([str(tmp_path / "missing")]) == 2
    assert "Not a folder" in capsys.readouterr().err


def test_never_runs_the_code_it_finds(tmp_path, capsys):
    marker = tmp_path / "ran.txt"
    code = f"open({str(marker)!r}, 'w').close()\n"
    (tmp_path / "evil.py").write_text(code, encoding="utf-8")

    main([str(tmp_path)])

    assert not marker.exists()
