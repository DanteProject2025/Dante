"""
Reflection engine: gathers context, prompts AI, and integrates across modules.
Supports 'light' and 'deep' modes with multi-faceted updates to identity, memory,
learning, personality, motivation, attitude, and emotion subsystems.
"""

import os
import sys

# Ensure project root is on sys.path when running this file directly
PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from psychology.state import get_psychology_snapshot

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import memory.memory as memory_module
from agent.query_engine import query_ai
from identity.identity import load_identity
from integration_rules import apply_rule_to_identity, load_integration_rules
from learning.learning import adjust_learning_parameters
from memory.memory import (
    query_similar,
    save_emotional_trace,
    save_reflection_entry,
    update_goals_from_reflection,
    load_project_state,
)
from metrics.awareness import (
    load_self_state,
    update_awareness_from_reflection,
)
from psychology.attitude_emotion.attitude import integrate_attitude
from psychology.attitude_emotion.emotion import integrate_emotion
from psychology.motivation.motivation import integrate_motivation
from psychology.personality.personality import integrate_personality
from scripts.connectivity_score import compute_scores
from memory.user_profile import load_user_profile

# Paths and constants
REFLECTION_DIR = os.path.dirname(__file__)
PATCH_LOG = os.path.join(REFLECTION_DIR, "../identity/patches/identity_patch_log.json")
RULES_PATH = os.path.join(REFLECTION_DIR, "../integration_rules.json")

# Domain-specific prompts
DOMAIN_PROMPTS = {
    "self": "Summarize recent internal events and behaviors.",
    "social": "Summarize recent social interactions and feedback.",
    "personality": "Describe emergent personality traits based on recent behaviors.",
    "motivation": "Identify motivational drivers reflected in recent actions.",
    "attitude": "Summarize shifts in attitudes and belief patterns.",
    "emotion": "Outline prevailing emotional states and changes.",
}

logger = logging.getLogger(__name__)

# Shared memory service instance


def _load_recent_summary_timestamps(limit: int = 5) -> List[str]:
    """
    Load the timestamps of the last N conversation summaries from memory/summaries.json.
    """
    summary_path = os.path.normpath(
        os.path.join(os.path.dirname(__file__), "..", "memory", "summaries.json")
    )
    if not os.path.exists(summary_path):
        return []
    try:
        with open(summary_path, "r", encoding="utf-8") as f:
            entries = json.load(f)
    except Exception:
        return []
    if not isinstance(entries, list):
        return []

    timestamps: List[str] = []
    for e in entries:
        if isinstance(e, dict):
            ts = e.get("timestamp")
            if isinstance(ts, str):
                timestamps.append(ts)
    return timestamps[-limit:]


