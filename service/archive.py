"""Unpack an uploaded ZIP file without trusting anything in it."""

import io
import stat
import zipfile
import zlib
from pathlib import Path, PurePosixPath

from service import limits

READ_ERRORS = (
    OSError,
    ValueError,
    RuntimeError,
    NotImplementedError,
    zipfile.BadZipFile,
    zlib.error,
)


class ArchiveError(Exception):
    """The upload cannot be checked; status is the HTTP code."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def extract_zip(data, target):
    """Write the checkable files and return the project root."""
    if len(data) > limits.MAX_UPLOAD_BYTES:
        raise ArchiveError("The ZIP file is larger than 4 MB.", 413)
    try:
        _unpack(data, Path(target))
    except READ_ERRORS:
        raise ArchiveError("This is not a ZIP file that can be read.")
    return _project_root(Path(target))


def _unpack(data, target):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        _write_entries(archive, target)


def _checked_entries(archive):
    entries = archive.infolist()
    if len(entries) > limits.MAX_ENTRIES:
        raise ArchiveError("The ZIP file has too many entries.")
    for entry in entries:
        _check_path(entry.filename)
    wanted = [entry for entry in entries if _is_wanted(entry)]
    if len(wanted) > limits.MAX_FILES:
        raise ArchiveError(f"More than {limits.MAX_FILES} files to check.")
    return wanted


def _check_path(name):
    path = PurePosixPath(name.replace("\\", "/"))
    is_drive = any(":" in part for part in path.parts)
    if path.is_absolute() or ".." in path.parts or is_drive:
        raise ArchiveError(f"Unsafe path in the ZIP file: {name}")


def _is_wanted(entry):
    """Only Python files, READMEs and the settings file are unpacked."""
    name = PurePosixPath(entry.filename).name.lower()
    is_link = stat.S_ISLNK(entry.external_attr >> 16)
    is_useful = (
        name.endswith(".py")
        or name.startswith("readme")
        or name == "codeinspector.toml"
    )
    return is_useful and not is_link and not entry.is_dir()


def _write_entries(archive, target):
    total = 0
    for entry in _checked_entries(archive):
        data = _read_limited(archive, entry)
        total += len(data)
        _check_total(total)
        _write_file(target / entry.filename.replace("\\", "/"), data)


def _write_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _read_limited(archive, entry):
    """Count real bytes; the size in the ZIP header may lie."""
    with archive.open(entry) as source:
        return source.read(limits.MAX_UNPACKED_BYTES + 1)


def _check_total(total):
    if total > limits.MAX_UNPACKED_BYTES:
        raise ArchiveError("The files unpack to more than 20 MB.", 413)


def _project_root(target):
    """A GitHub ZIP wraps everything in one folder; look inside it."""
    children = list(target.iterdir())
    is_wrapped = len(children) == 1 and children[0].is_dir()
    return children[0] if is_wrapped else target
