"""Reusable ranking row for Kitty Garden."""

import pygame

from game.ui.components.label import Label
from game.ui.components.panel import Panel
from game.ui.theme import Theme


class LeaderboardRow:
    """Displays one completed round and its ranking position."""

    COLORS = (
        (255, 225, 155),
        (230, 216, 244),
        (255, 205, 176),
        (255, 229, 217),
        (255, 229, 217),
    )
    BORDERS = (
        (218, 158, 56),
        (169, 150, 189),
        (207, 137, 97),
        (207, 151, 143),
        (207, 151, 143),
    )

    def __init__(self, rank, row, y, font, small_font, medal=None):
        score, butterflies, lives, result, _ = row
        self._medal = medal
        self._medal_center = (238, y + 24)
        self._panel = Panel(
            pygame.Rect(204, y, 636, 48),
            background_color=self.COLORS[rank - 1],
            border_color=self.BORDERS[rank - 1],
            radius=23, border_width=2, opacity=255, shadow=False,
        )
        self._rank_panel = Panel(
            pygame.Rect(216, y + 4, 44, 40),
            background_color=(255, 220, 218),
            border_color=self.BORDERS[rank - 1],
            radius=20, border_width=2, opacity=255, shadow=False,
        )
        self._rank = Label(f"#{rank}", font, self._medal_center)
        self._labels = [
            Label(f"Score: {score}", font, (280, y + 24), alignment="left"),
            Label(f"butterflies: {butterflies}/10", font, (425, y + 24), alignment="left"),
            Label(f"Lives: {lives}", font, (580, y + 24), alignment="left"),
        ]
        victory = result == "VICTORY"
        self._badge = Panel(
            pygame.Rect(694, y + 8, 130, 32),
            background_color=(62, 125, 53) if victory else (180, 63, 81),
            border_color=(43, 91, 39) if victory else (135, 43, 56),
            radius=16, border_width=2, opacity=255, shadow=False,
        )
        self._result = Label(result, small_font, (759, y + 24), color=Theme.WHITE)

    def draw(self, surface):
        self._panel.draw(surface)
        if self._medal is not None:
            surface.blit(self._medal, self._medal.get_rect(center=self._medal_center))
        else:
            self._rank_panel.draw(surface)
            self._rank.draw(surface)
        for label in self._labels:
            label.draw(surface)
        self._badge.draw(surface)
        self._result.draw(surface)
