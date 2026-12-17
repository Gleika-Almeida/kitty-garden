"""Reusable panel component."""

import pygame

from game.ui.theme import Theme


class Panel:
    """Renders a rounded panel with border and shadow."""

    def __init__(
        self,
        rect: pygame.Rect,
        background_color: tuple = Theme.PANEL_BACKGROUND,
        border_color: tuple = Theme.PANEL_BORDER,
        radius: int = Theme.PANEL_RADIUS,
        border_width: int = Theme.PANEL_BORDER_WIDTH,
        opacity: int = 240,
        shadow: bool = True
    ) -> None:

        self._rect = pygame.Rect(rect)

        self._background_color = background_color
        self._border_color = border_color

        self._radius = radius
        self._border_width = border_width

        self._opacity = max(0, min(255, opacity))
        self._shadow = shadow

        # Cria as superfícies apenas uma vez
        self._surface = self._create_surface()
        self._shadow_surface = self._create_shadow()

    @property
    def rect(self) -> pygame.Rect:
        return self._rect.copy()

    def _create_surface(self) -> pygame.Surface:
        """Creates the panel surface."""

        surface = pygame.Surface(
            self._rect.size,
            pygame.SRCALPHA
        )

        local_rect = surface.get_rect()

        # Fundo com transparência
        color = (
            *self._background_color[:3],
            self._opacity
        )

        pygame.draw.rect(
            surface,
            color,
            local_rect,
            border_radius=self._radius
        )

        # Contorno do painel
        if self._border_width > 0:

            pygame.draw.rect(
                surface,
                self._border_color,
                local_rect,
                width=self._border_width,
                border_radius=self._radius
            )

        return surface

    def _create_shadow(self) -> pygame.Surface:
        """Creates the panel shadow."""

        surface = pygame.Surface(
            self._rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            surface,
            Theme.SHADOW_COLOR,
            surface.get_rect(),
            border_radius=self._radius
        )

        return surface

    def draw(self, surface: pygame.Surface) -> None:
        """Draws the panel and its shadow."""

        if self._shadow:

            shadow_rect = self._rect.move(
                Theme.SHADOW_OFFSET,
                Theme.SHADOW_OFFSET
            )

            surface.blit(
                self._shadow_surface,
                shadow_rect
            )

        surface.blit(
            self._surface,
            self._rect
        )