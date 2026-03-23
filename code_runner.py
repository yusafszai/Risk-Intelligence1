"""
Code Runner — Execute code in a sandboxed subprocess with timeout.
Supports Python, JavaScript, Bash.
"""
import subprocess
import tempfile
import os


LANG_CONFIG = {
    "python":     {"ext": ".py",  "cmd": ["python3"]},
    "javascript": {"ext": ".js",  "cmd": ["node"]},
    "bash":       {"ext": ".sh",  "cmd": ["bash"]},
    "shell":      {"ext": ".sh",  "cmd": ["bash"]},
}


def run_code(code, language="python", timeout=30):
    """Execute a code string in a temporary file and return results."""
    config = LANG_CONFIG.get(language, LANG_CONFIG["python"])

    try:
        with tempfile.NamedTemporaryFile(
            mode='w', suffix=config["ext"], delete=False, encoding='utf-8'
        ) as f:
            f.write(code)
            temp_path = f.name

        process = subprocess.run(
            config["cmd"] + [temp_path],
            capture_output=True,
            text=True,
            timeout=timeout
        )

        return {
            "success": process.returncode == 0,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "returncode": process.returncode
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out after {timeout}s", "stdout": "", "stderr": ""}
    except Exception as e:
        return {"success": False, "error": str(e), "stdout": "", "stderr": ""}
    finally:
        try:
            os.unlink(temp_path)
        except (OSError, UnboundLocalError):
            pass


def run_file(file_path, language="python", timeout=30):
    """Execute an existing file and return results."""
    config = LANG_CONFIG.get(language, LANG_CONFIG["python"])

    try:
        process = subprocess.run(
            config["cmd"] + [file_path],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            "success": process.returncode == 0,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "returncode": process.returncode
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Execution timed out after {timeout}s", "stdout": "", "stderr": ""}
    except Exception as e:
        return {"success": False, "error": str(e), "stdout": "", "stderr": ""}
