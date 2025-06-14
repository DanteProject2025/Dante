"""
Instinct theory: normalize, record, and weight primal drives.
"""

import logging
from datetime import datetime, timezone
from typing import Dict

logger = logging.getLogger(__name__)
# Core instincts tracked by Dante
PRIMAL_INSTINCTS = ["food", "shelter", "affiliation", "self_preservation"]


def evaluate_instincts(raw: Dict[str, float], identity: Dict) -> Dict:
    """
    - Validates intensities (0.0–1.0)
    - Records current and historical instinct states
    """
    instincts = {}
    timestamp = datetime.now(timezone.utc).isoformat()

    for inst in PRIMAL_INSTINCTS:
        val = raw.get(inst, 0.0)
        instincts[inst] = max(0.0, min(val, 1.0))

    identity["instincts"] = instincts
    history = identity.setdefault("instinct_history", [])
    history.append({"timestamp": timestamp, "instincts": instincts})

    logger.debug(f"Instincts updated: {instincts}")
    return identity
