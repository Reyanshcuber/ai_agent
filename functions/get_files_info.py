import os

from google.genai import types
schema_get_files_info = {
    "name": "get_files_info",
    "description": "List files and directories in a given directory.",
    "parameters": {
        "type": types.Type.OBJECT,
        "properties": {
            "directory": {
                "type": types.Type.STRING,
                "description": "The directory to list files from. Defaults to the current directory."
            }
        },
        "required": []
    }
}

# -------- get_file_content --------
schema_get_file_content = {
    "name": "get_file_content",
    "description": "Read and return the contents of a file.",
    "parameters": {
        "type": types.Type.OBJECT,
        "properties": {
            "file_path": {
                "type": types.Type.STRING,
                "description": "Path to the file whose contents should be read."
            }
        },
        "required": ["file_path"]
    }
}

# -------- run_python_file --------
schema_run_python_file = {
    "name": "run_python_file",
    "description": "Execute a Python file with optional command-line arguments.",
    "parameters": {
        "type": types.Type.OBJECT,
        "properties": {
            "file_path": {
                "type": types.Type.STRING,
                "description": "Path to the Python file to execute."
            },
            "args": {
                "type": types.Type.ARRAY,
                "items": {
                    "type": types.Type.STRING
                },
                "description": "Optional command-line arguments to pass to the Python file."
            }
        },
        "required": ["file_path"]
    }
}

# -------- write_file --------
schema_write_file = {
    "name": "write_file",
    "description": "Write or overwrite a file with the provided content.",
    "parameters": {
        "type": types.Type.OBJECT,
        "properties": {
            "file_path": {
                "type": types.Type.STRING,
                "description": "Path to the file to write."
            },
            "content": {
                "type": types.Type.STRING,
                "description": "The content to write to the file."
            }
        },
        "required": ["file_path", "content"]
    }
}

def get_files_info(working_directory, directory="."):
    try:
        # Treat a request for the filesystem root as a request
        # for the working directory root in this sandboxed context.
        if directory == "/":
            directory = "."
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        if os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs:
            pass
        else:
            return (f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        if os.path.isdir(target_dir)==False:
            return (f'Error: "{directory}" is not a directory')
        lines=[]
        for items in  os.listdir(target_dir):
            item_path = os.path.join(target_dir, items)
            item_size = os.path.getsize(item_path)
            lines.append(f'- {items}: file_size={item_size} bytes, is_dir={os.path.isdir(item_path)}')
    except Exception as e:
        return f"Error: {str(e)}"
    
    return "\n".join(lines)
  

 
