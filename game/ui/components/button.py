"""Reusable interactive button component."""

from collections.abc import Callable

import pygame

from game.ui.theme import Theme
from game.ui.components.label import Label


class Button:
    """Interactive button with hover and keyboard support."""

    def __init__(
        self,
        text: str,
        rect: pygame.Rect,
        font: pygame.font.Font,
        on_click: Callable[[], None],
        background_color: tuple = Theme.BUTTON_DEFAULT
    ) -> None:

        self._rect = pygame.Rect(rect)
        self._on_click = on_click
        self._background_color = background_color

        self._hovered = False
        self._pressed = False
        self._focused = False
        self._enabled = True

        self._label = Label(
            text=text,
            font=font,
            position=self._rect.center,
            color=Theme.TEXT_PRIMARY
        )

        # Cria a superfície da sombra
        self._shadow = pygame.Surface(
            self._rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            self._shadow,
            Theme.SHADOW_COLOR,
            self._shadow.get_rect(),
            border_radius=Theme.BUTTON_RADIUS
        )

    @property
    def rect(self) -> pygame.Rect:
        return self._rect.copy()

    @property
    def hovered(self) -> bool:
        return self._hovered

    @property
    def focused(self) -> bool:
        return self._focused

    def set_focus(self, focused: bool) -> None:
        """Updates keyboard focus."""

        self._focused = focused

    def set_enabled(self, enabled: bool) -> None:
        """Enables or disables interaction."""

        self._enabled = enabled

        if not enabled:
            self._pressed = False
            self._hovered = False

    def handle_event(
        self,
        event: pygame.event.Event
    ) -> bool:
        """Processes mouse and keyboard events."""

        if not self._enabled:
            return False

        # Verifica a posição do mouse
        if event.type == pygame.MOUSEMOTION:

            self._hovered = self._rect.collidepoint(
                event.pos
            )

        # Detecta o início de um clique
        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                self._pressed = self._rect.collidepoint(
                    event.pos
                )

                if self._pressed:
                    return True

        # Executa a ação ao liberar o botão
        elif event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:

                was_pressed = self._pressed
                self._pressed = False

                if (
                    was_pressed
                    and self._rect.collidepoint(event.pos)
                ):
                    self._on_click()
                    return True

        # Ativação pelo teclado
        elif event.type == pygame.KEYDOWN:

            if self._focused and event.key in (
                pygame.K_RETURN,
                pygame.K_SPACE
            ):
                self._on_click()
                return True

        return False

    def draw(self, surface: pygame.Surface) -> None:
        """Draws the button."""

        # Seleciona a cor conforme o estado
        if not self._enabled:
            color = (190, 190, 190)

        elif self._pressed:
            color = Theme.BUTTON_PRESSED

        elif self._hovered or self._focused:
            color = Theme.BUTTON_HOVER

        else:
            color = self._background_color

        # Renderiza a sombra
        shadow_rect = self._rect.move(
            Theme.SHADOW_OFFSET,
            Theme.SHADOW_OFFSET
        )

        surface.blit(
            self._shadow,
            shadow_rect
        )

        # Renderiza o fundo
        pygame.draw.rect(
            surface,
            color,
            self._rect,
            border_radius=Theme.BUTTON_RADIUS
        )

        # Renderiza o contorno
        pygame.draw.rect(
            surface,
            Theme.BUTTON_BORDER,
            self._rect,
            width=Theme.BUTTON_BORDER_WIDTH,
            border_radius=Theme.BUTTON_RADIUS
        )

        # Indicador visual do foco pelo teclado
        if self._focused and self._enabled:

            focus_rect = self._rect.inflate(8, 8)

            pygame.draw.rect(
                surface,
                Theme.HONEY_GOLD,
                focus_rect,
                width=2,
                border_radius=Theme.BUTTON_RADIUS + 4
            )

        self._label.draw(surface)