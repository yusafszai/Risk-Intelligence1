"""
File Tools — Read, write, list, and search files in the workspace.
"""
import os
import glob


def read_file(path):
    """Read the contents of a file."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return {"success": True, "content": f.read()}
    except Exception as e:
        return {"success": False, "error": str(e)}


def write_file(path, content):
    """Write content to a file, creating parent directories if needed."""
    try:
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "path": os.path.abspath(path)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def list_directory(path='.'):
    """List all files and folders in a directory."""
    try:
        items = []
        for name in sorted(os.listdir(path)):
            full = os.path.join(path, name)
            items.append({
                "name": name,
                "type": "directory" if os.path.isdir(full) else "file",
                "size": os.path.getsize(full) if os.path.isfile(full) else None
            })
        return {"success": True, "items": items}
    except Exception as e:
        return {"success": False, "error": str(e)}


def search_files(pattern, path='.'):
    """Search for files matching a glob pattern recursively."""
    try:
        matches = glob.glob(os.path.join(path, '**', pattern), recursive=True)
        return {"success": True, "matches": matches}
    except Exception as e:
        return {"success": False, "error": str(e)}


def append_file(path, content):
    """Append content to the end of a file."""
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "path": os.path.abspath(path)}
    except Exception as e:
        return {"success": False, "error": str(e)}


def open_in_vscode(path):
    """Open a file or directory in VS Code."""
    import subprocess
    paths_to_try = [
        "code", # If in PATH
        "/usr/local/bin/code",
        "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code",
        "/Volumes/VS Code/Visual Studio Code.app/Contents/Resources/app/bin/code" # User's current location
    ]
    
    for cmd in paths_to_try:
        try:
            subprocess.run([cmd, path], check=True)
            return {"success": True, "message": f"Opened {path} in VS Code"}
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
            
    return {"success": False, "error": "VS Code 'code' command not found. Please install it in PATH."}
