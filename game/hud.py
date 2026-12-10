"""Custom heads-up display for Kitty Garden."""

import math

import pygame

from game.asset_manager import AssetManager
from game.settings import UI_DIR, BODY_FONT_PATH

from game.ui.theme import Theme
from game.ui.components.panel import Panel
from game.ui.components.label import Label


class HUD:
    """Displays lives, butterflies, score and time."""

    MAX_LIVES = 3
    MAX_BUTTERFLIES = 10
    CRITICAL_TIME = 10

    def __init__(
        self,
        asset_manager: AssetManager
    ) -> None:

        self._asset_manager = asset_manager
        self._assets_dir = UI_DIR / "hud"

        # Carrega a fonte personalizada
        font_path = (
            BODY_FONT_PATH
            if BODY_FONT_PATH.is_file()
            else None
        )

        self._font = asset_manager.load_font(
            font_path, 23
        )

        self._small_font = asset_manager.load_font(
            font_path, 21
        )

        # Carrega os ícones do HUD
        self._heart = self._load_icon(
            "heart.png", (36, 36)
        )

        self._butterfly = self._load_icon(
            "butterfly.png", (50, 50)
        )

        self._star = self._load_icon(
            "star.png", (46, 46)
        )

        self._clock = self._load_icon(
            "clock.png", (46, 46)
        )

        # Cria o coração desativado
        self._empty_heart = self._create_empty_heart()

        # Cria os quatro cartões
        self._cards = []

        card_positions = [
            (12, 12, 214, 74),
            (238, 12, 268, 74),
            (518, 12, 204, 74),
            (734, 12, 214, 74)
        ]

        for position in card_positions:

            rect = pygame.Rect(position)

            outer = Panel(
                rect=rect,
                background_color=Theme.BLOSSOM_PINK,
                radius=23,
                opacity=255
            )

            inner = Panel(
                rect=rect.inflate(-10, -10),
                background_color=Theme.CREAM,
                border_color=(232, 164, 173),
                radius=19,
                border_width=2,
                opacity=255,
                shadow=False
            )

            self._cards.append((outer, inner))

        # Textos da interface
        self._lives_label = Label(
            text="Lives",
            font=self._small_font,
            position=(29, 49),
            alignment="left"
        )

        self._butterflies_label = Label(
            text="Butterflies 0/10",
            font=self._small_font,
            position=(308, 34),
            alignment="left"
        )

        self._score_label = Label(
            text="Score 0",
            font=self._font,
            position=(584, 49),
            alignment="left"
        )

        self._time_label = Label(
            text="Time 60s",
            font=self._font,
            position=(802, 49),
            alignment="left"
        )

        # Texto vermelho para tempo crítico
        self._critical_time_label = Label(
            text="Time 10s",
            font=self._font,
            position=(802, 49),
            color=(175, 52, 75),
            alignment="left"
        )

    # ==================================================
    # Asset loading
    # ==================================================

    def _load_icon(
        self,
        filename: str,
        max_size: tuple[int, int]
    ) -> pygame.Surface | None:
        """Loads an icon preserving its proportions."""

        path = self._assets_dir / filename

        if not path.is_file():

            print(f"HUD asset not found: {path}")
            return None

        image = self._asset_manager.load_image(path)

        # Remove margens transparentes
        bounds = image.get_bounding_rect()

        if bounds.width > 0 and bounds.height > 0:

            image = image.subsurface(bounds).copy()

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

    def _create_empty_heart(
        self
    ) -> pygame.Surface | None:
        """Creates a desaturated heart."""

        if self._heart is None:
            return None

        empty_heart = pygame.transform.grayscale(
            self._heart
        )

        empty_heart.set_alpha(110)

        return empty_heart

    # ==================================================
    # Rendering helpers
    # ==================================================

    def _draw_icon(
        self,
        surface: pygame.Surface,
        image: pygame.Surface | None,
        center: tuple[int, int]
    ) -> None:
        """Draws a centered icon."""

        if image is not None:

            rect = image.get_rect(
                center=center
            )

            surface.blit(image, rect)

    def _draw_cards(
        self,
        surface: pygame.Surface
    ) -> None:
        """Draws all HUD cards."""

        for outer, inner in self._cards:

            outer.draw(surface)
            inner.draw(surface)

    # ==================================================
    # Lives
    # ==================================================

    def _draw_lives(
        self,
        surface: pygame.Surface,
        lives: int
    ) -> None:
        """Displays the remaining lives."""

        self._lives_label.draw(surface)

        lives = max(
            0,
            min(self.MAX_LIVES, lives)
        )

        for index in range(self.MAX_LIVES):

            x = 107 + index * 42
            y = 49

            image = (
                self._heart
                if index < lives
                else self._empty_heart
            )

            if image is not None:

                self._draw_icon(
                    surface,
                    image,
                    (x, y)
                )

            else:

                # Alternativa caso o asset esteja ausente
                color = (
                    Theme.BLOSSOM_PINK
                    if index < lives
                    else (185, 180, 175)
                )

                pygame.draw.circle(
                    surface,
                    color,
                    (x, y),
                    13
                )

    # ==================================================
    # Butterflies
    # ==================================================

    def _draw_butterflies(
        self,
        surface: pygame.Surface,
        butterflies: int
    ) -> None:
        """Displays captured butterflies and progress."""

        self._draw_icon(
            surface,
            self._butterfly,
            (272, 49)
        )

        self._butterflies_label.set_text(
            f"Butterflies {butterflies}/"
            f"{self.MAX_BUTTERFLIES}"
        )

        self._butterflies_label.draw(surface)

        # Fundo da barra de progresso
        bar_rect = pygame.Rect(
            308, 54, 178, 13
        )

        pygame.draw.rect(
            surface,
            (225, 209, 188),
            bar_rect,
            border_radius=7
        )

        # Calcula o progresso da captura
        progress = max(
            0.0,
            min(
                1.0,
                butterflies / self.MAX_BUTTERFLIES
            )
        )

        progress_width = round(
            (bar_rect.width - 4) * progress
        )

        if progress_width > 0:

            progress_rect = pygame.Rect(
                bar_rect.x + 2,
                bar_rect.y + 2,
                progress_width,
                bar_rect.height - 4
            )

            progress_color = (
                Theme.HONEY_GOLD
                if progress >= 1.0
                else (131, 181, 104)
            )

            pygame.draw.rect(
                surface,
                progress_color,
                progress_rect,
                border_radius=5
            )

    # ==================================================
    # Score
    # ==================================================

    def _draw_score(
        self,
        surface: pygame.Surface,
        score: int
    ) -> None:
        """Displays the current score."""

        self._draw_icon(
            surface,
            self._star,
            (550, 49)
        )

        self._score_label.set_text(
            f"Score {score}"
        )

        self._score_label.draw(surface)

    # ==================================================
    # Timer
    # ==================================================

    def _draw_timer(
        self,
        surface: pygame.Surface,
        time: float
    ) -> None:
        """Displays the remaining time."""

        seconds = max(
            0, math.ceil(time)
        )

        self._draw_icon(
            surface,
            self._clock,
            (768, 49)
        )

        # Alerta nos últimos dez segundos
        if seconds <= self.CRITICAL_TIME:

            self._critical_time_label.set_text(
                f"Time {seconds}s"
            )

            self._critical_time_label.draw(
                surface
            )

        else:

            self._time_label.set_text(
                f"Time {seconds}s"
            )

            self._time_label.draw(surface)

    # ==================================================
    # Main rendering
    # ==================================================

    def draw(
        self,
        surface: pygame.Surface,
        lives: int,
        score: int,
        seeds: int,
        time: float
    ) -> None:
        """Renders the complete gameplay HUD."""

        # Compatibilidade com a implementação atual
        # do Level e do banco de dados.
        butterflies = seeds

        self._draw_cards(surface)

        self._draw_lives(
            surface, lives
        )

        self._draw_butterflies(
            surface, butterflies
        )

        self._draw_score(
            surface, score
        )

        self._draw_timer(
            surface, time
        )