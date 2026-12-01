"""Magic seed collectible."""

import pygame
import math

from game.entities.entity import Entity
from game.settings import (
    HONEY_YELLOW,
    CREAM,
    FOREST_GREEN,
)


class Collectible(Entity):
    """Represents a magic seed."""

    def __init__(self, x, y):
        super().__init__(x, y, 28, 28)

        self.collected = False
        self.value = 10
        self._time = 0.0

    def update(self, dt):
        self._time += dt

    def draw(self, surface):
        if self.collected:
            return

        x, y = self.rect.center

        y += round(math.sin(self._time * 4) * 4)

        pygame.draw.ellipse(
            surface,
            HONEY_YELLOW,
            (x - 10, y - 12, 20, 24)
        )

        pygame.draw.ellipse(
            surface,
            FOREST_GREEN,
            (x - 10, y - 12, 20, 24),
            2
        )

        pygame.draw.circle(
            surface, CREAM,
            (x - 3, y - 5), 4
        )