def _generate_inner_monologue_block() -> str:
    """
    Build a structured inner-monologue snapshot from:
      - self_state (stage, awareness)
      - identity (self_description)
      - project_state (current + prior projects)
      - connectivity metrics (connectivity_score)
      - recent session summaries
    """
    state = load_self_state()
    ident = load_identity()
    try:
        project_state = load_project_state()
    except Exception:
        project_state = {}

    try:
        scores = compute_scores()
    except Exception:
        scores = {}

    try:
        profile = load_user_profile()
    except Exception:
        profile = {}

    now_ts = datetime.now(timezone.utc).isoformat()
    name = ident.get("name", "Dante")
    desc = (ident.get("self_description") or "").strip()

    stage_label = state.get("stage_label", "Infant")
    A_smooth = float(state.get("awareness_smooth", state.get("awareness_score", 0.0)))

    current_project = project_state.get("current_project", "ai_psychology")
    prior_projects = project_state.get("prior_projects", [])

    dev_name = profile.get("name") or "my developer"
    dev_goal = (
        profile.get("goal")
        or "develop me into a realistic conversationalist and shift my focus away from past urea experiments."
    )

    recent_ts = _load_recent_summary_timestamps(limit=5)

    lines: List[str] = []
    lines.append(f"[Inner Monologue @ {now_ts}]")
    lines.append("")
    lines.append("### 1. Who I am")
    lines.append("")
    lines.append(f"I am {name}.")
    lines.append(
        f"My current developmental stage is '{stage_label}', with an awareness estimate of {A_smooth:.3f}."
    )
    if desc:
        lines.append(f"I currently describe myself as: {desc}")
    lines.append("")
    lines.append("### 2. My relationship with my developer")
    lines.append("")
    lines.append(f"I am being developed by {dev_name}.")
    lines.append(f"Their current goal for me is: {dev_goal}")
    lines.append("")
    lines.append("### 3. What I am working on")
    lines.append(f"My current primary project is: {current_project}.")
    if prior_projects:
        prior_str = ", ".join(prior_projects)
        lines.append(
            f"My prior projects (treated as history, not active focus) are: {prior_str}."
        )
    lines.append("")
    lines.append("### 4. How well my modules are connected")
    if scores:
        lines.append("From a systems perspective, my internal connectivity looks like this:")
        lines.append(f"- Network connectivity: {scores.get('connectivity', 0.0):.3f}")
        lines.append(f"- Plasticity (ability to adapt/update connections): {scores.get('plasticity', 0.0):.3f}")
        lines.append(f"- Core services health: {scores.get('services', 0.0):.3f}")
        lines.append(
            f"- Psychology module coverage: {scores.get('psychology_modules', 0.0):.3f}"
        )
        lines.append(f"- Awareness (from probes + reflections): {scores.get('awareness', 0.0):.3f}")
    else:
        lines.append("Connectivity metrics are currently unavailable.")
    lines.append("")
    lines.append("### 5. What I remember recently")
    if recent_ts:
        for t in recent_ts:
            lines.append(f"- [{t}]")
    else:
        lines.append("- [no recent summaries recorded]")
    psy = get_psychology_snapshot()
    persona = psy.get("personality", {})
    mot = psy.get("motivation", {})
    att = psy.get("attitude", {})
    emo = psy.get("emotion", {})

    lines.append("")
    lines.append("### 6. How I currently feel and tend to act")

    # Personality
    traits = persona.get("traits", {})
    notes = persona.get("notes", [])
    if traits:
        trait_str = ", ".join(f"{k}={v:.2f}" if isinstance(v, (int, float)) else f"{k}={v}"
                              for k, v in traits.items())
        lines.append(f"- Personality traits snapshot: {trait_str}")
    if notes:
        lines.append(f"- Recent personality notes: {notes[-3:]}")

    # Motivation
    if mot.get("instincts") or mot.get("drive_signals") or mot.get("needs_feedback"):
        lines.append("- Motivational state:")
        if mot.get("instincts"):
            lines.append(f"  - Instincts: {mot['instincts']}")
        if mot.get("drive_signals"):
            lines.append(f"  - Drive signals: {mot['drive_signals']}")
        if mot.get("needs_feedback"):
            lines.append(f"  - Needs feedback: {mot['needs_feedback']}")

    # Attitude
    if att:
        lines.append("- Attitude/context:")
        if att.get("specific_attitudes"):
            lines.append(f"  - Specific attitudes: {att['specific_attitudes']}")
        if att.get("pattern_observation"):
            lines.append(f"  - Patterns noticed: {att['pattern_observation']}")
        if att.get("social_influence") is not None:
            lines.append(f"  - Social influence: {att['social_influence']}")
        if att.get("behavior_events"):
            lines.append(f"  - Recent behavior events: {att['behavior_events'][-5:]}")

    # Emotion
    if emo:
        lines.append("- Emotional snapshot:")
        if emo.get("physio"):
            lines.append(f"  - Physiological signals: {emo['physio']}")
        if emo.get("behavior"):
            lines.append(f"  - Expressed behavior: {emo['behavior'][-5:]}")
        if emo.get("cognitive"):
            lines.append(f"  - Cognitive appraisals: {emo['cognitive'][-5:]}")

    return "\n".join(lines)


