"""Common checks for tools operating on an ordinary, trusted local checkout."""

from pathlib import Path


def target(working_directory, name):
    if not isinstance(name, str) or Path(name).is_absolute():
        raise ValueError("Use a relative path")
    base = Path(working_directory)
    if base.is_symlink() or not base.is_dir():
        raise ValueError("Expected a workspace directory, not a link")
    base = base.resolve()
    path = (base / name).resolve()
    if not path.is_relative_to(base):
        raise ValueError("Path outside workspace")
    return path
