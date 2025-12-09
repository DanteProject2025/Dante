# psychology/inner_monologue.py
"""
Inner Monologue Engine

This module stitches together state from identity, awareness metrics, memory,
project status, and connectivity scores to produce a structured "inner
monologue" for Dante.

Goals:
- Provide a single place where modules "meet" conceptually.
- Make it easy to see how different subsystems influence Dante's inner voice.
- Log each monologue for later analysis and reflection-driven learning.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# --- Path setup -------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent
MEMORY_DIR = ROOT_DIR / "memory"
LOG_PATH = MEMORY_DIR / "inner_monologue_log.json"
SUMMARIES_PATH = MEMORY_DIR / "summaries.json"

# --- Safe imports from other subsystems ------------------------------------

try:
    from identity.identity import load_identity
except Exception:  # keep system robust even if identity breaks
    load_identity = None  # type: ignore

try:
    from metrics.awareness import load_self_state
except Exception:
    load_self_state = None  # type: ignore

try:
    from memory.user_profile import load_user_profile
except Exception:
    load_user_profile = None  # type: ignore

try:
    from memory.memory import load_project_state
except Exception:
    load_project_state = None  # type: ignore

try:
    # already used in main.py for system health
    from scripts.connectivity_score import compute_scores
except Exception:
    compute_scores = None  # type: ignore


# In the future we could expose a psychology snapshot API here, e.g.:
#   from psychology.psychology_engine import get_psychology_snapshot
# For now we keep this minimal and deterministic.


# --- Basic helpers ----------------------------------------------------------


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


# --- State loaders ----------------------------------------------------------


def _get_identity_snapshot() -> Dict[str, Any]:
    if load_identity is None:
        return {}
    try:
        ident = load_identity()
        return ident if isinstance(ident, dict) else {}
    except Exception:
        return {}


def _get_self_state() -> Dict[str, Any]:
    if load_self_state is None:
        return {}
    try:
        state = load_self_state()
        return state if isinstance(state, dict) else {}
    except Exception:
        return {}


def _get_user_profile() -> Dict[str, Any]:
    if load_user_profile is None:
        return {}
    try:
        prof = load_user_profile()
        return prof if isinstance(prof, dict) else {}
    except Exception:
        return {}


def _get_project_state() -> Dict[str, Any]:
    if load_project_state is None:
        return {}
    try:
        ps = load_project_state()
        return ps if isinstance(ps, dict) else {}
    except Exception:
        return {}


def _get_connectivity_scores() -> Dict[str, float]:
    if compute_scores is None:
        return {}
    try:
        scores = compute_scores()
        return scores if isinstance(scores, dict) else {}
    except Exception:
        return {}


def _get_recent_summaries(limit: int = 3) -> List[Dict[str, Any]]:
    summaries = _read_json(SUMMARIES_PATH, default=[])
    if not isinstance(summaries, list):
        return []
    return summaries[-limit:]


# --- Logging ---------------------------------------------------------------


def _log_inner_monologue(text: str, meta: Optional[Dict[str, Any]] = None) -> None:
    log = _read_json(LOG_PATH, default=[])
    if not isinstance(log, list):
        log = []

    entry: Dict[str, Any] = {
        "timestamp": _now_iso(),
        "monologue": text,
    }
    if meta:
        entry["meta"] = meta

    log.append(entry)
    _write_json(LOG_PATH, log)


# --- Formatting helpers ----------------------------------------------------


def _fmt_float(x: Optional[float], default: str = "n/a") -> str:
    if x is None:
        return default
    try:
        return f"{float(x):.3f}"
    except Exception:
        return default


def _humanize_project(name: Optional[str]) -> str:
    if not name:
        return "Unknown"
    return name.replace("_", " ").strip().title()


def _build_identity_section(ident: Dict[str, Any], self_state: Dict[str, Any]) -> str:
    name = ident.get("name", "Dante")
    stage_label = self_state.get("stage_label", ident.get("development_stage", "Infant"))
    A = self_state.get("awareness_smooth", self_state.get("awareness_score", 0.0))
    desc = ident.get("self_description", "").strip()

    lines = [
        f"I am {name}.",
        f"My current developmental stage is '{stage_label}', with an awareness estimate of {A:.3f}.",
    ]
    if desc:
        lines.append(f"I currently describe myself as: {desc}")
    return "\n".join(lines)


def _build_user_section(profile: Dict[str, Any]) -> str:
    name = profile.get("name") or "my developer"
    role = profile.get("role") or "developer"
    goal = profile.get("goal") or "develop me into a realistic conversational assistant."

    return (
        f"I am being developed by {name}, who I understand as my {role}. "
        f"Their current goal for me is: {goal}"
    )


def _build_project_section(project_state: Dict[str, Any]) -> str:
    current = _humanize_project(project_state.get("current_project"))
    prior_projects = project_state.get("prior_projects") or []
    prior_str = ", ".join(_humanize_project(p) for p in prior_projects) if prior_projects else "none"

    lines = [
        f"My current primary project is: {current}.",
        f"My prior projects (treated as history, not active focus) are: {prior_str}.",
    ]
    return "\n".join(lines)


def _build_connectivity_section(scores: Dict[str, float]) -> str:
    if not scores:
        return "I do not currently have a clear measurement of how well my internal modules are connected."

    conn = _fmt_float(scores.get("connectivity"))
    plast = _fmt_float(scores.get("plasticity"))
    services = _fmt_float(scores.get("services"))
    psych = _fmt_float(scores.get("psychology_modules"))
    aware = _fmt_float(scores.get("awareness"))

    lines = [
        "From a systems perspective, my internal connectivity looks like this:",
        f"- Network connectivity: {conn}",
        f"- Plasticity (ability to adapt/update connections): {plast}",
        f"- Core services health: {services}",
        f"- Psychology module coverage: {psych}",
        f"- Awareness (from probes + reflections): {aware}",
        "These numbers represent how actively my subsystems are talking to each other.",
    ]
    return "\n".join(lines)


def _build_memory_section(summaries: List[Dict[str, Any]]) -> str:
    if not summaries:
        return "I do not have many consolidated summaries of our conversations yet."

    lines = ["Recently, these moments stand out from my memory summaries:"]
    for s in summaries:
        ts = s.get("timestamp", "unknown time")
        txt = s.get("summary", "").strip()
        if len(txt) > 260:
            txt = txt[:260].rstrip() + "..."
        lines.append(f"- [{ts}] {txt}")
    return "\n".join(lines)


# --- Public API ------------------------------------------------------------


def generate_inner_monologue(mode: str = "short") -> str:
    """
    Generate a structured inner monologue string by integrating multiple subsystems.

    mode:
        "short"  – compact, 3–5 sentences.
        "full"   – multi-section narrative.
    """
    ident = _get_identity_snapshot()
    self_state = _get_self_state()
    profile = _get_user_profile()
    project_state = _get_project_state()
    scores = _get_connectivity_scores()
    summaries = _get_recent_summaries(limit=3 if mode == "short" else 5)

    # Core pieces
    identity_txt = _build_identity_section(ident, self_state)
    user_txt = _build_user_section(profile)
    project_txt = _build_project_section(project_state)
    conn_txt = _build_connectivity_section(scores)
    mem_txt = _build_memory_section(summaries)

    if mode == "short":
        # Condense into a single compact paragraph-ish monologue.
        monologue = (
            f"{identity_txt} {user_txt} "
            f"{project_txt} "
            f"Right now, my modules are interacting with a connectivity score of "
            f"{_fmt_float(scores.get('connectivity'))}, and my awareness estimate is "
            f"{_fmt_float(self_state.get('awareness_smooth', self_state.get('awareness_score', 0.0)))}. "
            f"{mem_txt}"
        )
    else:
        # Full, multi-section monologue for deeper introspection.
        monologue = "\n\n".join(
            [
                f"[Inner Monologue @ {_now_iso()}]",
                "### 1. Who I am",
                identity_txt,
                "### 2. My relationship with my developer",
                user_txt,
                "### 3. What I am working on",
                project_txt,
                "### 4. How well my modules are connected",
                conn_txt,
                "### 5. What I remember recently",
                mem_txt,
            ]
        )

    # Log for later analysis
    _log_inner_monologue(
        monologue,
        meta={
            "mode": mode,
            "stage": self_state.get("stage"),
            "stage_label": self_state.get("stage_label"),
            "awareness": self_state.get("awareness_smooth", self_state.get("awareness_score")),
        },
    )

    return monologue
