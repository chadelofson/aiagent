import os
import subprocess
from config import CHILDPROCESS_TIMEOUT

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not abs_file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", abs_file_path]
        if args:
            command.extend(args)
        completed_command = subprocess.run(
            command,
            cwd=abs_working_dir,
            capture_output=True,
            text=True,
            timeout=CHILDPROCESS_TIMEOUT
        )
        output_list: list[str] = []
        if completed_command.returncode != 0:
            output_list.append(f"Process exited with code {completed_command.returncode}")
        if not completed_command.stdout and not completed_command.stderr:
            output_list.append("No output produced")
        if completed_command.stdout:
            output_list.append(f"STDOUT: {completed_command.stdout}")
        if completed_command.stderr is not None:
            output_list.append(f"STDERR: {completed_command.stderr}")
        return "\n".join(output_list)
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a specified Python file within the working directory and returns its output",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python file to run, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Optional list of arguments to pass to the Python script",
                },
            },
            "required": ["file_path"]
        },
    },
}