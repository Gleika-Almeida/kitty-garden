"""Game environment rendering."""

import pygame

from game.settings import (
    BACKGROUND_IMAGE_PATH,
    WINDOW_SIZE,
    WINDOW_WIDTH,
    GROUND_Y,
    GROUND_HEIGHT,
    SKY_BLUE,
    SAGE_GREEN,
)


class Background:
    """Renders the game environment."""

    def __init__(self, asset_manager):
        self._image = None

        if BACKGROUND_IMAGE_PATH.is_file():
            self._image = asset_manager.load_image(
                BACKGROUND_IMAGE_PATH,
                WINDOW_SIZE
            )

    def draw(self, surface):
        if self._image is not None:
            surface.blit(self._image, (0, 0))
        else:
            surface.fill(SKY_BLUE)

            pygame.draw.rect(
                surface,
                SAGE_GREEN,
                (
                    0,
                    GROUND_Y,
                    WINDOW_WIDTH,
                    GROUND_HEIGHT
                )
            )