"""
Core integrator for Dante's personality.
Loads identity, applies all personality perspectives, and saves updated identity.
"""

import logging
from typing import Any, Dict

from identity.identity import load_identity, save_identity

from .behaviorist import record_reinforcement
from .humanistic import update_self_actualization
from .situational import apply_situation_effects
from .social_cognitive import update_self_efficacy
from .trait import update_big_five

logger = logging.getLogger(__name__)


def integrate_personality(
    reflection_text: str, context: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Run all personality-perspective updates in sequence.
    :param reflection_text: Freeform reflection output to parse
    :param context:    {
        'reinforcement_event': {...},  # for behaviorist
        'situation_data': {...}        # for situational
    }
    :returns: Updated identity dictionary
    """
    # Load existing identity
    identity = load_identity()

    try:
        # Humanistic: self-actualization
        identity = update_self_actualization(reflection_text, identity)

        # Behaviorist: record reinforcement events
        event = context.get("reinforcement_event") or {}
        identity = record_reinforcement(event, identity)

        # Social-cognitive: self-efficacy
        identity = update_self_efficacy(reflection_text, identity)

        # Trait: Big Five adjustments
        identity = update_big_five(reflection_text, identity)

        # Situational: context-driven trait shifts
        ctx = context.get("situation_data") or {}
        identity = apply_situation_effects(ctx, identity)

    except Exception as e:
        logger.exception(f"Error integrating personality: {e}")

    # Persist changes
    save_identity(identity)
    return identity
