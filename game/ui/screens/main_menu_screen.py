"""Main menu screen for Kitty Garden."""

from collections.abc import Callable

import pygame

from game.asset_manager import AssetManager
from game.settings import (
    WINDOW_SIZE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    BACKGROUND_IMAGE_PATH,
    PLAYER_IMAGE_PATH,
)
from game.ui.theme import Theme
from game.ui.components.label import Label
from game.ui.components.panel import Panel
from game.ui.components.button import Button
from game.ui.screens.base_screen import BaseScreen


class MainMenuScreen(BaseScreen):
    """Manages the main menu interface."""

    def __init__(
        self,
        asset_manager: AssetManager,
        title_font: pygame.font.Font,
        subtitle_font: pygame.font.Font,
        body_font: pygame.font.Font,
        on_start: Callable[[], None],
        on_ranking: Callable[[], None],
        on_exit: Callable[[], None]
    ) -> None:

        super().__init__(asset_manager)

        self._on_ranking = on_ranking
        self._on_exit = on_exit

        self._center_x = WINDOW_WIDTH // 2

        # Carrega os recursos gráficos
        self._background = self._load_background()
        self._kitty = self._load_kitty()

        # Título principal
        self._title = Label(
            text="Kitty Garden",
            font=title_font,
            position=(self._center_x, 85),
            color=Theme.CREAM,
            outline_color=Theme.CHOCOLATE_BROWN,
            outline_width=4
        )

        # Faixa decorativa do subtítulo
        self._subtitle_panel = Panel(
            rect=pygame.Rect(230, 125, 500, 48),
            background_color=Theme.BLOSSOM_PINK,
            radius=18,
            opacity=255
        )

        self._subtitle = Label(
            text="A Little Cozy Adventure",
            font=subtitle_font,
            position=(self._center_x, 149),
            color=Theme.TEXT_PRIMARY
        )

        # Painel com o objetivo do jogo
        self._objective_panel = Panel(
            rect=pygame.Rect(260, 195, 440, 48),
            opacity=245,
            radius=20
        )

        self._objective = Label(
            text="Catch 10 magic butterflies!",
            font=body_font,
            position=(self._center_x, 219)
        )

        # Cria os botões do menu
        self._buttons = [

            Button(
                text="Start Game",
                rect=pygame.Rect(300, 265, 360, 54),
                font=body_font,
                on_click=on_start
            ),

            Button(
                text="Top Scores",
                rect=pygame.Rect(300, 333, 360, 54),
                font=body_font,
                on_click=on_ranking,
                background_color=Theme.HONEY_GOLD
            ),

            Button(
                text="Exit Game",
                rect=pygame.Rect(300, 401, 360, 54),
                font=body_font,
                on_click=on_exit,
                background_color=Theme.BLOSSOM_PINK
            )
        ]

        # Instruções dos controles
        self._controls_panel = Panel(
            rect=pygame.Rect(245, 478, 470, 40),
            radius=16,
            opacity=245,
            shadow=False
        )

        self._controls = Label(
            text="A/D: Move | SPACE: Jump",
            font=body_font,
            position=(self._center_x, 498)
        )

        # Define o foco inicial
        self._focused_index = 0
        self.reset_focus()

    # ==================================================
    # Assets
    # ==================================================

    def _load_background(self) -> pygame.Surface | None:
        """Loads the main menu background."""

        if BACKGROUND_IMAGE_PATH.is_file():

            return self._asset_manager.load_image(
                BACKGROUND_IMAGE_PATH,
                WINDOW_SIZE
            )

        return None

    def _load_kitty(self) -> pygame.Surface | None:
        """Loads the decorative cat."""

        if PLAYER_IMAGE_PATH.is_file():

            image = self._asset_manager.load_image(
                PLAYER_IMAGE_PATH
            )

            # Preserva as proporções do personagem
            width, height = image.get_size()
            scale = 145 / max(width, height)

            size = (
                max(1, round(width * scale)),
                max(1, round(height * scale))
            )

            return pygame.transform.smoothscale(
                image,
                size
            )

        return None

    # ==================================================
    # Keyboard navigation
    # ==================================================

    def reset_focus(self) -> None:
        """Restores the initial button focus."""

        self._focused_index = 0

        for index, button in enumerate(self._buttons):

            button.set_focus(index == 0)

    def _change_focus(self, direction: int) -> None:
        """Moves focus between menu buttons."""

        self._buttons[
            self._focused_index
        ].set_focus(False)

        self._focused_index = (
            self._focused_index + direction
        ) % len(self._buttons)

        self._buttons[
            self._focused_index
        ].set_focus(True)

    # ==================================================
    # Events
    # ==================================================

    def handle_event(
        self,
        event: pygame.event.Event
    ) -> None:
        """Processes mouse and keyboard events."""

        if event.type == pygame.KEYDOWN:

            # Navegação entre os botões
            if event.key in (
                pygame.K_TAB,
                pygame.K_DOWN,
                pygame.K_UP
            ):

                direction = (
                    -1 if event.key == pygame.K_UP
                    else 1
                )

                if (
                    event.key == pygame.K_TAB
                    and event.mod & pygame.KMOD_SHIFT
                ):
                    direction = -1

                self._change_focus(direction)
                return

            # Atalho para o ranking
            if event.key == pygame.K_r:
                self._on_ranking()
                return

        # Encaminha os eventos aos componentes
        for button in self._buttons:

            if button.handle_event(event):
                break

    def update(self, dt: float) -> None:
        """Updates the main menu."""

        pass

    # ==================================================
    # Rendering
    # ==================================================

    def draw(self, surface: pygame.Surface) -> None:
        """Renders the complete main menu."""

        # Renderiza o cenário
        if self._background is not None:

            surface.blit(
                self._background,
                (0, 0)
            )

        else:

            surface.fill(Theme.SAGE_GREEN)

        # Renderiza o personagem decorativo
        if self._kitty is not None:

            kitty_rect = self._kitty.get_rect(
                midbottom=(155, 430)
            )

            surface.blit(
                self._kitty,
                kitty_rect
            )

        # Título
        self._title.draw(surface)

        # Subtítulo
        self._subtitle_panel.draw(surface)
        self._subtitle.draw(surface)

        # Objetivo
        self._objective_panel.draw(surface)
        self._objective.draw(surface)

        # Botões
        for button in self._buttons:
            button.draw(surface)

        # Instruções
        self._controls_panel.draw(surface)
        self._controls.draw(surface)