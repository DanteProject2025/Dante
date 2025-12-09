"""
Core Attitude integrator: applies attitude change rules and updates.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict

from identity.identity import load_identity, save_identity
from typing import Dict, Any
from psychology.state import update_attitude_slice, update_motivation_slice

from .attitude_behavior import process_behavior_influence

logger = logging.getLogger(__name__)

CHANGE_PROCESSES = [
    "role_playing",
    "public_declaration",
    "justification_of_effort",
    "dissonance_reduction",
]


def integrate_attitude(reflection: str, context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Update identity['attitudes'] by combining:
      - Reflection-generated attitude cues
      - Behavior influence processes
      - Self-reflection amplification
    :param reflection: model-generated text
    :param context: {
        'behavior_events': List[{'process': str, 'strength': float}],
        'self_reflection_boost': float
    }
    """
    identity = load_identity()
    attitudes = identity.setdefault("attitudes", {})

    # 1) Behavior→Attitude processes
    for ev in context.get("behavior_events", []):
        attitudes = process_behavior_influence(ev, attitudes)

    # 2) Reflection-driven reinforcement
    boost = context.get("self_reflection_boost", 0.0)
    if boost:
        for key in attitudes:
            attitudes[key] = min(attitudes[key] + boost, 1.0)

    # 3) Reflection text cues (general vs. specific)
    lowered = reflection.lower()
    if "attitude:" in lowered:
        # parse tags like attitude:topic=val
        for part in [p for p in lowered.split() if p.startswith("attitude:")]:
            try:
                topic, val = part.split(":")[1].split("=")
                attitudes[topic] = min(max(float(val), 0.0), 1.0)
            except Exception:
                continue

    identity["attitudes"] = attitudes
    identity.setdefault("attitude_history", []).append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "attitudes": attitudes.copy(),
        }
    )
    
    save_identity(identity)
    # --- New: update unified psychology state ---
    update_attitude_slice(context or {})
    logger.debug(f"Attitudes integrated: {attitudes}")
    return identity


def get_attitude_profile(identity: Dict[str, Any]) -> Dict[str, float]:
    """Return current attitude strengths."""
    return identity.get("attitudes", {})
