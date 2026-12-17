"""Abstract base class for game screens."""

from abc import ABC, abstractmethod

import pygame

from game.asset_manager import AssetManager


class BaseScreen(ABC):
    """Defines the contract for all UI screens."""

    def __init__(
        self,
        asset_manager: AssetManager
    ) -> None:

        self._asset_manager = asset_manager

    @abstractmethod
    def handle_event(
        self,
        event: pygame.event.Event
    ) -> None:
        """Processes screen events."""

        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        """Updates the screen."""

        pass

    @abstractmethod
    def draw(
        self,
        surface: pygame.Surface
    ) -> None:
        """Renders the screen."""

        pass