import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrites content inside that file with provided content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "content": types.Schema(
                type=types.Type.STRING,
                description="content that will write to or overwrite content in file",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to file, relative to the working directory",
            ),

        },
    ),
)

def write_file(working_directory, file_path, content):

    working_directory_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_directory_abs, file_path))
    parent_dir = os.path.dirname(target_file)

    # Will be True or False
    valid_target_file = os.path.commonpath([working_directory_abs, target_file]) == working_directory_abs

    if not valid_target_file:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        
    if os.path.isdir(target_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'


    

    try:
        os.makedirs(parent_dir, exist_ok=True)
        with open(target_file, "w") as file:
            file.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception:
        return f'Error: Cannot write to "{file_path}"'