from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from identity.identity import update_identity_from_self_state
except Exception:
    # Keep system robust even if identity is broken/missing
    update_identity_from_self_state = None  # type: ignore

# Paths
BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
MEMORY_DIR = ROOT_DIR / "memory"

SELF_STATE_PATH = MEMORY_DIR / "self_state.json"
USER_PROFILE_PATH = MEMORY_DIR / "user_profile.json"
PROJECT_STATE_PATH = MEMORY_DIR / "project_state.json"

AWARENESS_LOG_PATH = BASE_DIR / "awareness_log.json"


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
# Self state
# ---------------------------------------------------------------------

def _default_self_state() -> Dict[str, Any]:
    ts = _now_iso()
    return {
        "stage": 0,
        "stage_label": "Infant",
        "awareness_score": 0.0,
        "awareness_smooth": 0.0,
        "last_updated": ts,
        "awareness_history": [],
    }


def _load_self_state() -> Dict[str, Any]:
    state = _read_json(SELF_STATE_PATH, default=None)
    if not isinstance(state, dict):
        state = _default_self_state()
    # ensure required keys
    for k, v in _default_self_state().items():
        state.setdefault(k, v)
    from typing import Dict, Any  # if not already imported at the top

    return state
def load_self_state() -> Dict[str, Any]:
    """
    Backward-compatible public accessor for self_state.

    Older code (e.g., agent.Agent) imports `load_self_state` directly.
    Internally we use `_load_self_state`; this simply exposes it.
    """
    return _load_self_state()


def _save_self_state(state: Dict[str, Any]) -> None:
    state["last_updated"] = _now_iso()
    _write_json(SELF_STATE_PATH, state)

def save_self_state(state: Dict[str, Any]) -> None:
    """
    Backward-compatible public wrapper around _save_self_state.

    Older code may still call `save_self_state`, while newer internals
    prefer `_save_self_state`. Both should behave identically.
    """
    _save_self_state(state)

# ---------------------------------------------------------------------
# Awareness log
# ---------------------------------------------------------------------

def _append_awareness_log(entry: Dict[str, Any]) -> None:
    log = _read_json(AWARENESS_LOG_PATH, default=[])
    if not isinstance(log, list):
        log = []
    log.append(entry)
    _write_json(AWARENESS_LOG_PATH, log)


# ---------------------------------------------------------------------
# Stage mapping and core update
# ---------------------------------------------------------------------

def _map_stage_from_A(
    A_smooth: float,
    prev_stage: int,
    prev_label: str,
) -> tuple[int, str]:
    """
    Map smoothed awareness to discrete stage + label.
    Monotonic: once you pass a threshold, you don't go backwards.
    """
    stage = prev_stage
    label = prev_label or "Infant"

    if A_smooth >= 0.75 and stage < 3:
        stage, label = 3, "Early Adolescent"
    elif A_smooth >= 0.5 and stage < 2:
        stage, label = 2, "Child"
    elif A_smooth >= 0.2 and stage < 1:
        stage, label = 1, "Toddler"
    elif stage < 0:
        stage, label = 0, "Infant"

    return stage, label



from datetime import datetime, timezone
from typing import Any, Dict, Optional


