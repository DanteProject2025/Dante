"""
Attitude change via behavior influences:
  - Role playing
  - Public declarations
  - Justification of effort
  - Cognitive dissonance reduction
"""

from datetime import datetime
from typing import Any, Dict


def process_behavior_influence(
    event: Dict[str, Any], attitudes: Dict[str, float]
) -> Dict[str, float]:
    """
    event: {
      'process': one of 'role_playing','public_declaration',
                  'justification_of_effort','dissonance_reduction'
      'topic': str,
      'strength': float (0–1)
    }
    """
    topic = event.get("topic")
    if topic not in attitudes:
        attitudes[topic] = 0.5

    base = attitudes[topic]
    proc = event.get("process")
    delta = event.get("strength", 0.0)

    # Different processes have different multipliers
    multipliers = {
        "role_playing": 1.2,
        "public_declaration": 1.0,
        "justification_of_effort": 0.8,
        "dissonance_reduction": 1.5,
    }
    factor = multipliers.get(proc, 1.0)
    updated = min(max(base + delta * factor, 0.0), 1.0)
    attitudes[topic] = updated

    # Optionally log per-process history
    # ... omitted for brevity

    return attitudes
