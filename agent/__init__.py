"""Universal AI Agent package.

The legacy CLI is loaded lazily so the policy/runtime package can be tested
without importing optional UI, dotenv or provider dependencies.
"""

__all__ = ["UniversalAgent"]


def __getattr__(name):
    if name == "UniversalAgent":
        from .core import UniversalAgent
        return UniversalAgent
    raise AttributeError(name)
