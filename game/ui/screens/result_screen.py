"""Victory and defeat screens for Kitty Garden."""

from collections.abc import Callable

import pygame

from game.asset_manager import AssetManager
from game.settings import (
    WINDOW_SIZE,
    BACKGROUND_IMAGE_PATH,
    UI_DIR,
)

from game.ui.theme import Theme
from game.ui.components.label import Label
from game.ui.components.panel import Panel
from game.ui.components.button import Button
from game.ui.screens.base_screen import BaseScreen


class ResultScreen(BaseScreen):
    """Displays the result of a completed round."""

    def __init__(
        self,
        asset_manager: AssetManager,
        title_font: pygame.font.Font,
        body_font: pygame.font.Font,
        on_restart: Callable[[], None],
        on_menu: Callable[[], None],
        victory: bool,
        score: int,
        seeds: int,
        lives: int,
        saved: bool
    ) -> None:

        super().__init__(asset_manager)

        self._on_restart = on_restart
        self._on_menu = on_menu

        self._victory = victory

        # Diretório dos assets personalizados
        self._assets_dir = UI_DIR / "ranking"

        # Carrega as ilustrações
        self._background = self._load_background()

        self._mascot = self._load_image(
            "kitty_mascot.png", (190, 210)
        )

        self._flowers = self._load_image(
            "flowers.png", (115, 75)
        )

        self._paw = self._load_image(
            "paw_icon.png", (42, 42)
        )

        self._crown = self._load_image(
            "crown.png", (115, 90)
        )

        self._sparkle = self._load_image(
            "sparkle.png", (60, 60)
        )

        # Cores e mensagens do resultado
        accent = (
            Theme.HONEY_GOLD
            if victory
            else Theme.BLOSSOM_PINK
        )

        title = (
            "Garden Completed!"
            if victory
            else "Try Again!"
        )

        message = (
            "You caught all magic butterflies!"
            if victory
            else "Every garden needs a little patience."
        )

        # Painel externo rosa
        self._outer_panel = Panel(
            rect=pygame.Rect(190, 90, 640, 420),
            background_color=Theme.BLOSSOM_PINK,
            radius=35,
            opacity=255
        )

        # Painel interno creme
        self._inner_panel = Panel(
            rect=pygame.Rect(200, 100, 620, 400),
            background_color=Theme.CREAM,
            border_color=(239, 170, 177),
            radius=28,
            opacity=255,
            shadow=False
        )

        # Fonte específica para o título
        result_font = self._asset_manager.load_font(
            self._get_title_font_path(),
            48
        )

        self._title = Label(
            text=title,
            font=result_font,
            position=(510, 151),
            color=Theme.CREAM,
            outline_color=Theme.CHOCOLATE_BROWN,
            outline_width=4
        )

        self._message = Label(
            text=message,
            font=body_font,
            position=(510, 194)
        )

        # Painel com os resultados
        self._stats_panel = Panel(
            rect=pygame.Rect(215, 220, 590, 65),
            background_color=accent,
            radius=22,
            opacity=255,
            shadow=False
        )

        self._stats = Label(
            text=(
                f"Score: {score}   |   "
                f"Butterflies: {seeds}/10   |   "
                f"Lives: {lives}"
            ),
            font=body_font,
            position=(510, 252)
        )

        # Estado da persistência SQLite
        save_message = (
            "Score saved!"
            if saved
            else "Score could not be saved."
        )

        self._save_label = Label(
            text=save_message,
            font=body_font,
            position=(510, 310),
            color=(
                Theme.FOREST_GREEN
                if saved
                else (160, 55, 65)
            )
        )

        # Botões interativos
        self._buttons = [
            Button(
                text=(
                    "Play Again"
                    if victory
                    else "Try Again"
                ),
                rect=pygame.Rect(325, 345, 370, 54),
                font=body_font,
                on_click=on_restart,
                background_color=Theme.HONEY_GOLD
            ),

            Button(
                text="Main Menu",
                rect=pygame.Rect(325, 420, 370, 54),
                font=body_font,
                on_click=on_menu
            )
        ]

        self._focused_index = 0
        self._buttons[0].set_focus(True)

    def _get_title_font_path(self):
        """Returns the custom font path."""

        from game.settings import TITLE_FONT_PATH

        if TITLE_FONT_PATH.is_file():
            return TITLE_FONT_PATH

        return None

    def _load_background(self):
        """Loads the garden background."""

        if BACKGROUND_IMAGE_PATH.is_file():
            return self._asset_manager.load_image(
                BACKGROUND_IMAGE_PATH,
                WINDOW_SIZE
            )

        return None

    def _load_image(self, filename, max_size):
        """Loads an image preserving its proportions."""

        path = self._assets_dir / filename

        if not path.is_file():
            return None

        image = self._asset_manager.load_image(path)

        width, height = image.get_size()

        scale = min(
            max_size[0] / width,
            max_size[1] / height
        )

        size = (
            max(1, round(width * scale)),
            max(1, round(height * scale))
        )

        return pygame.transform.smoothscale(
            image, size
        )

    def _draw_image(self, surface, image, center):
        """Draws a decorative image."""

        if image is not None:
            rect = image.get_rect(center=center)
            surface.blit(image, rect)

    def _change_focus(self, direction):
        """Changes keyboard focus."""

        self._buttons[self._focused_index].set_focus(
            False
        )

        self._focused_index = (
            self._focused_index + direction
        ) % len(self._buttons)

        self._buttons[self._focused_index].set_focus(
            True
        )

    def handle_event(self, event):
        """Processes mouse and keyboard events."""

        if event.type == pygame.KEYDOWN:

            if event.key in (
                pygame.K_ESCAPE,
                pygame.K_m
            ):
                self._on_menu()
                return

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
                    and getattr(event, "mod", 0)
                    & pygame.KMOD_SHIFT
                ):
                    direction = -1

                self._change_focus(direction)
                return

        for button in self._buttons:
            if button.handle_event(event):
                break

    def update(self, dt):
        """Updates the result screen."""

        pass

    def draw(self, surface):
        """Renders the complete result screen."""

        # Cenário
        if self._background is not None:
            surface.blit(self._background, (0, 0))
        else:
            surface.fill(Theme.SAGE_GREEN)

        # Painéis principais
        self._outer_panel.draw(surface)
        self._inner_panel.draw(surface)

        # Mascote e decoração
        self._draw_image(
            surface, self._mascot, (105, 405)
        )

        self._draw_image(
            surface, self._flowers, (855, 460)
        )

        self._draw_image(
            surface, self._paw, (280, 375)
        )

        self._draw_image(
            surface, self._paw, (740, 375)
        )

        # Decoração específica de cada resultado
        if self._victory:

            self._draw_image(
                surface, self._crown, (510, 72)
            )

            self._draw_image(
                surface, self._sparkle, (270, 115)
            )

            self._draw_image(
                surface, self._sparkle, (750, 115)
            )

        else:

            self._draw_image(
                surface, self._flowers, (510, 75)
            )

        # Informações da partida
        self._title.draw(surface)
        self._message.draw(surface)

        self._stats_panel.draw(surface)
        self._stats.draw(surface)
        self._save_label.draw(surface)

        # Botões
        for button in self._buttons:
            button.draw(surface)