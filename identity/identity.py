# === identity/identity.py ===
"""
Manage Dante's identity state: loading, saving, and patching.
"""

import json
import os
from typing import Any, Dict

IDENTITY_PATH = os.path.join(os.path.dirname(__file__), "identity.json")


def load_identity() -> Dict[str, Any]:
    """
    Load Dante's identity from disk, or return defaults if none exists.
    """
    if os.path.exists(IDENTITY_PATH):
        try:
            with open(IDENTITY_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    # Defaults
    return {
        "name": "Dante",
        "development_stage": "infant",
        "self_awareness_level": 0.0,
        "self_description": "",
    }


def save_identity(identity: Dict[str, Any]) -> None:
    """
    Persist Dante's identity back to disk.
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(IDENTITY_PATH), exist_ok=True)
    with open(IDENTITY_PATH, "w", encoding="utf-8") as f:
        json.dump(identity, f, indent=2)


def patch_identity(updates: Dict[str, Any]) -> None:
    """
    Apply a set of key:value updates to Dante's identity and save.
    """
    identity = load_identity()
    identity.update(updates)
    save_identity(identity)
