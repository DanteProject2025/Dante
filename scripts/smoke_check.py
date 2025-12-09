"""
Lightweight smoke check for Dante dependencies and module imports.
Run: python scripts/smoke_check.py
"""
import importlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def check_module(name: str):
    try:
        importlib.import_module(name)
        return True, None
    except Exception as e:
        return False, str(e)


def main():
    checks = {
        "chromadb": None,
        "sentence_transformers": None,
        "ollama_binary": None,
        "agent.agent": None,
        "memory.memory": None,
        "reflection.reflection": None,
        "psychology.psychology_engine": None,
    }

    ok, err = check_module("chromadb")
    checks["chromadb"] = err or "ok"

    ok, err = check_module("sentence_transformers")
    checks["sentence_transformers"] = err or "ok"

    checks["ollama_binary"] = (
        "ok" if shutil.which("ollama") else "missing (not in PATH)"
    )

    for m in ["agent.agent", "memory.memory", "reflection.reflection", "psychology.psychology_engine"]:
        ok, err = check_module(m)
        checks[m] = err or "ok"

    print("=== Dante Smoke Check ===")
    for k, v in checks.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
