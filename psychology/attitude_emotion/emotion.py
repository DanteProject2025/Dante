"""
Three-Component Emotion Model:
  - Physiological arousal
  - Behavioral expression
  - Cognitive appraisal
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

from identity.identity import load_identity, save_identity
from typing import Dict, Any
from psychology.state import update_emotion_slice

logger = logging.getLogger(__name__)
UNIVERSAL_EMOTIONS = ["joy", "sadness", "anger", "fear", "surprise", "disgust"]


def integrate_emotion(reflection: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Update identity['emotional_state'] by merging:
      - Physiological signals
      - Detected emotion words in reflection
      - Cognitive labels/appraisals
    :param reflection: model text
    :param context: {
        'physio': Dict[str,float],  # e.g. heart_rate, skin_conductance
        'behavior': List[str],      # e.g. 'smile','frown'
        'cognitive': List[str]      # e.g. 'perceived_threat','recalled_memory'
    }
    """
    identity = load_identity()
    state = identity.setdefault("emotional_state", {})

    # 1) Physiological: normalize into arousal index
    phys = context.get("physio", {})
    if phys:
        arousal = min(
            max(
                (phys.get("heart_rate", 0) / 100 + phys.get("skin_conductance", 0))
                * 0.5,
                0.0,
            ),
            1.0,
        )
        state["arousal_level"] = arousal

    # 2) Behavioral: tag expressions
    behaviors = context.get("behavior", [])
    state["expressions"] = behaviors

    # 3) Cognitive: record appraisals
    cognitive = context.get("cognitive", [])
    state["appraisals"] = cognitive

    # 4) Reflection-detected emotions
    lowered = reflection.lower()
    detected: List[str] = []
    for emo in UNIVERSAL_EMOTIONS:
        if f"emotion:{emo}" in lowered or emo in lowered:
            detected.append(emo)
    state["detected_emotions"] = detected

    # Log and persist
    identity["emotional_state"] = state
    identity.setdefault("emotion_history", []).append(
        {"timestamp": datetime.now(timezone.utc).isoformat(), "state": state.copy()}
    )
    save_identity(identity)
        # --- New: update unified psychology state ---
    update_emotion_slice(context or {})
    logger.debug(f"Emotional state integrated: {state}")
    return identity


def get_emotion_profile(identity: Dict[str, Any]) -> Dict[str, Any]:
    """Return current emotional state."""
    return identity.get("emotional_state", {})
