# identity/identity.py

import json
import os

IDENTITY_FILE = os.path.join(os.path.dirname(__file__), "identity.json")

def load_identity():
    if not os.path.exists(IDENTITY_FILE):
        raise FileNotFoundError(f"Identity file not found at {IDENTITY_FILE}")
    with open(IDENTITY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)