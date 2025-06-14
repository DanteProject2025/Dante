# code_memory/static_check.py
"""
Lightweight static analysis helpers.
"""

import pathlib
import subprocess
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[1]


def pylint_report(file_path: str) -> str:
    """Return top pylint warnings (first 20 lines)."""
    result = subprocess.run(
        [
            "pylint",
            "--disable=all",
            "--enable=unused-import,unused-variable,too-many-locals",
            file_path,
        ],
        capture_output=True,
        text=True,
    )
    return "\n".join(result.stdout.splitlines()[:20]) or "No major issues found."


def long_function_report(file_path: str, thresh: int = 200) -> str:
    """Detect overly long functions."""
    import ast
    import inspect

    warnings = []
    tree = ast.parse(pathlib.Path(file_path).read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            length = node.body[-1].lineno - node.lineno + 1
            if length > thresh:
                warnings.append(f"Function {node.name} is {length} lines long.")
    return "\n".join(warnings) if warnings else "No oversized functions."
