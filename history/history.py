# history/history.py

import json
import os
from typing import Dict, List

# ─── CONFIG ──────────────────────────────────────────────────
# File where chat history is stored persistently
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "chat_history.json")
# ─────────────────────────────────────────────────────────────


def load_history() -> List[Dict[str, str]]:
    """
    Loads chat history from HISTORY_FILE. Returns a list of dicts:
      [{"role": "user", "content": "..."},
       {"role": "assistant", "content": "..."},
       ...]
    If file doesn't exist, returns an empty list.
    """
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def append_to_history(role: str, content: str) -> None:
    """
    Appends a single turn to the history file. Role is "user" or "assistant".
    """
    history = load_history()
    history.append({"role": role, "content": content})
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def clear_history() -> None:
    """
    Deletes the history file (starts fresh).
    """
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
