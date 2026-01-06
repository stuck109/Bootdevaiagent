import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    working_path = os.path.abspath(working_directory)
    target_dir = os.path.abspath(os.path.normpath(os.path.join(working_path, file_path)))
    valid_target_dir = os.path.commonpath([working_path, target_dir]) == working_path
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_dir):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    
    try:
        command = ["python", target_dir]
        if args:
            command.extend(args)
        command_result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            timeout=30
        )
        if command_result.returncode != 0:
            return f'Process exited with code {command_result.returncode}'
        if not command_result.stdout and not command_result.stderr:
            return 'No output produced'
        return f'STDOUT: {command_result.stdout}\nSTDERR: {command_result.stderr}'
    except Exception as e:
        return f"Error: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Working directory for the Python file to run",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the Python file to run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Arguments to pass to the Python file",
            ),
        },
    ),
)