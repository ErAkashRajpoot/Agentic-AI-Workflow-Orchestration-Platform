"""
code_executor.py
------------------
Sandboxed Python code execution via subprocess with timeout.

Security measures:
1. Runs in a subprocess (isolated from main process)
2. Hard timeout (default 10 seconds)
3. Output size limit (max 5000 chars)
4. Blocks dangerous imports (os.system, subprocess, etc.)

Can be used as:
1. A standalone function: execute_code("print(2+2)")
2. A LangChain tool: code_executor_tool (for agent bind_tools)
"""

import subprocess
import sys
import tempfile
import os

from langchain_core.tools import tool
from utils.logger import log_info, log_error

# Imports that are blocked for safety
BLOCKED_PATTERNS = [
    "os.system", "os.popen", "subprocess", "shutil.rmtree",
    "__import__", "exec(", "eval(", "compile(",
    "open(", "write(", "unlink", "rmdir", "remove(",
]

MAX_OUTPUT_CHARS = 5000
DEFAULT_TIMEOUT = 10  # seconds


def _check_safety(code: str) -> tuple[bool, str]:
    """Check if code contains dangerous patterns."""
    code_lower = code.lower()
    for pattern in BLOCKED_PATTERNS:
        if pattern.lower() in code_lower:
            return False, f"Blocked: code contains '{pattern}' which is not allowed for safety."
    return True, ""


def execute_code(code: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    """
    Execute Python code in a sandboxed subprocess with timeout.
    Returns stdout output or error message.
    """
    log_info(f"[Code Executor] Running code ({len(code)} chars)...")

    # Safety check
    is_safe, reason = _check_safety(code)
    if not is_safe:
        log_error(f"[Code Executor] Safety block: {reason}")
        return f"[Code Executor] {reason}"

    # Write code to temp file
    temp_dir = tempfile.mkdtemp()
    temp_file = os.path.join(temp_dir, "user_code.py")

    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(code)

        # Execute in subprocess with timeout
        result = subprocess.run(
            [sys.executable, temp_file],
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=temp_dir,
        )

        stdout = result.stdout[:MAX_OUTPUT_CHARS] if result.stdout else ""
        stderr = result.stderr[:MAX_OUTPUT_CHARS] if result.stderr else ""

        if result.returncode == 0:
            output = f"**✅ Code executed successfully**\n\n"
            if stdout:
                output += f"**Output:**\n```\n{stdout}\n```"
            else:
                output += "*No output produced.*"
            log_info(f"[Code Executor] Success (exit code 0)")
            return output
        else:
            output = f"**❌ Code execution failed** (exit code: {result.returncode})\n\n"
            if stderr:
                output += f"**Error:**\n```\n{stderr}\n```"
            if stdout:
                output += f"\n**Partial Output:**\n```\n{stdout}\n```"
            log_error(f"[Code Executor] Failed: {stderr[:200]}")
            return output

    except subprocess.TimeoutExpired:
        log_error(f"[Code Executor] Timeout after {timeout}s")
        return f"[Code Executor] **⏰ Timeout** — code exceeded {timeout} second limit."

    except Exception as e:
        log_error(f"[Code Executor] Error: {e}")
        return f"[Code Executor] Error: {str(e)}"

    finally:
        # Cleanup temp files
        try:
            os.remove(temp_file)
            os.rmdir(temp_dir)
        except OSError:
            pass


@tool
def code_executor_tool(code: str) -> str:
    """Execute Python code and return the output. Use this to run calculations, test algorithms, generate data, or verify code. Input should be valid Python code as a string. The code runs in a sandboxed environment with a 10-second timeout. Print statements will capture output."""
    return execute_code(code)
