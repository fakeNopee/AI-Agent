import os
from tempfile import NamedTemporaryFile
from pathlib import Path
from .paths import target


def write_file(working_directory, file_path, content):
    path = target(working_directory, file_path)
    if path.exists() and not path.is_file():
        raise ValueError("Expected a regular file")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        try:
            handle.write(content.encode("utf-8"))
            handle.close()
            if path.exists():
                tmp.chmod(path.stat().st_mode & 0o777)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    return f"Wrote {len(content)} characters to {file_path}"
