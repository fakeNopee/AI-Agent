"""Expose only the tools enabled by the person starting the CLI."""

from subprocess import TimeoutExpired
from google.genai import types
from Functions.get_file_content import get_file_content
from Functions.get_files_info import get_files_info
from Functions.run_python_file import run_python_file
from Functions.write_file import write_file
from config import WORKSPACE


def enabled_tools(write=False, run=False):
    tools = {"get_files_info": get_files_info, "get_file_content": get_file_content}
    if write:
        tools["write_file"] = write_file
    if run:
        tools["run_python_file"] = run_python_file
    return tools


def declarations(tools):
    schemas = {
        "get_files_info": (
            "List a directory, defaulting to the project root.",
            ["directory"],
            [],
        ),
        "get_file_content": ("Read a UTF-8 file.", ["file_path"], ["file_path"]),
        "write_file": (
            "Replace a file with UTF-8 text.",
            ["file_path", "content"],
            ["file_path", "content"],
        ),
        "run_python_file": ("Execute a Python script.", ["file_path", "args"], ["file_path"]),
    }
    declarations = []
    for name in tools:
        description, keys, required = schemas[name]
        properties = {
            k: (
                types.Schema(type="ARRAY", items=types.Schema(type="STRING"))
                if k == "args"
                else types.Schema(type="STRING")
            )
            for k in keys
        }
        declarations.append(
            types.FunctionDeclaration(
                name=name,
                description=description,
                parameters=types.Schema(
                    type="OBJECT", properties=properties, required=required or None
                ),
            )
        )
    return types.Tool(function_declarations=declarations)


def call_function(call, tools, root=WORKSPACE):
    name = call.name or "unknown"
    args = dict(call.args or {})
    try:
        if name not in tools:
            raise ValueError("Unknown or disabled tool")
        if "working_directory" in args:
            raise ValueError("The workspace is fixed")
        if any(not isinstance(value, str) for key, value in args.items() if key != "args"):
            raise ValueError("Expected string parameters")
        response = {"result": tools[name](root, **args)}
    except TimeoutExpired:
        response = {"error": "Script timed out after 30 seconds"}
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        response = {"error": str(error).replace(str(root), ".")}
    return types.Part(
        function_response=types.FunctionResponse(name=name, id=call.id, response=response)
    )
