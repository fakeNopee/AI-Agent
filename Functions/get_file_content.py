from config import MAX_CHARS
from .paths import target


def get_file_content(working_directory, file_path):
    path = target(working_directory, file_path)
    if not path.is_file():
        raise ValueError("Expected a regular file")
    with path.open(encoding="utf-8") as handle:
        text = handle.read(MAX_CHARS + 1)
    if len(text) > MAX_CHARS:
        return text[:MAX_CHARS] + f"\n[truncated at {MAX_CHARS} characters]"
    return text
