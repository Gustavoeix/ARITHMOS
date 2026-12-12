"""Public axioma interface."""

from arithmos.verify import generate, verify

from .kernel import verify_term

__all__ = ["generate", "verify", "verify_term"]
