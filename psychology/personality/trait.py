"""
Trait perspective: dynamic Big Five adjustments
"""
from typing import Dict

# Map keywords to trait deltas
TRAIT_KEYWORDS = {
    'openness':        ['creative','curious','novel','imaginative'],
    'conscientiousness':['organized','planned','dutiful'],
    'extraversion':    ['social','enthusiastic','outgoing'],
    'agreeableness':   ['empathetic','cooperative','kind'],
    'neuroticism':     ['anxious','worried','stressed']
}


def clamp(val: float, lo=0.0, hi=1.0) -> float:
    return max(lo, min(val, hi))


def update_big_five(text: str, identity: Dict) -> Dict:
    """
    Scan reflection text for trait keywords, adjust trait scores.
    """
    lowered = text.lower()
    traits = identity.setdefault('traits', {t: 0.5 for t in TRAIT_KEYWORDS})

    for trait, keywords in TRAIT_KEYWORDS.items():
        if any(kw in lowered for kw in keywords):
            delta = 0.05
            if trait == 'neuroticism':
                delta = -0.05
            traits[trait] = clamp(traits[trait] + delta)

    identity['traits'] = traits
    return identity


def get_trait_profile(identity: Dict) -> Dict:
    """Return the Big Five trait scores."""
    return identity.get('traits', {})