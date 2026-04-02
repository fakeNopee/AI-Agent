import os
from google.genai import types


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (if string is empty the working directory itself is returned)",
            ),
        },
    ),
)



def get_files_info(working_directory, directory="."):
    working_directory_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_directory_abs, directory))
    

    # Will be True or False
    valid_target_dir = os.path.commonpath([working_directory_abs, target_dir]) == working_directory_abs

    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'
    text = []
    try:
        
        text.append("Result for current directory:")
        for thing in os.listdir(target_dir):
            current = os.path.normpath(os.path.join(target_dir, thing))
            if os.path.isdir(current):
                size = get_dir_size(thing, target_dir)
                text.append(f"- {thing}: file_size={size} bytes, is_dir={os.path.isdir(f"{target_dir}/{thing}")}")
            else:
                text.append(f"- {thing}: file_size={os.path.getsize(current)} bytes, is_dir={os.path.isdir(current)}")
    except Exception:
        return f'Error: Could not read "{target_dir}"'
        
    return text




def get_dir_size(wrk, dic):
    current = f"{dic}/{wrk}"
    size = 0
    for thing in os.listdir(current):
        if os.path.isdir(f"{current}/{thing}"):
            size += get_dir_size(f"{thing}", current)
            continue
        size += os.path.getsize(f"{dic}/{wrk}/{thing}")
    return size