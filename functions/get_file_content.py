import os

def get_file_content(working_directory, file_path=None, path=None):
    # Accept either `file_path` or `path` (some callers use `path`)
    target_rel = file_path if file_path is not None else path
    if target_rel is None:
        return 'Error: No file path provided'

    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, target_rel))

        if os.path.commonpath([working_dir_abs, target_file]) != working_dir_abs:
            return (f'Error: Cannot read "{target_rel}" as it is outside the permitted working directory')
        if not os.path.isfile(target_file):
            return (f'Error: File not found or is not a regular file: "{target_rel}"')

        with open(target_file, 'r') as file:
            content = file.read(10000)
            if file.read(1):
                content += f'[...File "{target_rel}" truncated at 10000 characters]'
    except Exception as e:
        return f"Error: {str(e)}"

    return content