import io
import json

import pytest

from codeinspector import share
from codeinspector.__main__ import main
from codeinspector.share import ShareError, share_report


class Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False


def test_sends_the_report_and_returns_its_link(monkeypatch):
    sent = []

    def fake_open(request, timeout):
        sent.append((request.full_url, json.loads(request.data)))
        return Reply(b'{"id": "abc"}')

    monkeypatch.setattr(share, "urlopen", fake_open)

    link = share_report({"name": "demo"}, "https://example.test/")

    assert link == "https://example.test/index.html#/report/abc"
    assert sent == [("https://example.test/api/reports", {"name": "demo"})]


@pytest.mark.parametrize("server", ["", "http://example.test", "file:///x"])
def test_needs_a_secure_server_address(server):
    with pytest.raises(ShareError):
        share_report({}, server)


def test_offline_still_prints_the_local_report(
    tmp_path, capsys, monkeypatch
):
    def offline(request, timeout):
        raise OSError("no network")

    monkeypatch.setattr(share, "urlopen", offline)
    (tmp_path / "a.py").write_text("x = 1\n", "utf-8")
    address = "https://example.test"

    assert main([str(tmp_path), "--share", "--server", address]) == 0

    captured = capsys.readouterr()
    assert "Grade:" in captured.out
    assert "Could not share" in captured.err


def test_asks_for_a_folder_when_double_clicked(
    tmp_path, capsys, monkeypatch
):
    answers = iter([f'"{tmp_path}"', ""])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    assert main([]) == 0
    assert "Not graded" in capsys.readouterr().out
