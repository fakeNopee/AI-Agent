from .paths import target


def get_files_info(working_directory, directory="."):
    folder = target(working_directory, directory)
    if not folder.is_dir():
        raise ValueError("Expected a directory")
    entries = []
    for item in sorted(folder.iterdir()):
        if item.is_symlink() or item.name == "__pycache__":
            continue
        if item.is_dir():
            entries.append({"name": item.name, "is_dir": True})
        elif item.is_file():
            entries.append({"name": item.name, "is_dir": False, "bytes": item.stat().st_size})
    return entries