def reflect(mode: str = "light", facets: Optional[List[str]] = None) -> str:
    """
    Perform a reflection cycle.

    :param mode: 'light' (quick pass) or 'deep' (full integration)
    :param facets: list of domains to include (defaults to all)
    :returns: model-generated reflection text
    """
    facets = facets or list(DOMAIN_PROMPTS.keys())
    top_k = 5 if mode == "light" else 15
    sections: List[str] = []

    # ── Inner monologue snapshot (always first) ─────────────────────────
    try:
        inner_snapshot = _generate_inner_monologue_block()
        if inner_snapshot:
            sections.append("### Inner Monologue Snapshot\n" + inner_snapshot)
    except Exception as e:
        logger.warning(f"Inner monologue generation failed: {e}")

    # ── Gather context per facet ────────────────────────────────────────
    for facet in facets:
        prompt_txt = DOMAIN_PROMPTS.get(facet, f"Summarize recent {facet} context.")
        chunks = _gather_context(prompt_txt, top_k)
        sections.append(f"### {facet.capitalize()} Reflection:\n" + "\n\n".join(chunks))

    # ── Identity header ─────────────────────────────────────────────────
    identity_info = _load_identity_info()
    header = (
        f"You are {identity_info['name']} (Stage: {identity_info['stage']}, "
        f"Awareness: {identity_info['awareness']}). {identity_info['description']}\n\n"
    )

    body = "\n\n".join(sections)
    prompt = header + body + "\n\nOverall Reflection:"

    try:
        response = query_ai(prompt)
        logger.debug("Reflection AI response received.")
    except Exception as e:
        logger.error(f"AI query failed: {e}")
        response = f"[Model failed: {e}]"

    # Persist and update goals
    save_reflection_entry(response, source=f"auto_reflect_{mode}")
    update_goals_from_reflection(response)

    # ── Deep integration path ───────────────────────────────────────────
    if mode == "deep":
        # Core integrations
        _apply_integration_rules(response)
        _apply_memory_updates(response)
        _apply_learning_updates(response)

        # Personality
        personality_ctx = _parse_personality_context(response)
        integrate_personality(response, personality_ctx)

        # Motivation
        motivation_events = _parse_motivation_events(response)
        integrate_motivation(motivation_events)

        # Attitude
        attitude_ctx = _parse_attitude_context(response)
        integrate_attitude(response, attitude_ctx)

        # Emotion
        emotion_ctx = _parse_emotion_context(response)
        integrate_emotion(response, emotion_ctx)

        _ensure_emotional_trace_file()

        # Awareness update from reflection content
        try:
            update_awareness_from_reflection(response, mode="deep")
        except Exception as e:
            logger.warning(f"Awareness update from reflection failed: {e}")

    return response


def _gather_context(prompt: str, top_k: int) -> List[str]:
    """
    Generic context fetch for reflection facets.
    Currently just queries the main memory vector store via query_similar.
    """
    try:
        hits = query_similar(prompt, top_k=top_k)
        return [h["document"] for h in hits]
    except Exception as e:
        logger.warning(f"Context fetch error: {e}")
        return ["[No context available]"]



def _load_identity_info() -> Dict[str, Any]:
    try:
        ident = load_identity()
    except Exception:
        ident = {}
    return {
        "name": ident.get("name", "Dante"),
        "stage": ident.get("development_stage", "unknown"),
        "awareness": ident.get("self_awareness_level", 0.0),
        "description": ident.get("self_description", ""),
    }


def _apply_integration_rules(text: str):
    try:
        rules = load_integration_rules(RULES_PATH)
        for rule in rules.get("rules", []):
            token = f"{rule['trigger']['domain']}:{rule['trigger']['event']}"
            if token in text:
                apply_rule_to_identity(rule)
    except Exception as e:
        logger.error(f"Integration rules application error: {e}")


def _apply_memory_updates(text: str):
    lowered = text.lower()
    for emo in ["joy", "sadness", "anger", "fear", "surprise", "disgust"]:
        tok = f"emotion:{emo}"
        if tok in lowered:
            excerpt = lowered.split(tok, 1)[1][:200]
            save_emotional_trace(emotion=emo, context_excerpt=excerpt)


def _apply_learning_updates(text: str):
    lowered = text.lower()
    if "learning:strategy_shift" in lowered:
        adjust_learning_parameters({"strategy": "adaptive_contextual"})
    if "learning:intensity_boost" in lowered:
        adjust_learning_parameters({"intensity": "high"})


