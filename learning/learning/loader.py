import json
import os


def load_learning_module(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_all_learning_modules():
    directory = os.path.dirname(__file__)
    modules = {}
    for file in os.listdir(directory):
        if file.endswith(".json") and file != "loader.py":
            name = file.replace(".json", "")
            try:
                modules[name] = load_learning_module(os.path.join(directory, file))
            except Exception as e:
                print(f"[ERROR] Failed to load {file}: {e}")
    return modules
