# === identity/runtime/identity_loader.py ===
import json
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
IDENTITY_DIR = os.path.join(ROOT_DIR, "identity", "modules")


def load_identity_modules():
    identity = {}
    for fname in os.listdir(IDENTITY_DIR):
        if fname.endswith(".json"):
            fpath = os.path.join(IDENTITY_DIR, fname)
            with open(fpath, "r", encoding="utf-8") as f:
                identity[fname.replace(".json", "")] = json.load(f)
    return identity
