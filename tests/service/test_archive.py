import pytest
from helpers import make_zip

from service.archive import ArchiveError, extract_zip


@pytest.mark.parametrize("name", ["../x.py", "/x.py", "C:/x.py", "a\\..\\x.py"])
def test_rejects_unsafe_paths(tmp_path, name):
    with pytest.raises(ArchiveError, match="Unsafe"):
        extract_zip(make_zip({name: "x = 1\n"}), tmp_path)


@pytest.mark.parametrize(
    "data, status",
    [
        (b"not a zip", 400),
        (b"0" * (4 * 1024 * 1024 + 1), 413),
        (make_zip({f"f{n}.py": "" for n in range(501)}), 400),
        (make_zip({"big.py": " " * (21 * 1024 * 1024)}), 413),
    ],
    ids=["not-a-zip", "upload-too-big", "too-many-files", "unpacks-too-big"],
)
def test_rejects_oversized_or_broken_uploads(tmp_path, data, status):
    with pytest.raises(ArchiveError) as caught:
        extract_zip(data, tmp_path)

    assert caught.value.status == status


def test_uses_the_single_top_folder_and_skips_other_files(tmp_path):
    data = make_zip({"repo-1/a.py": "", "repo-1/logo.png": "x"})

    root = extract_zip(data, tmp_path)

    assert root == tmp_path / "repo-1"
    assert [p.name for p in root.iterdir()] == ["a.py"]
