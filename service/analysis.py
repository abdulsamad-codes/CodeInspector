"""Check an uploaded ZIP with the engine."""

import tempfile
from itertools import accumulate

from codeinspector.engine import analyze
from service import limits
from service.archive import extract_zip


def check_archive(data, name):
    """Return the report and the source of files that have findings."""
    with tempfile.TemporaryDirectory() as folder:
        root = extract_zip(data, folder)
        report = analyze(root)
        report["name"] = name
        sources = _sources(root, report["findings"])
    return {"report": report, "sources": sources}


def _sources(root, findings):
    """Read files with findings until the size budget is used up."""
    names = sorted({f["path"] for f in findings})
    files = [(name, root / name) for name in names if (root / name).is_file()]
    sizes = accumulate(path.stat().st_size for _, path in files)
    return {
        name: _read(path)
        for (name, path), size in zip(files, sizes)
        if size <= limits.MAX_SOURCE_BYTES
    }


def _read(path):
    return path.read_bytes().decode("utf-8-sig", errors="replace")
