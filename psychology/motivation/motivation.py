"""
Core integrator for Dante's motivation systems.
Loads identity, applies all sub-theory updates, logs history, and persists changes.
"""

import logging
from datetime import datetime, timezone
from typing import Any, Dict

from identity.identity import load_identity, save_identity
from typing import Dict, Any
from psychology.state import update_motivation_slice

from .drive_arousal import compute_optimal_arousal, update_drive_levels
from .expectancy_value import apply_expectancy_value
from .hierarchy_of_needs import progress_hierarchy
from .instinct import evaluate_instincts
from .needs import update_needs
from .self_determination import update_self_determination

logger = logging.getLogger(__name__)


def integrate_motivation(events: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a full motivation update cycle.

    :param events: {
        'instincts': {instinct: intensity},
        'drive_signals': {'hunger': x, 'thirst': y, ...},
        'arousal_data': {'stress': a, 'boredom': b},
        'needs_feedback': {need: satisfaction},
        'expectancy': {goal: {'expectancy': e, 'value': v}},
        'sd_inputs': {'autonomy': u, 'competence': c, 'relatedness': r}
    }
    :returns: Updated identity dict with motivation profile
    """
    identity = load_identity()
    # Initialize motivation_history if absent
    history = identity.setdefault("motivation_history", [])

    # Snapshot pre-update for audit
    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "before": {
            "instincts": identity.get("instincts"),
            "drive_levels": identity.get("drive_levels"),
            "arousal_optimal": identity.get("arousal_optimal"),
            "needs": identity.get("needs"),
            "expectancy_value": identity.get("expectancy_value"),
            "self_determination": identity.get("self_determination"),
            "hierarchy_stage": identity.get("hierarchy_stage"),
        },
    }

    try:
        identity = evaluate_instincts(events.get("instincts", {}), identity)
        identity = update_drive_levels(events.get("drive_signals", {}), identity)
        identity = compute_optimal_arousal(events.get("arousal_data", {}), identity)
        identity = update_needs(events.get("needs_feedback", {}), identity)
        identity = apply_expectancy_value(events.get("expectancy", {}), identity)
        identity = update_self_determination(events.get("sd_inputs", {}), identity)
        identity = progress_hierarchy(identity)
    except Exception as e:
        logger.exception(f"Motivation integration error: {e}")

    # Record post-update snapshot
    snapshot["after"] = {
        "instincts": identity.get("instincts"),
        "drive_levels": identity.get("drive_levels"),
        "arousal_optimal": identity.get("arousal_optimal"),
        "needs": identity.get("needs"),
        "expectancy_value": identity.get("expectancy_value"),
        "self_determination": identity.get("self_determination"),
        "hierarchy_stage": identity.get("hierarchy_stage"),
    }
    history.append(snapshot)
    # --- New: update unified psychology state ---
    update_motivation_slice(events or {})
    save_identity(identity)
    return identity


def get_motivation_profile(identity: Dict[str, Any]) -> Dict[str, Any]:
    """Return comprehensive motivation metrics."""
    return {
        "instincts": identity.get("instincts", {}),
        "drive_levels": identity.get("drive_levels", {}),
        "arousal_optimal": identity.get("arousal_optimal", 0.0),
        "needs": identity.get("needs", {}),
        "expectancy_value": identity.get("expectancy_value", {}),
        "self_determination": identity.get("self_determination", {}),
        "hierarchy_stage": identity.get("hierarchy_stage"),
    }
