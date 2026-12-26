"""Immutable difficulty settings for a Kitty Garden round."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class RoundRules:
    """Configures difficulty independently from the scenery renderer."""

    time_limit: float = 60.0
    capture_margin: int = 0
    butterfly_amplitude: float = 6.0
    butterfly_speed: float = 3.5
    damage_cooldown: float = 2.0

    def __post_init__(self) -> None:
        # Impede configurações inválidas que poderiam quebrar a partida.
        values = (
            self.time_limit, self.butterfly_amplitude,
            self.butterfly_speed, self.damage_cooldown
        )
        if not all(isfinite(value) for value in values):
            raise ValueError("Round rules must use finite values.")
        if self.time_limit <= 0:
            raise ValueError("Time limit must be positive.")
        if not isinstance(self.capture_margin, int) or self.capture_margin < 0:
            raise ValueError("Capture margin must be a nonnegative integer.")
        if self.butterfly_amplitude < 0 or self.butterfly_speed < 0:
            raise ValueError("Butterfly movement cannot be negative.")
        if self.damage_cooldown < 0:
            raise ValueError("Damage cooldown cannot be negative.")
