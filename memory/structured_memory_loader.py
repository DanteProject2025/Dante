# dante/memory/structured_memory_loader.py

import json
import os

MEMORY_ROOT = os.path.dirname(__file__)


def load_json_modules_from(folder: str) -> dict:
    folder_path = os.path.join(MEMORY_ROOT, folder)
    modules = {}
    for fname in os.listdir(folder_path):
        if fname.endswith(".json"):
            full_path = os.path.join(folder_path, fname)
            with open(full_path, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    key = fname.replace(".json", "")
                    modules[key] = data
                except Exception as e:
                    print(f"[StructuredMemory] Failed to load {fname}: {e}")
    return modules


def load_all_structured_memory():
    return {
        "learning": load_json_modules_from("learning"),
        "development": load_json_modules_from("development"),
        "memory_types": load_json_modules_from("memory_types"),
    }
