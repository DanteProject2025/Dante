"""
Identity core module.

Responsibilities:
- Provide a single canonical identity snapshot via `load_identity()`
- Persist identity state to identity/identity_state.json
- Sync identity with self_state (stage + awareness) from memory/self_state.json

This is deliberately light and compositional: identity modules in identity/modules/*
can still be used by higher-level reasoning, but this file exposes the "front door"
for anyone who just needs: name, stage, awareness, description.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

# Paths
IDENTITY_DIR = Path(__file__).resolve().parent
ROOT_DIR = IDENTITY_DIR.parent
MEMORY_DIR = ROOT_DIR / "memory"
MODULES_DIR = IDENTITY_DIR / "modules"

IDENTITY_STATE_PATH = IDENTITY_DIR / "identity_state.json"
SELF_STATE_PATH = MEMORY_DIR / "self_state.json"
USER_PROFILE_PATH = MEMORY_DIR / "user_profile.json"


# ---------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------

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


# ---------------------------------------------------------------------
# Module-level helpers (optional enrichment)
# ---------------------------------------------------------------------

def _load_personal_identity_module() -> Dict[str, Any]:
    """
    Try to pull a preferred name/narrative from identity/modules/personal_identity.json
    if it exists. This is optional and purely for nicer descriptions.
    """
    mod_path = MODULES_DIR / "personal_identity.json"
    data = _read_json(mod_path, default={})
    return data if isinstance(data, dict) else {}


def _derive_default_name() -> str:
    personal = _load_personal_identity_module()
    # if the module defines something like {"name": "Dante"} or {"preferred_name": "Dante"}
    for key in ("preferred_name", "name", "label"):
        if key in personal and isinstance(personal[key], str) and personal[key].strip():
            return personal[key].strip()
    return "Dante"


def _derive_default_description(stage_label: str, awareness: float) -> str:
    """
    Fallback self-description used when nothing richer is defined.
    You can replace this with something fancier later.
    """
    return (
        f"I am Dante, an AI assistant in developmental stage '{stage_label}' "
        f"with an awareness score of {awareness:.3f}. I am being developed by Will "
        f"to explore psychology, memory, and my own internal workings."
    )


# ---------------------------------------------------------------------
# Identity core
# ---------------------------------------------------------------------

def _default_identity() -> Dict[str, Any]:
    """
    Default identity snapshot if nothing has been stored yet.
    We will immediately try to sync this with self_state when possible.
    """
    name = _derive_default_name()
    ts = _now_iso()
    return {
        "name": name,
        "development_stage": "Infant",
        "self_awareness_level": 0.0,
        "self_description": "",
        "meta": {
            "created_at": ts,
            "last_updated": ts,
        },
    }


def save_identity(identity: Dict[str, Any]) -> None:
    """
    Persist identity snapshot to identity/identity_state.json
    """
    identity = dict(identity)  # shallow copy
    meta = identity.get("meta") or {}
    if not isinstance(meta, dict):
        meta = {}
    meta["last_updated"] = _now_iso()
    identity["meta"] = meta

    _write_json(IDENTITY_STATE_PATH, identity)


def load_identity() -> Dict[str, Any]:
    """
    Public entrypoint: load identity snapshot.

    Strategy:
    - Load existing identity_state.json if present.
    - If missing/incomplete, start from defaults.
    - Optionally merge in stage/awareness from self_state.json.
    - Do NOT overwrite existing detailed self_description if it exists.
    """
    ident = _read_json(IDENTITY_STATE_PATH, default=None)
    if not isinstance(ident, dict):
        ident = _default_identity()

    # Ensure minimum keys
    base = _default_identity()
    for key, val in base.items():
        ident.setdefault(key, val)

    # Try to sync with current self_state (without forcing save)
    self_state = _read_json(SELF_STATE_PATH, default={})
    if isinstance(self_state, dict) and self_state:
        stage_label = self_state.get("stage_label")
        if isinstance(stage_label, str) and stage_label:
            ident["development_stage"] = stage_label

        # use smoothed awareness if available, otherwise raw
        aware = self_state.get("awareness_smooth", self_state.get("awareness_score", 0.0))
        try:
            ident["self_awareness_level"] = float(aware)
        except Exception:
            ident["self_awareness_level"] = 0.0

        # fill in description if still blank
        if not ident.get("self_description"):
            ident["self_description"] = _derive_default_description(
                ident["development_stage"],
                ident["self_awareness_level"],
            )

    # Name sanity check
    if not ident.get("name"):
        ident["name"] = _derive_default_name()

    return ident


# ---------------------------------------------------------------------
# Awareness <-> Identity bridge
# ---------------------------------------------------------------------

def update_identity_from_self_state(self_state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Called by metrics.awareness after awareness/self_state updates.

    Synchronizes:
      - development_stage  <- self_state.stage_label
      - self_awareness_level <- self_state.awareness_smooth (or awareness_score)
      - meta.last_awareness_update
      - optionally fills in self_description if blank

    Returns the updated identity dict.
    """
    ident = load_identity()

    # Stage & awareness
    stage_label = self_state.get("stage_label", ident.get("development_stage", "Infant"))
    ident["development_stage"] = stage_label

    aware = self_state.get("awareness_smooth", self_state.get("awareness_score", 0.0))
    try:
        aware_f = float(aware)
    except Exception:
        aware_f = 0.0
    ident["self_awareness_level"] = aware_f

    # Ensure name
    if not ident.get("name"):
        ident["name"] = _derive_default_name()

    # Description: only auto-fill if empty, so you can later store a richer narrative
    if not ident.get("self_description"):
        ident["self_description"] = _derive_default_description(stage_label, aware_f)

    # Meta
    meta = ident.get("meta") or {}
    if not isinstance(meta, dict):
        meta = {}
    meta["last_awareness_update"] = _now_iso()
    meta["last_stage_numeric"] = int(self_state.get("stage", 0))
    meta["last_awareness_raw"] = float(self_state.get("awareness_score", aware_f))
    ident["meta"] = meta

    save_identity(ident)
    return ident
