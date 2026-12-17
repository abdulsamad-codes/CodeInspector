import pytest

from codeinspector.project import load_project


@pytest.fixture
def make_project(tmp_path):
    def make(files):
        for name, text in files.items():
            path = tmp_path / name
            path.parent.mkdir(parents=True, exist_ok=True)
            data = text if isinstance(text, bytes) else text.encode("utf-8")
            path.write_bytes(data)
        return load_project(tmp_path)

    return make
