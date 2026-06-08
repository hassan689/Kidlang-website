"""Safely run Kidlang source code by shelling out to the Kidlang interpreter.

The location of the Kidlang project (the folder containing ``main.py``) is
resolved in this order:

1. The ``KIDLANG_PATH`` environment variable, if set.
2. A few sensible default locations relative to this file.

This keeps a single source of truth: the website always runs the real
interpreter from the Kidlang repo instead of a duplicated copy.
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path

# How long a program is allowed to run before we kill it (seconds).
RUN_TIMEOUT = 5

# Candidate locations for the Kidlang project root (must contain main.py).
_DEFAULT_CANDIDATES = [
    Path(__file__).resolve().parent.parent.parent / "Kidlang",  # ../../Kidlang
    Path.home() / "Desktop" / "Kidlang",
]


def _resolve_kidlang_path() -> Path:
    env = os.environ.get("KIDLANG_PATH")
    candidates = [Path(env)] if env else []
    candidates.extend(_DEFAULT_CANDIDATES)

    for candidate in candidates:
        if (candidate / "main.py").is_file():
            return candidate.resolve()

    # Fall back to the first candidate so the error message is helpful.
    return (candidates[0] if candidates else Path.cwd()).resolve()


KIDLANG_PATH = _resolve_kidlang_path()


def run_kidlang(source_code: str):
    """Execute Kidlang ``source_code`` and return ``(output, error)`` strings."""
    if not (KIDLANG_PATH / "main.py").is_file():
        return "", (
            "Oops! I couldn't find the Kidlang interpreter. "
            "Set the KIDLANG_PATH environment variable to your Kidlang folder."
        )

    # Write the code to a temp .kid file. delete=False so it works on Windows
    # (the file can't be reopened by a child process while still open here).
    tmp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".kid", delete=False, encoding="utf-8"
    )
    try:
        tmp.write(source_code)
        tmp.close()

        result = subprocess.run(
            [sys.executable, "main.py", tmp.name],
            capture_output=True,
            text=True,
            timeout=RUN_TIMEOUT,
            cwd=str(KIDLANG_PATH),
        )
        return result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return "", "Oops! Your program took too long. Check for infinite loops."
    except Exception as exc:  # noqa: BLE001 - surface any failure to the user
        return "", f"Oops! Something went wrong: {exc}"
    finally:
        try:
            os.unlink(tmp.name)
        except OSError:
            pass