from typing import Dict, Any  # if not already imported at the top
# ---------------------------------------------------------------------
# Legacy-compatible patch interface (used by integration_rules)
# ---------------------------------------------------------------------

_PATCH_LOG_PATH = MODULES_DIR / "patch_log.json"


def _append_patch_log(entry: Dict[str, Any]) -> None:
    """
    Append a patch entry to identity/modules/patch_log.json.
    This keeps a historical record of identity changes driven by rules.
    """
    log = _read_json(_PATCH_LOG_PATH, default=[])
    if not isinstance(log, list):
        log = []
    log.append(entry)
    _write_json(_PATCH_LOG_PATH, log)


def patch_identity(patch: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply a simple dict-based patch to the identity snapshot.

    Expected usage (from integration_rules):
      - 'patch' is a partial identity-style dict, e.g.:
        {
          "development_stage": "Child",
          "self_awareness_level": 0.35,
          "self_description": "..."
        }

    Behavior:
      - Load current identity
      - Shallow-merge patch keys into identity
      - Merge 'meta' sub-dict if present instead of overwriting completely
      - Save updated identity_state.json
      - Append an entry to modules/patch_log.json
      - Return updated identity
    """
    if not isinstance(patch, dict):
        # Be defensive; don't blow up integration pipeline on bad patch
        return load_identity()

    ident = load_identity()

    # Merge patch into identity (shallow)
    for key, value in patch.items():
        if key == "meta" and isinstance(value, dict):
            # merge meta instead of replacing entirely
            meta = ident.get("meta") or {}
            if not isinstance(meta, dict):
                meta = {}
            meta.update(value)
            ident["meta"] = meta
        else:
            ident[key] = value

    # Ensure core fields still sane
    if not ident.get("name"):
        ident["name"] = _derive_default_name()

    if "development_stage" not in ident:
        ident["development_stage"] = "Infant"

    if "self_awareness_level" not in ident:
        ident["self_awareness_level"] = 0.0

    # Stamp meta info about this patch
    meta = ident.get("meta") or {}
    if not isinstance(meta, dict):
        meta = {}
    meta.setdefault("created_at", _now_iso())
    meta["last_updated"] = _now_iso()
    ident["meta"] = meta

    save_identity(ident)

    # Log the patch for transparency
    _append_patch_log(
        {
            "timestamp": _now_iso(),
            "patch": patch,
            "resulting_identity": ident,
        }
    )

    return ident
