"""
Package initializer for psychology.attitude_emotion
Exports core integrators and utilities.
"""
from .attitude import integrate_attitude, get_attitude_profile
from .emotion import integrate_emotion, get_emotion_profile

__all__ = [
    'integrate_attitude', 'get_attitude_profile',
    'integrate_emotion', 'get_emotion_profile'
]