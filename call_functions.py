from Functions.get_file_content import schema_get_file_content
from Functions.get_files_info import schema_get_files_info
from Functions.write_to_file import schema_write_to_file
from Functions.run_python_file import schema_run_python_file
from google.genai import types


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_to_file,
        schema_run_python_file
    ],
)
