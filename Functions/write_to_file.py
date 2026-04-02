import os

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