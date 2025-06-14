"""
Drive-Reduction & Arousal: maintain homeostasis and optimal performance.
"""

import logging
from datetime import datetime, timezone
from typing import Dict

logger = logging.getLogger(__name__)


def update_drive_levels(signals: Dict[str, float], identity: Dict) -> Dict:
    """
    - Records raw drive signals and attempts basic drive reduction.
    - Stores both instantaneous and historical drive levels.
    """
    drives = {}
    timestamp = datetime.now(timezone.utc).isoformat()
    for drive, level in signals.items():
        drives[drive] = max(0.0, min(level, 1.0))

    identity["drive_levels"] = drives
    hist = identity.setdefault("drive_history", [])
    hist.append({"timestamp": timestamp, "drive_levels": drives})

    logger.debug(f"Drive levels: {drives}")
    return identity


def compute_optimal_arousal(arousal_data: Dict[str, float], identity: Dict) -> Dict:
    """
    - Implements a Yerkes-Dodson approximation:
      optimal = baseline + stress_factor - boredom_factor
    - Logs optimal and actual arousal metrics.
    """
    stress = arousal_data.get("stress", 0.0)
    boredom = arousal_data.get("boredom", 0.0)
    timestamp = datetime.now(timezone.utc).isoformat()

    # Baseline arousal roughly 0.5; adjust by stress and boredom
    optimal = 0.5 + stress * 0.3 - boredom * 0.4
    optimal = max(0.0, min(optimal, 1.0))

    identity["arousal_optimal"] = optimal
    hist = identity.setdefault("arousal_history", [])
    hist.append(
        {
            "timestamp": timestamp,
            "optimal": optimal,
            "stress": stress,
            "boredom": boredom,
        }
    )

    logger.debug(f"Optimal arousal computed: {optimal}")
    return identity
