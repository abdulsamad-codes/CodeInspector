import ast

import pytest

from codeinspector.parsing import parse_files


def write(folder, name, content):
    path = folder / name
    path.write_bytes(content)
    return path


def test_parses_a_valid_file(tmp_path):
    path = write(tmp_path, "app.py", b"def greet():\r\n    return 'hi'\r\n")

    result = parse_files([path])

    [parsed] = result.parsed
    assert parsed.path == path
    assert parsed.source == "def greet():\n    return 'hi'\n"
    assert isinstance(parsed.tree.body[0], ast.FunctionDef)
    assert result.failures == []


def test_reports_a_syntax_error_and_parses_the_other_files(tmp_path):
    bad = write(tmp_path, "bad.py", b"x = 1\ndef broken(:\n")
    good = write(tmp_path, "good.py", b"y = 2\n")

    result = parse_files([bad, good])

    assert [parsed.path for parsed in result.parsed] == [good]
    [failure] = result.failures
    assert (failure.path, failure.line) == (bad, 2)
    assert failure.message.startswith("Syntax error: ")


@pytest.mark.parametrize(
    "content",
    [
        b"name = '\xff'\n",
        b"x = 1\ny = 2\nname = '\xff'\n",
        b"# coding: no-such-codec\nx = 1\n",
        b"x = 1\x00\n",
        b"x = " + b"-" * 100_000 + b"1\n",
    ],
    ids=[
        "bad-bytes",
        "bad-bytes-later",
        "unknown-encoding",
        "null-byte",
        "too-deeply-nested",
    ],
)
def test_reports_content_that_cannot_be_parsed(tmp_path, content):
    bad = write(tmp_path, "bad.py", content)
    good = write(tmp_path, "good.py", b"y = 2\n")

    result = parse_files([bad, good])

    assert [parsed.path for parsed in result.parsed] == [good]
    assert [failure.path for failure in result.failures] == [bad]


def test_reports_a_file_that_cannot_be_opened(tmp_path):
    missing = tmp_path / "gone.py"

    result = parse_files([missing])

    [failure] = result.failures
    assert (failure.path, failure.line) == (missing, None)
    assert failure.message.startswith("Could not read: ")


def test_uses_the_declared_encoding(tmp_path):
    path = write(tmp_path, "latin.py", b"# coding: latin-1\nname = '\xe9'\n")

    [parsed] = parse_files([path]).parsed

    assert parsed.source.endswith("name = '\u00e9'\n")


def test_never_runs_the_code_it_parses(tmp_path):
    marker = tmp_path / "ran.txt"
    code = f"open({str(marker)!r}, 'w').close()\n"
    path = write(tmp_path, "evil.py", code.encode("utf-8"))

    parse_files([path])

    assert not marker.exists()


def test_does_not_print_warnings_about_the_parsed_code(tmp_path, recwarn):
    path = write(tmp_path, "escape.py", b"pattern = '\\d'\n")

    result = parse_files([path])

    assert len(result.parsed) == 1
    assert list(recwarn) == []
