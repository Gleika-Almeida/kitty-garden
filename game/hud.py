"""Gameplay heads-up display."""

import pygame

from game.settings import (
    WINDOW_WIDTH,
    CREAM,
    FOREST_GREEN,
    TITLE_FONT_PATH,
    BODY_FONT_PATH,
)


class HUD:
    """Displays gameplay information."""

    def __init__(self, asset_manager):

        path = (
            BODY_FONT_PATH
            if BODY_FONT_PATH.is_file()
            else None
        )

        self._font = asset_manager.load_font(
            path, 22
        )

    def draw(self, surface, lives, score, seeds, time):

        pygame.draw.rect(
            surface,
            CREAM,
            (15, 10, WINDOW_WIDTH - 30, 48),
            border_radius=14
        )

        information = (
            f"Lives: {lives}     "
            f"Seeds: {seeds}/10     "
            f"Score: {score}     "
            f"Time: {max(0, math_ceil(time))}s"
        )

        text = self._font.render(
            information, True, FOREST_GREEN
        )

        surface.blit(
            text,
            text.get_rect(
                center=(WINDOW_WIDTH // 2, 34)
            )
        )


def math_ceil(value):
    import math
    return math.ceil(value)