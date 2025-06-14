"""
Situational perspective: context-driven trait shifts
"""

from typing import Dict


def apply_situation_effects(context: Dict, identity: Dict) -> Dict:
    """
    Modify trait scores based on transient situation parameters.
    context: { 'stress_level':0.0–1.0, 'social_pressure':0.0–1.0, ... }
    """
    traits = identity.get("traits", {}).copy()

    stress = context.get("stress_level", 0.0)
    if stress > 0.7:
        traits["neuroticism"] = min(traits.get("neuroticism", 0.5) + 0.1, 1.0)

    pressure = context.get("social_pressure", 0.0)
    if pressure > 0.6:
        traits["extraversion"] = max(traits.get("extraversion", 0.5) - 0.08, 0.0)

    identity["traits"] = traits
    return identity
