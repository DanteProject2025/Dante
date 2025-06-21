# memory/structured_memory_loader.py

import os
import json
from typing import Dict, Any

MEMORY_ROOT = os.path.dirname(__file__)


def load_json_modules_from(folder: str) -> Dict[str, Any]:
    """
    Load all JSON files from the given subfolder under memory/.
    Returns a dict mapping filename (sans “.json”) to its parsed content.
    If that subfolder does not exist, returns {} without error.
    """
    folder_path = os.path.join(MEMORY_ROOT, folder)
    if not os.path.isdir(folder_path):
        # no such folder → nothing to load
        return {}

    modules: Dict[str, Any] = {}
    for fname in os.listdir(folder_path):
        if not fname.endswith(".json"):
            continue
        full_path = os.path.join(folder_path, fname)
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            key = fname[:-5]  # strip “.json”
            modules[key] = data
        except Exception as e:
            print(f"[StructuredMemory] Failed to load {fname}: {e}")
    return modules


def load_all_structured_memory() -> Dict[str, Dict[str, Any]]:
    """
    Load every structured‐memory subfolder under memory/ if it exists.
    """
    return {
        "learning": load_json_modules_from("learning"),
        "development": load_json_modules_from("development"),
        "memory_types": load_json_modules_from("memory_types"),
        # extend for new folders as you add them
    }
