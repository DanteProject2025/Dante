"""
Package initializer for the psychology.motivation subpackage.
Exports the core integrator and profile getter.
"""

from .motivation import get_motivation_profile, integrate_motivation

__all__ = ["integrate_motivation", "get_motivation_profile"]
