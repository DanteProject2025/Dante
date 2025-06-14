"""
Package initializer for the psychology.motivation subpackage.
Exports the core integrator and profile getter.
"""
from .motivation import integrate_motivation, get_motivation_profile

__all__ = ['integrate_motivation', 'get_motivation_profile']