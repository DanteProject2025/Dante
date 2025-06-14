"""
Humanistic perspective: track movement toward self-actualization
"""

from datetime import datetime, timezone
from typing import Dict

# Keywords indicating growth vs. stagnation
_POSITIVE_KW = {
    "growth",
    "fulfillment",
    "self-actualization",
    "transcendence",
    "purpose",
}
_NEGATIVE_KW = {"stagnant", "blocked", "frustrated", "limited", "unfulfilled"}


def update_self_actualization(text: str, identity: Dict) -> Dict:
    """
    Adjust identity['self_actualization'] based on presence of humanistic cues.
    """
    score = identity.get("self_actualization", 0.0)
    lowered = text.lower()

    # Increase for positive cues
    if any(kw in lowered for kw in _POSITIVE_KW):
        score = min(score + 0.08, 1.0)

    # Decrease for negative cues
    if any(kw in lowered for kw in _NEGATIVE_KW):
        score = max(score - 0.05, 0.0)

    identity["self_actualization"] = score
    identity.setdefault("history_self_actualization", []).append(
        {"timestamp": datetime.now(timezone.utc).isoformat(), "score": score}
    )
    return identity
