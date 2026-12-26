"""Abstract base class for game entities."""

from abc import ABC, abstractmethod

import pygame


class Entity(ABC):
    """Defines the common contract for game entities."""

    def __init__(self, x, y, width, height):
        self._position = pygame.Vector2(x, y)
        self._rect = pygame.Rect(x, y, width, height)

    @property
    def rect(self):
        return self._rect

    @property
    def position(self):
        return self._position.copy()

    def _sync_rect(self):
        self._rect.topleft = (
            round(self._position.x),
            round(self._position.y)
        )

    @abstractmethod
    def update(self, dt):
        pass

    @abstractmethod
    def draw(self, surface, camera_x: int = 0):
        pass
