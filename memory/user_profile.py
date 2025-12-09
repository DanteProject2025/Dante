import json
import json
import os
from typing import Dict, Optional

PROFILE_PATH = os.path.join(os.path.dirname(__file__), "user_profile.json")
DEFAULT_PROFILE = {
    "name": "Will",
    "role": "developer",
    "goal": "develop Dante into a realistic conversationalist and shift focus away from urea experiments.",
}


def load_user_profile() -> Dict[str, Optional[str]]:
    if os.path.exists(PROFILE_PATH):
        try:
            with open(PROFILE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                for key, default_val in DEFAULT_PROFILE.items():
                    data.setdefault(key, default_val)
                return data
        except Exception:
            pass
    return DEFAULT_PROFILE.copy()


def save_user_profile(profile: Dict[str, Optional[str]]) -> None:
    payload = {
        "name": profile.get("name"),
        "role": profile.get("role", DEFAULT_PROFILE["role"]),
        "goal": profile.get("goal", DEFAULT_PROFILE["goal"]),
    }
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    with open(PROFILE_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
