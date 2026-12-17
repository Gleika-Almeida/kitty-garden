"""Reusable text component."""

import pygame

from game.ui.theme import Theme


class Label:
    """Renders text with optional outline and alignment."""

    def __init__(
        self,
        text: str,
        font: pygame.font.Font,
        position: tuple[int, int],
        color: tuple = Theme.TEXT_PRIMARY,
        outline_color: tuple | None = None,
        outline_width: int = 0,
        alignment: str = "center"
    ) -> None:

        self._text = text
        self._font = font
        self._position = position
        self._color = color
        self._outline_color = outline_color
        self._outline_width = outline_width
        self._alignment = alignment

        # Armazena o texto renderizado em cache
        self._surface = self._render()

    @property
    def text(self) -> str:
        return self._text

    def set_text(self, text: str) -> None:
        """Updates the displayed text."""

        if text != self._text:
            self._text = text
            self._surface = self._render()

    def _render(self) -> pygame.Surface:
        """Creates the text surface."""

        text_surface = self._font.render(
            self._text,
            True,
            self._color
        )

        # Retorna o texto sem contorno
        if (
            self._outline_color is None
            or self._outline_width <= 0
        ):
            return text_surface

        width, height = text_surface.get_size()
        padding = self._outline_width

        surface = pygame.Surface(
            (
                width + padding * 2,
                height + padding * 2
            ),
            pygame.SRCALPHA
        )

        outline_surface = self._font.render(
            self._text,
            True,
            self._outline_color
        )

        # Desenha o contorno ao redor do texto
        for x in range(-padding, padding + 1):
            for y in range(-padding, padding + 1):

                if x * x + y * y <= padding * padding:

                    surface.blit(
                        outline_surface,
                        (padding + x, padding + y)
                    )

        surface.blit(
            text_surface,
            (padding, padding)
        )

        return surface

    def draw(self, surface: pygame.Surface) -> None:
        """Draws the label on the target surface."""

        rect = self._surface.get_rect()

        if self._alignment == "left":
            rect.midleft = self._position

        elif self._alignment == "right":
            rect.midright = self._position

        else:
            rect.center = self._position

        surface.blit(self._surface, rect)