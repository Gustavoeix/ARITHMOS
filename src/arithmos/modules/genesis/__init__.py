"""Public genesis interface."""

from arithmos.branches import synthesize

from arithmos.linear import LinearFamily, synthesize_family

__all__ = ["LinearFamily", "synthesize_family", "synthesize"]