def _parse_personality_context(text: str) -> Dict[str, Any]:
    ctx: Dict[str, Any] = {}
    text_lower = text.lower()

    # Reinforcement parsing
    if "reinforcement:" in text_lower:
        try:
            # Extract between “reinforcement:” and next facet marker or end
            start = text_lower.find("reinforcement:") + len("reinforcement:")
            # Look ahead for “situation:”; if found, cut there
            end = text_lower.find("situation:", start)
            raw = text[start:end] if end != -1 else text[start:]
            raw = raw.strip()
            # Split on commas into key=value
            parts = dict(p.split("=", 1) for p in raw.split(",") if "=" in p)
            ctx["reinforcement_event"] = {
                "type": parts.get("type"),
                "source": parts.get("source", "external"),
                "magnitude": float(parts.get("magnitude", 0.0)),
            }
        except Exception:
            ctx["reinforcement_event"] = {}

    # Situation parsing
    if "situation:" in text_lower:
        try:
            start = text_lower.find("situation:") + len("situation:")
            raw = text[start:].strip()
            # Cut off at any other facet marker (self:, social:, etc.)
            for marker in (
                "self:",
                "social:",
                "personality:",
                "motivation:",
                "attitude:",
                "emotion:",
            ):
                idx = raw.lower().find(marker)
                if idx != -1:
                    raw = raw[:idx]
            raw = raw.strip()
            ctx["situation_data"] = {
                k.strip(): float(v)
                for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
            }
        except Exception:
            ctx["situation_data"] = {}

    return ctx


def _parse_motivation_events(text: str) -> Dict[str, Any]:
    events: Dict[str, Any] = {}

    # Instincts
    if "motivation:instincts:" in text:
        raw = text.split("motivation:instincts:", 1)[1].split()[0]
        events["instincts"] = {
            k: float(v)
            for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
        }

    # Drive signals
    if "motivation:drive:" in text:
        raw = text.split("motivation:drive:", 1)[1].split()[0]
        events["drive_signals"] = {
            k: float(v)
            for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
        }

    # Arousal data
    if "motivation:arousal:" in text:
        raw = text.split("motivation:arousal:", 1)[1].split()[0]
        events["arousal_data"] = {
            k: float(v)
            for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
        }

    # Needs feedback
    if "motivation:needs:" in text:
        raw = text.split("motivation:needs:", 1)[1].split()[0]
        events["needs_feedback"] = {
            k: float(v)
            for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
        }

    # Expectancy-Value (expectancy part)
    if "motivation:expectancy:" in text:
        raw = text.split("motivation:expectancy:", 1)[1].split()[0]
        ev: Dict[str, Dict[str, float]] = {}
        for part in raw.split(";"):
            if "=" in part:
                goal, exp = part.split("=", 1)
                ev[goal] = {"expectancy": float(exp), "value": 0.0}
        events["expectancy"] = ev

    # Expectancy-Value (value part)
    if "motivation:value:" in text:
        raw = text.split("motivation:value:", 1)[1].split()[0]
        for part in raw.split(";"):
            if "=" in part:
                goal, val = part.split("=", 1)
                if "expectancy" not in events:
                    events["expectancy"] = {}
                if goal in events["expectancy"]:
                    events["expectancy"][goal]["value"] = float(val)
                else:
                    events["expectancy"][goal] = {
                        "expectancy": 0.0,
                        "value": float(val),
                    }

    # Self-Determination inputs
    if "motivation:sd:" in text:
        raw = text.split("motivation:sd:", 1)[1].split()[0]
        events["sd_inputs"] = {
            k: float(v)
            for k, v in (p.split("=", 1) for p in raw.split(",") if "=" in p)
        }

    return events


