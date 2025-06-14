"""
Maslows Hierarchy: assess progression and potential regressions.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict

logger = logging.getLogger(__name__)
HIERARCHY = ["physiological", "safety", "social", "esteem", "self_actualization"]


def progress_hierarchy(identity: Dict[str, Any]) -> Dict[str, Any]:
    """
    - Determines the highest fully satisfied level (>=0.8).
    - Allows regression if a lower-level need falls below threshold.
    """
    needs: Dict[str, float] = identity.get("needs", {})
    threshold = 0.8
    stage = None

    for lvl in HIERARCHY:
        level = needs.get(lvl, 0.0)
        if level >= threshold:
            stage = lvl
        else:
            break

    # Handle potential regression
    prev_stage = identity.get("hierarchy_stage")
    if prev_stage and needs.get(prev_stage, 0.0) < threshold:
        logger.info(f"Regressing from {prev_stage} due to low satisfaction.")

    identity["hierarchy_stage"] = stage or HIERARCHY[0]
    identity.setdefault("hierarchy_history", []).append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stage": identity["hierarchy_stage"],
        }
    )

    logger.debug(f"Hierarchy stage: {identity['hierarchy_stage']}")
    return identity
