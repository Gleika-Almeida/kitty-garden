"""Gameplay obstacle."""

import pygame

from game.entities.entity import Entity
from game.settings import GROUND_Y, FOREST_GREEN


class Obstacle(Entity):
    """Represents an obstacle on the ground."""

    def __init__(self, x):
        super().__init__(
            x, GROUND_Y - 35, 44, 35
        )

    def update(self, dt):
        pass

    def draw(self, surface):
        pygame.draw.rect(
            surface,
            (125, 137, 130),
            self.rect,
            border_radius=12
        )

        pygame.draw.rect(
            surface,
            FOREST_GREEN,
            self.rect,
            width=2,
            border_radius=12
        )