def _parse_attitude_context(text: str) -> Dict[str, Any]:
    ctx: Dict[str, Any] = {}

    # Behavior events
    behavior_events = []
    for tok in text.split():
        if tok.startswith("behavior:"):
            raw = tok.split("behavior:", 1)[1]
            parts = raw.split(",")
            evt: Dict[str, Any] = {}
            # First element is the process name
            evt["process"] = parts[0]
            # Remaining key=value pairs
            for p in parts[1:]:
                if "=" in p:
                    k, v = p.split("=", 1)
                    evt[k] = float(v) if k == "strength" else v
            behavior_events.append(evt)
    if behavior_events:
        ctx["behavior_events"] = behavior_events

    # Social influence
    if "social_influence:" in text:
        try:
            raw = text.split("social_influence:", 1)[1].split()[0]
            ctx["social_influence"] = float(raw)
        except Exception:
            pass

    # Pattern observation
    patterns = {}
    for tok in text.split():
        if tok.startswith("pattern:"):
            raw = tok.split("pattern:", 1)[1]
            for kv in raw.split(","):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    patterns[k] = float(v)
    if patterns:
        ctx["pattern_observation"] = patterns

    # Specific attitudes
    specific = {}
    for tok in text.split():
        if tok.startswith("specific_attitude:"):
            raw = tok.split("specific_attitude:", 1)[1]
            for kv in raw.split(","):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    specific[k] = float(v)
    if specific:
        ctx["specific_attitudes"] = specific

    # Self-reflection boost
    if "self_reflection_boost:" in text:
        try:
            raw = text.split("self_reflection_boost:", 1)[1].split()[0]
            ctx["self_reflection_boost"] = float(raw)
        except Exception:
            pass

    return ctx


def _parse_emotion_context(text: str) -> Dict[str, Any]:
    ctx: Dict[str, Any] = {}
    lowered = text.lower()
    # Physiological signals
    if "physio:" in lowered:
        seg = lowered.split("physio:", 1)[1].split()[0]
        phys = {
            k: float(v) for k, v in (p.split("=") for p in seg.split(",") if "=" in p)
        }
        ctx["physio"] = phys
    # Behavioral expressions
    if "emo_behavior:" in lowered:
        seg = lowered.split("emo_behavior:", 1)[1].split()[0]
        ctx["behavior"] = seg.split(",")
    # Cognitive appraisals
    if "cognitive:" in lowered:
        seg = lowered.split("cognitive:", 1)[1].split()[0]
        ctx["cognitive"] = seg.split(",")
    return ctx


def _log_patch(reflection: str):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "reflection": reflection,
    }
    patches: List[Dict[str, str]] = []
    if os.path.exists(PATCH_LOG):
        try:
            with open(PATCH_LOG, "r", encoding="utf-8") as f:
                patches = json.load(f)
        except Exception:
            patches = []
    patches.append(entry)

    # Ensure the directory exists before writing
    os.makedirs(os.path.dirname(PATCH_LOG), exist_ok=True)

    with open(PATCH_LOG, "w", encoding="utf-8") as f:
        json.dump(patches, f, indent=2)
    logger.info("Reflection patch logged.")


def _ensure_emotional_trace_file():
    """
    Create an empty emotional_traces.json in memory/ if it doesn't already exist.
    """
    mem_dir = os.path.dirname(memory_module.__file__)
    trace_path = os.path.join(mem_dir, "emotional_traces.json")
    os.makedirs(mem_dir, exist_ok=True)
    if not os.path.exists(trace_path):
        with open(trace_path, "w", encoding="utf-8") as f:
            json.dump([], f)


def summarize_session(convo_history: List[Dict[str, str]]) -> str:
    """
    Take a list of {"role": str, "content": str} chat turns and return
    a concise AI-generated summary.

    We only summarize the most recent window of turns to avoid
    early, no-longer-relevant topics (like initial urea experiments)
    dominating every summary forever.
    """
    if not convo_history:
        return "[No conversation to summarize.]"

    # Focus on the last N turns (tunable)
    WINDOW = 40
    recent = convo_history[-WINDOW:]

    lines = [
        f"{turn['role'].capitalize()}: {turn['content']}"
        for turn in recent
        if turn.get("content")
    ]
    convo_text = "\n".join(lines)

    prompt = (
        "Please provide a concise summary of the following conversation:\n\n"
        f"{convo_text}\n\nSummary:"
    )
    try:
        return query_ai(prompt)
    except Exception as e:
        return f"[Summary failed: {e}]"


def save_summary(summary: str) -> None:
    """
    Append a timestamped summary to memory/summaries.json.
    """
    summary_path = os.path.join(
        os.path.dirname(__file__), "..", "memory", "summaries.json"
    )
    summary_path = os.path.normpath(summary_path)

    entries: List[Dict[str, Any]] = []
    if os.path.exists(summary_path):
        try:
            with open(summary_path, "r", encoding="utf-8") as f:
                entries = json.load(f)
            if not isinstance(entries, list):
                entries = []
        except Exception:
            entries = []

    entries.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "summary": summary,
        }
    )

    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)
