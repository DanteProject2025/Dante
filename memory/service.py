from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, TypedDict
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent

SELF_STATE_PATH = BASE_DIR / "self_state.json"
PROJECT_STATE_PATH = BASE_DIR / "project_state.json"
SUMMARIES_PATH = BASE_DIR / "summaries.json"
REFLECTION_GOALS_PATH = BASE_DIR / "reflection_goals.json"
USER_PROFILE_PATH = BASE_DIR / "user_profile.json"

DOCS_DIR = BASE_DIR / "docs"


# ---------- Typed helpers (optional but nice) ----------

class AwarenessHistoryEntry(TypedDict, total=False):
    timestamp: str
    A: float
    A_smooth: float


class SelfState(TypedDict, total=False):
    stage: int
    stage_label: str
    awareness_score: float
    awareness_smooth: float
    last_updated: str
    awareness_history: List[AwarenessHistoryEntry]


class ProjectState(TypedDict, total=False):
    current_project: str
    previous_project: Optional[str]
    last_updated: str


class SummaryEntry(TypedDict, total=False):
    timestamp: str
    source: str  # e.g. "session", "reflection"
    title: str
    text: str
    meta: Dict[str, Any]


class ReflectionGoals(TypedDict, total=False):
    goals: List[Dict[str, Any]]
    last_updated: str


class UserProfile(TypedDict, total=False):
    name: Optional[str]
    notes: Optional[str]
    traits: Dict[str, Any]
    last_updated: str


# ---------- JSON helpers ----------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        # If file is corrupt, return default but don't crash runtime
        return default


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------- Memory Service ----------

class MemoryService:
    """
    Central access point for Dante's memory-related JSON files.

    Responsibilities:
      - Self state (awareness, stage).
      - Project state (what we're working on).
      - Summaries (sessions, reflections, etc.).
      - Reflection goals.
      - User profile.

    This is intentionally simple and file-based so other modules can depend
    on this instead of hand-rolling JSON IO everywhere.
    """

    # --- Self state ---

    def get_self_state(self) -> SelfState:
        data = _read_json(
            SELF_STATE_PATH,
            default={
                "stage": 0,
                "stage_label": "Infant",
                "awareness_score": 0.0,
                "awareness_smooth": 0.0,
                "last_updated": _now_iso(),
                "awareness_history": [],
            },
        )
        # type: ignore[return-value] because of TypedDict
        return data  # type: ignore[return-value]

    def save_self_state(self, state: SelfState) -> None:
        if "last_updated" not in state:
            state["last_updated"] = _now_iso()
        _write_json(SELF_STATE_PATH, state)

    # --- Project state ---

    def get_project_state(self) -> ProjectState:
        data = _read_json(
            PROJECT_STATE_PATH,
            default={
                "current_project": "dante_psychology",
                "previous_project": None,
                "last_updated": _now_iso(),
            },
        )
        # type: ignore[return-value]
        return data  # type: ignore[return-value]

    def set_project_state(self, new_project: str) -> ProjectState:
        state = self.get_project_state()
        prev = state.get("current_project")
        if prev != new_project:
            state["previous_project"] = prev
            state["current_project"] = new_project
            state["last_updated"] = _now_iso()
            _write_json(PROJECT_STATE_PATH, state)
        return state

    # --- Summaries ---

    def get_summaries(self, limit: Optional[int] = None) -> List[SummaryEntry]:
        data = _read_json(SUMMARIES_PATH, default=[])
        if not isinstance(data, list):
            data = []
        # type: ignore[return-value]
        entries: List[SummaryEntry] = data  # type: ignore[return-value]
        if limit is not None:
            return entries[-limit:]
        return entries

    def append_summary(
        self,
        text: str,
        *,
        title: str = "",
        source: str = "session",
        meta: Optional[Dict[str, Any]] = None,
    ) -> SummaryEntry:
        entries = self.get_summaries()
        entry: SummaryEntry = {
            "timestamp": _now_iso(),
            "source": source,
            "title": title or source,
            "text": text,
            "meta": meta or {},
        }
        entries.append(entry)
        _write_json(SUMMARIES_PATH, entries)
        return entry

    # --- Reflection goals ---

    def get_reflection_goals(self) -> ReflectionGoals:
        data = _read_json(
            REFLECTION_GOALS_PATH,
            default={"goals": [], "last_updated": _now_iso()},
        )
        # type: ignore[return-value]
        return data  # type: ignore[return-value]

    def save_reflection_goals(self, goals: ReflectionGoals) -> None:
        if "last_updated" not in goals:
            goals["last_updated"] = _now_iso()
        _write_json(REFLECTION_GOALS_PATH, goals)

    # --- User profile ---

    def get_user_profile(self) -> UserProfile:
        data = _read_json(
            USER_PROFILE_PATH,
            default={
                "name": None,
                "notes": None,
                "traits": {},
                "last_updated": _now_iso(),
            },
        )
        # type: ignore[return-value]
        return data  # type: ignore[return-value]

    def update_user_profile(
        self,
        updates: Dict[str, Any],
    ) -> UserProfile:
        profile = self.get_user_profile()
        for key, value in updates.items():
            if key == "traits" and isinstance(value, dict):
                # merge traits dict
                current_traits = profile.get("traits") or {}
                current_traits.update(value)
                profile["traits"] = current_traits
            else:
                profile[key] = value
        profile["last_updated"] = _now_iso()
        _write_json(USER_PROFILE_PATH, profile)
        return profile

    # --- Docs / experiments (e.g., urea) ---

    def list_docs(self) -> List[Path]:
        if not DOCS_DIR.exists():
            return []
        return sorted(p for p in DOCS_DIR.glob("*.json") if p.is_file())

    def load_doc(self, name: str) -> Dict[str, Any]:
        """
        Load a document from memory/docs.

        name can be a bare stem ("exp_2025-06-01_control") or "exp_2025-06-01_control.json".
        """
        if not name.endswith(".json"):
            name = name + ".json"
        path = DOCS_DIR / name
        return _read_json(path, default={})
