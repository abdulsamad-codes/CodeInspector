import os
from pathlib import Path

import pytest

from codeinspector.discovery import InvalidFolderError, find_python_files


def make_files(root, *relative_paths):
    for relative_path in relative_paths:
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")


def found_names(root):
    result = find_python_files(root)
    return [path.relative_to(root).as_posix() for path in result.files]


def test_finds_nested_python_files_in_sorted_order(tmp_path):
    names = ("zebra.py", "pkg/sub/deep.py", "pkg/alpha.py", "UPPER.PY")
    make_files(tmp_path, *names)

    assert found_names(tmp_path) == [
        "UPPER.PY",
        "pkg/alpha.py",
        "pkg/sub/deep.py",
        "zebra.py",
    ]


def test_ignores_non_python_files(tmp_path):
    make_files(tmp_path, "main.py", "README.md", "data.pyc", "script.py.bak")

    assert found_names(tmp_path) == ["main.py"]


@pytest.mark.parametrize(
    "folder",
    [
        ".git", ".claude", ".venv", "venv", "__pycache__", ".pytest_cache",
        ".ruff_cache", ".mypy_cache", "node_modules", "build", "dist",
        "demo.egg-info",
    ],
)
def test_skips_excluded_folders(tmp_path, folder):
    hidden = (f"{folder}/hidden.py", f"pkg/{folder}/x.py")
    make_files(tmp_path, "main.py", *hidden)

    assert found_names(tmp_path) == ["main.py"]


def test_keeps_files_whose_name_matches_an_excluded_folder(tmp_path):
    make_files(tmp_path, "build.py", "venv.py")

    assert found_names(tmp_path) == ["build.py", "venv.py"]


def make_junction(link, target):
    winapi = pytest.importorskip("_winapi")
    winapi.CreateJunction(str(target), str(link))


def make_symlink(link, target):
    try:
        link.symlink_to(target, target_is_directory=target.is_dir())
    except OSError:
        pytest.skip("this system does not allow creating symlinks")


@pytest.mark.parametrize("make_link", [make_junction, make_symlink])
def test_does_not_follow_folder_links(tmp_path, make_link):
    project = tmp_path / "project"
    make_files(tmp_path, "project/main.py", "outside/secret.py")
    make_link(project / "linked", tmp_path / "outside")

    assert found_names(project) == ["main.py"]


def test_skips_file_links(tmp_path):
    project = tmp_path / "project"
    make_files(tmp_path, "project/main.py", "outside.py")
    make_symlink(project / "linked.py", tmp_path / "outside.py")

    assert found_names(project) == ["main.py"]


@pytest.mark.parametrize("bad_path", ["missing", "main.py"])
def test_rejects_a_path_that_is_not_a_folder(tmp_path, bad_path):
    make_files(tmp_path, "main.py")

    with pytest.raises(InvalidFolderError, match=bad_path):
        find_python_files(tmp_path / bad_path)


def test_reports_unreadable_folder_and_keeps_scanning(tmp_path, monkeypatch):
    make_files(tmp_path, "main.py", "locked/hidden.py", "open/seen.py")
    real_scandir = os.scandir

    def scandir_with_locked_folder(path):
        if Path(path).name == "locked":
            raise PermissionError("access denied")
        return real_scandir(path)

    monkeypatch.setattr(os, "scandir", scandir_with_locked_folder)
    result = find_python_files(tmp_path)

    assert [path.name for path in result.files] == ["main.py", "seen.py"]
    assert result.unreadable == [tmp_path / "locked"]
