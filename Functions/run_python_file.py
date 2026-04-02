import os
import subprocess


def run_python_file(working_directory, file_path, args=None):

    working_directory_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_directory_abs, file_path))
    parent_dir = os.path.dirname(target_file)

    # Will be True or False
    valid_target_file = os.path.commonpath([working_directory_abs, target_file]) == working_directory_abs

    if not valid_target_file:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'


        
    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'


    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'

    command = ["python", target_file]
    try:
        if args:
            command.extend(args)
        
        mike = subprocess.run(command, check=True, capture_output=True, text=True, timeout=30, cwd=parent_dir)

        output = ""
        if not mike.stdout and not mike.stderr:
            output = output + "No output produced"
        if mike.returncode != 0:
            output = output + f"Process exited with code {mike.returncode}"
        if mike.stdout: 
            output = output + f"STDOUT: {mike.stdout}"
        if mike.stderr:
            output = output + f"STDERR: {mike.stderr}"
        
        return output


    except Exception as e:
        return f"Error: executing Python file: {e}"