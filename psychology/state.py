# psychology/state.py

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

# Where we persist Dante's current psychological snapshot
BASE_DIR = Path(__file__).resolve().parent
STATE_PATH = BASE_DIR / "psychology_state.json"


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _default_state() -> Dict[str, Any]:
    """Base schema for Dante's unified psychology snapshot."""
    return {
        "last_updated": _now_iso(),
        "personality": {
            # You can extend with Big Five, etc.
            "traits": {},          # e.g. {"openness": 0.4, "curiosity": 0.7}
            "notes": [],           # list of short text notes
        },
        "motivation": {
            # Mirrors what integrate_motivation sees
            "instincts": {},
            "drive_signals": {},
            "arousal_data": {},
            "needs_feedback": {},
            "expectancy": {},      # goal -> {"expectancy": float, "value": float}
            "sd_inputs": {},       # self-determination (autonomy, competence, relatedness...)
        },
        "attitude": {
            "behavior_events": [],     # last few behavior tokens
            "social_influence": None,  # float or None
            "pattern_observation": {}, # arbitrary numeric patterns
            "specific_attitudes": {},  # topic -> score
            "self_reflection_boost": None,
        },
        "emotion": {
            "physio": {},          # heart_rate, arousal, etc (normalized)
            "behavior": [],        # outward expressions
            "cognitive": [],       # appraisal phrases
        },
    }


def _deep_merge(base: Dict[str, Any], delta: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merge delta into base. Lists are replaced, dicts are merged,
    scalars are overwritten.
    """
    if not isinstance(delta, dict):
        return base

    for k, v in delta.items():
        if isinstance(v, dict):
            sub = base.get(k, {})
            if not isinstance(sub, dict):
                sub = {}
            base[k] = _deep_merge(sub, v)
        else:
            base[k] = v
    return base


# ─────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────

def load_psychology_state() -> Dict[str, Any]:
    """
    Load the unified psychology snapshot (personality, motivation, attitude, emotion).
    """
    state = _read_json(STATE_PATH, default=None)
    if not isinstance(state, dict):
        state = _default_state()

    # Ensure all expected top-level keys exist
    default = _default_state()
    for k, v in default.items():
        if k not in state:
            state[k] = v
    return state


def save_psychology_state(state: Dict[str, Any]) -> None:
    """
    Persist the unified psychology snapshot.
    """
    state["last_updated"] = _now_iso()
    _write_json(STATE_PATH, state)


def get_psychology_snapshot() -> Dict[str, Any]:
    """
    Convenience alias for load_psychology_state(), named for readability
    in things like the inner monologue.
    """
    return load_psychology_state()


# ─────────────────────────────────────────────────────────────
# Slice updaters (called from personality/motivation/attitude/emotion modules)
# ─────────────────────────────────────────────────────────────

def update_personality_slice(update: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge personality-related fields into the shared state.

    Typical `update` shape:
      {
        "traits": {...},
        "notes": ["short note about recent reflection"],
      }
    """
    state = load_psychology_state()
    persona = state.get("personality", {})
    if not isinstance(persona, dict):
        persona = {}
    persona = _deep_merge(persona, update or {})
    state["personality"] = persona
    save_psychology_state(state)
    return state


def update_motivation_slice(update: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge motivation-related fields into the shared state.

    Typical `update` is the dict produced in _parse_motivation_events.
    """
    state = load_psychology_state()
    mot = state.get("motivation", {})
    if not isinstance(mot, dict):
        mot = {}
    mot = _deep_merge(mot, update or {})
    state["motivation"] = mot
    save_psychology_state(state)
    return state


def update_attitude_slice(update: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge attitude-related fields into the shared state.

    Typical `update` is the dict produced in _parse_attitude_context.
    """
    state = load_psychology_state()
    att = state.get("attitude", {})
    if not isinstance(att, dict):
        att = {}

    # Special handling: behavior_events is a list we want to extend, not deep-merge
    behavior_events = update.get("behavior_events")
    if behavior_events:
        prev_events = att.get("behavior_events", [])
        if not isinstance(prev_events, list):
            prev_events = []
        # keep only last ~20 behavior events
        att["behavior_events"] = (prev_events + behavior_events)[-20:]
        # remove from update so _deep_merge doesn't overwrite
        update = dict(update)
        update.pop("behavior_events", None)

    att = _deep_merge(att, update or {})
    state["attitude"] = att
    save_psychology_state(state)
    return state


def update_emotion_slice(update: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge emotion-related fields into the shared state.

    Typical `update` is the dict produced in _parse_emotion_context.
    """
    state = load_psychology_state()
    emo = state.get("emotion", {})
    if not isinstance(emo, dict):
        emo = {}
    emo = _deep_merge(emo, update or {})
    state["emotion"] = emo
    save_psychology_state(state)
    return state


def reset_psychology_state() -> Dict[str, Any]:
    """
    Hard reset for debugging: wipe psychology_state.json and return a fresh default.
    """
    state = _default_state()
    save_psychology_state(state)
    return state
