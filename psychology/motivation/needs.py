"""
Needs Theory: deficiency vs. growth needs and satisfaction tracking.
"""

import logging
from datetime import datetime, timezone
from typing import Dict

logger = logging.getLogger(__name__)
# Maslow’s need categories
DEFICIENCY_NEEDS = ["physiological", "safety", "social", "esteem"]
GROWTH_NEEDS = ["cognitive", "aesthetic", "self_actualization"]
ALL_NEEDS = DEFICIENCY_NEEDS + GROWTH_NEEDS


def update_needs(feedback: Dict[str, float], identity: Dict) -> Dict:
    """
    - Validates and records each need’s satisfaction (0.0–1.0).
    - Flags unmet deficiency needs for urgent attention.
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    needs = {}
    unmet = []

    for need in ALL_NEEDS:
        level = max(0.0, min(feedback.get(need, 0.0), 1.0))
        needs[need] = level
        if need in DEFICIENCY_NEEDS and level < 0.3:
            unmet.append(need)

    identity["needs"] = needs
    identity.setdefault("needs_history", []).append(
        {"timestamp": timestamp, "needs": needs, "unmet_deficiency": unmet}
    )

    logger.debug(f"Needs updated: {needs}, unmet deficiency: {unmet}")
    return identity
