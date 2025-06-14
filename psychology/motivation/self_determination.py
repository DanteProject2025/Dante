"""
Self-Determination Theory: autonomy, competence, and relatedness tracking.
"""

import logging
from datetime import datetime, timezone
from typing import Dict

logger = logging.getLogger(__name__)
SD_KEYS = ["autonomy", "competence", "relatedness"]


def update_self_determination(inputs: Dict[str, float], identity: Dict) -> Dict:
    """
    - inputs: mapping of SD_KEYS to satisfaction scores (0.0–1.0)
    - Logs history and computes overall SD index.
    """
    sd: Dict[str, float] = {}
    timestamp = datetime.now(timezone.utc).isoformat()

    for key in SD_KEYS:
        score = max(0.0, min(inputs.get(key, 0.0), 1.0))
        sd[key] = score

    # Composite SD index (average)
    index = sum(sd.values()) / len(SD_KEYS) if SD_KEYS else 0.0
    sd["composite_index"] = index

    identity["self_determination"] = sd
    identity.setdefault("sd_history", []).append({"timestamp": timestamp, "sd": sd})

    logger.debug(f"SD updated: {sd}")
    return identity
