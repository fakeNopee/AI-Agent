import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from subprocess import TimeoutExpired

from google.genai import types
from call_functions import enabled_tools, call_function, declarations
from config import MAX_CHARS


class ToolTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "project"
        self.root.mkdir()
        self.tools = enabled_tools(True, True)

    def invoke(self, name, **kwargs):
        call = types.FunctionCall(name=name, args=kwargs, id="test")
        result = call_function(call, self.tools, self.root).function_response
        self.assertEqual(result.id, "test")
        return result.response

    def test_permissions(self):
        for write, run in [(False, False), (False, True), (True, False), (True, True)]:
            self.tools = enabled_tools(write, run)
            names = {d.name for d in declarations(self.tools).function_declarations}
            self.assertEqual(names, set(self.tools))
            self.assertEqual("write_file" in names, write)
            self.assertEqual("run_python_file" in names, run)
            if not write:
                self.assertIn("error", self.invoke("write_file", file_path="file", content=""))
                self.assertFalse((self.root / "file").exists())
            if not run:
                self.assertIn(
                    "disabled", self.invoke("run_python_file", file_path="main.py")["error"]
                )

    def test_invalid_requests(self):
        self.assertIn("error", self.invoke("missing"))
        self.assertIn("error", self.invoke("get_file_content"))
        self.assertIn("error", self.invoke("get_files_info", working_directory="."))
        self.assertIn("error", self.invoke("get_file_content", file_path="absent"))

    def test_scope(self):
        other = self.root.parent / "other"
        other.mkdir()
        (other / "sample.py").write_text("pass")
        (self.root / "link").symlink_to(other)
        for folder in ("../other", "link", str(other)):
            with self.subTest(folder=folder):
                path = folder + "/sample.py"
                self.assertIn("error", self.invoke("get_files_info", directory=folder))
                self.assertIn("error", self.invoke("get_file_content", file_path=path))
                self.assertIn(
                    "error", self.invoke("write_file", file_path=path, content="change")
                )
                self.assertIn("error", self.invoke("run_python_file", file_path=path))
        self.assertEqual((other / "sample.py").read_text(), "pass")
        self.assertEqual(self.invoke("get_files_info")["result"], [])

    def test_read_write_and_list(self):
        for text in ("abc", "żółw"):
            self.assertIn("result", self.invoke("write_file", file_path="pkg/x", content=text))
            self.assertEqual(self.invoke("get_file_content", file_path="pkg/x")["result"], text)
        self.assertEqual(
            self.invoke("get_files_info")["result"], [{"name": "pkg", "is_dir": True}]
        )

    def test_truncation(self):
        for n in (MAX_CHARS, MAX_CHARS + 1):
            (self.root / "x").write_text("a" * n)
            data = self.invoke("get_file_content", file_path="x")["result"]
            self.assertEqual("truncated" in data, n > MAX_CHARS)

    def test_argument_schema(self):
        tool = next(
            t
            for t in declarations(self.tools).function_declarations
            if t.name == "run_python_file"
        )
        self.assertEqual(tool.parameters.properties["args"].type, types.Type.ARRAY)
        (self.root / "x.py").write_text("pass")
        self.assertIn("error", self.invoke("run_python_file", file_path="x.py", args="abc"))

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-only"})
    def test_runner(self):
        (self.root / "x.py").write_text(
            'import sys,os\nprint(sys.argv[1:])\nassert "GEMINI_API_KEY" not in os.environ\nsys.exit("example error")'
        )
        out = self.invoke("run_python_file", file_path="x.py", args=["3 + 5"])["result"]
        self.assertEqual(out["exit_code"], 1)
        self.assertEqual(out["stdout"].strip(), "['3 + 5']")
        self.assertEqual(out["stderr"].strip(), "example error")

    @patch("Functions.run_python_file.subprocess.run", side_effect=TimeoutExpired("python", 30))
    def test_timeout(self, run):
        (self.root / "x.py").write_text("pass")
        self.assertIn("timed out", self.invoke("run_python_file", file_path="x.py")["error"])
