import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    working_path = os.path.abspath(working_directory)
    target_dir = os.path.abspath(os.path.normpath(os.path.join(working_directory, file_path)))
    valid_target_dir = os.path.commonpath([working_path, target_dir]) == working_path
    if not valid_target_dir:
        return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_dir):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(target_dir, "r", encoding="utf-8") as f:
            content = f.read(MAX_CHARS)
            # After reading the first MAX_CHARS...
            if f.read(1):
                return f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f"Error: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists the content of a specified file to a maximum of MAX_CHARS characters, truncated if necessary",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file to list content from"),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content of the file up to MAX_CHARS characters"),
        },
    ),
)