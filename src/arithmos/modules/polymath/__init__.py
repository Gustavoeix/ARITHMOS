"""Public polymath interface."""

from arithmos.trials import paired

from .cooperation import cooperate
from .egyptian import propose
from .expedition import audit, replay, witness

__all__ = ["audit", "cooperate", "paired", "propose", "replay", "witness"]
