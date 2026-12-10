"""Pause screen for Kitty Garden."""

from collections.abc import Callable

import pygame

from game.asset_manager import AssetManager
from game.settings import WINDOW_SIZE, UI_DIR

from game.ui.theme import Theme
from game.ui.components.label import Label
from game.ui.components.panel import Panel
from game.ui.components.button import Button
from game.ui.screens.base_screen import BaseScreen


class PauseScreen(BaseScreen):
    """Displays the interactive pause menu."""

    def __init__(
        self,
        asset_manager: AssetManager,
        title_font: pygame.font.Font,
        body_font: pygame.font.Font,
        on_resume: Callable[[], None],
        on_menu: Callable[[], None]
    ) -> None:

        super().__init__(asset_manager)

        self._on_resume = on_resume
        self._on_menu = on_menu

        # Camada escura semitransparente
        self._overlay = pygame.Surface(
            WINDOW_SIZE,
            pygame.SRCALPHA
        )

        self._overlay.fill((25, 35, 30, 130))

        # Carrega os assets decorativos
        self._assets_dir = UI_DIR / "ranking"

        self._mascot = self._load_image(
            "kitty_mascot.png", (160, 180)
        )

        self._flowers = self._load_image(
            "flowers.png", (130, 80)
        )

        self._paw = self._load_image(
            "paw_icon.png", (40, 40)
        )

        # Painel externo
        self._outer_panel = Panel(
            rect=pygame.Rect(220, 90, 520, 370),
            background_color=Theme.BLOSSOM_PINK,
            radius=35,
            opacity=255
        )

        # Painel interno
        self._inner_panel = Panel(
            rect=pygame.Rect(230, 100, 500, 350),
            background_color=Theme.CREAM,
            border_color=(239, 170, 177),
            radius=28,
            opacity=255,
            shadow=False
        )

        self._title = Label(
            text="Game Paused",
            font=title_font,
            position=(480, 150),
            color=Theme.CREAM,
            outline_color=Theme.CHOCOLATE_BROWN,
            outline_width=4
        )

        self._subtitle = Label(
            text="Take a little break, Kitty!",
            font=body_font,
            position=(480, 205)
        )

        self._buttons = [
            Button(
                text="Resume Game",
                rect=pygame.Rect(300, 245, 360, 54),
                font=body_font,
                on_click=on_resume,
                background_color=Theme.HONEY_GOLD
            ),

            Button(
                text="Main Menu",
                rect=pygame.Rect(300, 320, 360, 54),
                font=body_font,
                on_click=on_menu,
                background_color=Theme.BLOSSOM_PINK
            )
        ]

        self._controls = Label(
            text="ESC: Resume | M: Menu",
            font=body_font,
            position=(480, 417)
        )

        self._focused_index = 0
        self.reset_focus()

    def _load_image(self, filename, max_size):
        """Loads a decorative image."""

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
        """Draws an image centered at a position."""

        if image is not None:
            surface.blit(
                image,
                image.get_rect(center=center)
            )

    def reset_focus(self):
        """Restores the initial keyboard focus."""

        self._focused_index = 0

        for index, button in enumerate(self._buttons):
            button.set_focus(index == 0)

    def _change_focus(self, direction):
        """Changes the focused button."""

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
        """Processes pause screen events."""

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                self._on_resume()
                return

            if event.key == pygame.K_m:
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
        """Updates the pause screen."""

        pass

    def draw(self, surface):
        """Draws the pause menu over the game."""

        # Escurece o cenário da partida
        surface.blit(self._overlay, (0, 0))

        self._outer_panel.draw(surface)
        self._inner_panel.draw(surface)

        # Elementos decorativos
        self._draw_image(
            surface, self._flowers, (480, 88)
        )

        self._draw_image(
            surface, self._mascot, (150, 410)
        )

        self._draw_image(
            surface, self._paw, (263, 275)
        )

        self._draw_image(
            surface, self._paw, (697, 275)
        )

        # Textos e botões
        self._title.draw(surface)
        self._subtitle.draw(surface)

        for button in self._buttons:
            button.draw(surface)

        self._controls.draw(surface)