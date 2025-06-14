"""
Expectancy-Value Theory: calculates motivational force for goals.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict

logger = logging.getLogger(__name__)


def apply_expectancy_value(ev: Dict[str, Dict[str, float]], identity: Dict) -> Dict:
    """
    - ev: mapping of goal->{expectancy:0–1, value:0–1}
    - Computes force = expectancy * value
    - Logs calculation history.

    Example input:
    {'write_paper': {'expectancy':0.8, 'value':0.9}, 'learn_python': {...}}
    """
    profile: Dict[str, float] = {}
    timestamp = datetime.now(timezone.utc).isoformat()

    for goal, params in ev.items():
        e = max(0.0, min(params.get("expectancy", 0.0), 1.0))
        v = max(0.0, min(params.get("value", 0.0), 1.0))
        force = e * v
        profile[goal] = force
        logger.debug(f"EV for {goal}: expectancy={e}, value={v}, force={force}")

    identity["expectancy_value"] = profile
    identity.setdefault("expectancy_history", []).append(
        {"timestamp": timestamp, "profile": profile}
    )
    return identity
