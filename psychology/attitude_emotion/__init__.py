"""
Package initializer for psychology.attitude_emotion
Exports core integrators and utilities.
"""

from .attitude import get_attitude_profile, integrate_attitude
from .emotion import get_emotion_profile, integrate_emotion

__all__ = [
    "integrate_attitude",
    "get_attitude_profile",
    "integrate_emotion",
    "get_emotion_profile",
]
