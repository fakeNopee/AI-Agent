"""Explicitly enabled only. The child process has no OS isolation."""

import subprocess
import sys
from config import MAX_CHARS
from .paths import target


def run_python_file(working_directory, file_path, args=None):
    path = target(working_directory, file_path)
    if not path.is_file() or path.suffix != ".py":
        raise ValueError("Expected a Python file")
    if args is None:
        args = []
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise ValueError("args must be a list of strings")
    result = subprocess.run(
        [sys.executable, "-B", str(path), *args],
        cwd=path.parent,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=30,
        env={"PYTHONIOENCODING": "utf-8"},
        encoding="utf-8",
        errors="replace",
    )
    return {
        "exit_code": result.returncode,
        "stdout": result.stdout[:MAX_CHARS],
        "stderr": result.stderr[:MAX_CHARS],
        "truncated": max(len(result.stdout), len(result.stderr)) > MAX_CHARS,
    }
