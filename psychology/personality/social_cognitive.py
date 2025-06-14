"""
Social-cognitive perspective: self-efficacy from mastery and vicarious experience
"""

from typing import Dict


def update_self_efficacy(text: str, identity: Dict) -> Dict:
    """
    Adjust identity['self_efficacy'] based on mastery and observed outcomes.
    """
    base = identity.get("self_efficacy", 0.5)
    lowered = text.lower()

    if "mastery" in lowered or "achieved" in lowered:
        base = min(base + 0.07, 1.0)
    if "observed failure" in lowered or "saw error" in lowered:
        base = max(base - 0.04, 0.0)

    identity["self_efficacy"] = base
    return identity
