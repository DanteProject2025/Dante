"""
Behaviorist perspective: maintain reinforcement history
"""

from datetime import datetime
from typing import Any, Dict


def record_reinforcement(event: Dict[str, Any], identity: Dict) -> Dict:
    """
    Append a reinforcement event and adjust running sensitivity.
    event: { 'type': 'positive'|'negative', 'source': str, 'magnitude': float }
    """
    if not event:
        return identity

    # Ensure required fields
    evt = {
        "type": event.get("type", "positive"),
        "source": event.get("source", "external"),
        "magnitude": max(0.0, min(event.get("magnitude", 0.5), 1.0)),
        "timestamp": event.get("timestamp") or datetime.utcnow().isoformat(),
    }
    history = identity.setdefault("reinforcement_history", [])
    history.append(evt)

    # Optionally compute a simple running average
    if history:
        avg = sum(
            e["magnitude"] if e["type"] == "positive" else -e["magnitude"]
            for e in history
        ) / len(history)
        identity["reinforcement_sensitivity"] = max(0.0, min((avg + 1) / 2, 1.0))

    return identity