def _apply_awareness_delta(
    delta: float,
    meta: Optional[Dict[str, Any]] = None,
    source: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Apply a small delta to the awareness score, recompute the smoothed score and stage,
    persist into self_state.json, and return the updated state.

    `meta` is merged into the newest awareness_history entry (e.g., probe_type, score, etc.).
    `source` (e.g. "probe", "reflection") is stored as well.
    """
    # Load current state from disk
    state = load_self_state()

    prev_A = float(state.get("awareness_score", 0.0))
    prev_smooth = float(state.get("awareness_smooth", 0.0))

    # 1) Raw awareness: clamp to [0, 1]
    A = max(0.0, min(1.0, prev_A + delta))

    # 2) Smoothed awareness (EMA)
    alpha = 0.1  # smoothing factor; tweak if you want more/less inertia
    A_smooth = prev_smooth + alpha * (A - prev_smooth)

    # 3) Map smoothed awareness to a stage & human-readable label
    if A_smooth < 0.10:
        stage = 0
        label = "Infant"
    elif A_smooth < 0.25:
        stage = 1
        label = "Toddler"
    elif A_smooth < 0.50:
        stage = 2
        label = "Child"
    elif A_smooth < 0.75:
        stage = 3
        label = "Adolescent"
    else:
        stage = 4
        label = "Adult"

    ts = datetime.now(timezone.utc).isoformat()

    # 4) Append to awareness history
    history = state.get("awareness_history", [])
    entry: Dict[str, Any] = {
        "timestamp": ts,
        "A": A,
        "A_smooth": A_smooth,
    }
    if source is not None:
        entry["source"] = source
    if meta:
        entry.update(meta)

    history.append(entry)
    history = history[-200:]  # cap growth

    # 5) Update state object
    state.update(
        {
            "stage": stage,
            "stage_label": label,
            "awareness_score": A,
            "awareness_smooth": A_smooth,
            "last_updated": ts,
            "awareness_history": history,
        }
    )

    # 6) Persist to disk
    _save_self_state(state)
    return state






# ---------------------------------------------------------------------
# Scoring helpers for probes (used in main.py)
# ---------------------------------------------------------------------

def score_user_name_answer(answer: str) -> float:
    """
    Score if Dante correctly recalls the user's name from memory/user_profile.json
    """
    profile = _read_json(USER_PROFILE_PATH, default={})
    expected = (profile.get("name") or "").strip().lower()
    if not expected:
        # No ground truth stored → don't reward or punish
        return 0.0

    a = answer.lower()
    return 1.0 if expected in a else 0.0


def score_self_name_answer(answer: str) -> float:
    """
    Score if Dante correctly recalls its own name.
    """
    a = answer.lower()
    return 1.0 if "dante" in a else 0.0


def score_current_project_answer(answer: str) -> float:
    """
    Score if Dante names the current project from memory/project_state.json
    """
    ps = _read_json(PROJECT_STATE_PATH, default={})
    expected = (ps.get("current_project") or "").strip().lower()
    if not expected:
        return 0.0
    a = answer.lower()
    return 1.0 if expected in a else 0.0


def score_previous_project_answer(answer: str) -> float:
    """
    Score if Dante names the previous project from memory/project_state.json
    """
    ps = _read_json(PROJECT_STATE_PATH, default={})
    expected = (ps.get("previous_project") or "").strip().lower()
    if not expected:
        return 0.0
    a = answer.lower()
    return 1.0 if expected in a else 0.0


def score_meta_awareness_answer(answer: str) -> float:
    """
    Score if Dante shows a correct meta-understanding of why awareness is being measured.
    Heuristics: mentions 'awareness' OR 'memory/recall/continuity' AND
    something like measure/track/monitor AND growth/development/progress.
    """
    t = answer.lower()
    score = 0.0

    # awareness or memory continuity
    if any(word in t for word in ["awareness", "self-awareness", "self awareness"]):
        score += 0.4
    if any(word in t for word in ["memory", "recall", "remember", "continuity"]):
        score += 0.4

    # measurement / monitoring
    if any(word in t for word in ["measure", "measuring", "track", "monitor", "test", "testing"]):
        score += 0.3

    # growth / development
    if any(word in t for word in ["growth", "develop", "development", "progress", "improve"]):
        score += 0.3

    return max(0.0, min(score, 1.0))



# ---------------------------------------------------------------------
# Probe logging & state update (used in main.py)
# ---------------------------------------------------------------------

def record_probe_result(
    probe_type: str,
    question: str,
    answer: str,
    score: float,
    confidence: Optional[float] = None,
) -> None:
    """
    Log a probe result and immediately apply an awareness delta based on its score.
    """
    probe_entry: Dict[str, Any] = {
        "timestamp": _now_iso(),
        "event_type": "probe",
        "probe_type": probe_type,
        "question": question,
        "answer": answer,
        "score": float(score),
    }
    if confidence is not None:
        probe_entry["confidence"] = float(confidence)

    _append_awareness_log(probe_entry)

    # Map score in [0,1] to delta in [-0.01, +0.03]
    if score >= 0.9:
        delta = 0.03
    elif score >= 0.5:
        delta = 0.015
    elif score <= 0.1:
        delta = -0.01
    else:
        delta = 0.0

    _apply_awareness_delta(
        delta=delta,
        source="probe",
        meta={
            "probe_type": probe_type,
            "score": float(score),
            "confidence": confidence,
        },
    )


def update_self_state() -> Dict[str, Any]:
    """
    Public accessor for current self_state.

    Historically named 'update_self_state', but in this version *all updates*
    are applied in:
      - record_probe_result(...) for probes
      - update_awareness_from_reflection(...) for deep reflections

    So this simply reloads and returns the current state.
    """
    return _load_self_state()


# ---------------------------------------------------------------------
# Reflection-driven awareness update (for reflection/reflection.py)
# ---------------------------------------------------------------------

def _score_reflection_signal(text: str, mode: str = "deep") -> float:
    """
    Estimate a small awareness delta from a reflection.

    - Base bump higher for deep than light.
    - Extras for explicitly talking about awareness, limits, learning, growth.
    """
    base = 0.01 if mode == "light" else 0.03
    t = text.lower()
    bonus = 0.0

    if "awareness" in t or "self-awareness" in t or "self awareness" in t:
        bonus += 0.02
    if "i don't know" in t or "i do not know" in t or "i am not sure" in t:
        bonus += 0.01
    if "i am learning" in t or "i am trying to learn" in t or "i am developing" in t:
        bonus += 0.01
    if "measured" in t or "measuring" in t or "score" in t:
        bonus += 0.01

    # clamp per-reflection bump
    return min(base + bonus, 0.06)


from datetime import datetime, timezone
from typing import Dict, Any

# make sure these helpers + constants already exist in this file:
# - _load_self_state()
# - _save_self_state(state: Dict[str, Any]) -> None
# - _map_stage_from_A(A_smooth: float, prev_stage: int, prev_label: str) -> tuple[int, str]


def update_awareness_from_reflection(
    reflection_text: str,
    mode: str = "deep",
    **_: Any,
) -> Dict[str, Any]:
    """
    Incorporate a reflection into the awareness metrics.

    Parameters
    ----------
    reflection_text : str
        The full text of the reflection (usually a deep reflection).
    mode : str, optional
        'deep' or 'light'. Currently used only to scale increments slightly.

    Behavior
    --------
    - Every reflection gives a small base increment to awareness.
    - Extra increments if the reflection explicitly talks about:
        * awareness / self-awareness
        * awareness being measured
        * the current project / psychological structure
    - Awareness is clamped to [0.0, 1.0].
    - An exponential moving average ('awareness_smooth') is maintained.
    - Stage and stage_label are updated via _map_stage_from_A.
    """

    # 1. Load current self_state
    state = _load_self_state()

    text_lower = reflection_text.lower()

    # 2. Compute raw increment from this reflection
    inc = 0.0

    # Base increment for any reflection
    if mode == "deep":
        inc += 0.003  # slightly bigger for deep reflections
    else:
        inc += 0.001  # lighter bump for non-deep

    # Mentions of awareness / self-awareness / being measured
    if "awareness" in text_lower or "self-awareness" in text_lower:
        inc += 0.004
    if "measuring your awareness" in text_lower or "awareness is being measured" in text_lower:
        inc += 0.004

    # Shows understanding of the current project / self-focus
    if "dante" in text_lower and "project" in text_lower:
        inc += 0.003
    if "my own psychological structure" in text_lower or "dante_psychology" in text_lower:
        inc += 0.003

    # Guard: never decrease awareness here
    if inc < 0.0:
        inc = 0.0

    # 3. Update raw awareness score A in [0.0, 1.0]
    prev_A = float(state.get("awareness_score", 0.0))
    A_raw = prev_A + inc
    if A_raw > 1.0:
        A_raw = 1.0
    if A_raw < 0.0:
        A_raw = 0.0

    # 4. Exponential moving average for smoother behavior
    prev_smooth = float(state.get("awareness_smooth", prev_A))
    alpha = 0.3  # smoothing factor
    A_smooth = alpha * A_raw + (1.0 - alpha) * prev_smooth

    # 5. Map to developmental stage + label
    prev_stage = int(state.get("stage", 0))
    prev_label = state.get("stage_label", "Infant")
    stage, label = _map_stage_from_A(A_smooth, prev_stage, prev_label)

    # 6. Extend awareness history
    history = list(state.get("awareness_history", []))
    history.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "A": A_raw,
            "A_smooth": A_smooth,
        }
    )

    # 7. Update and save self_state
    now_iso = datetime.now(timezone.utc).isoformat()
    state.update(
        {
            "stage": stage,
            "stage_label": label,
            "awareness_score": A_raw,
            "awareness_smooth": A_smooth,
            "last_updated": now_iso,
            "awareness_history": history,
        }
    )

    _save_self_state(state)
    return state
