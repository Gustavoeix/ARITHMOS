"""Public computatio interface."""

from arithmos.domains import solve, samples

from arithmos.linear import Linear, solve_linear

__all__ = ["Linear", "solve_linear", "solve", "samples"]
