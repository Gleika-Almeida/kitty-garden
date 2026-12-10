"""Illustrated ranking screen for Kitty Garden."""

import pygame

from game.settings import BACKGROUND_IMAGE_PATH, BODY_FONT_PATH, UI_DIR, WINDOW_SIZE
from game.ui.theme import Theme
from game.ui.components.label import Label
from game.ui.components.panel import Panel
from game.ui.components.button import Button
from game.ui.components.leaderboard_row import LeaderboardRow
from game.ui.screens.base_screen import BaseScreen


class RankingScreen(BaseScreen):
    """Displays SQLite results using decorative PNG assets."""

    def __init__(self, asset_manager, title_font, body_font, on_back):
        super().__init__(asset_manager)
        self._on_back = on_back
        self._body_font = body_font
        font_path = BODY_FONT_PATH if BODY_FONT_PATH.is_file() else None
        self._row_font = asset_manager.load_font(font_path, 22)
        self._small_font = asset_manager.load_font(font_path, 17)
        self._asset_dir = UI_DIR / "ranking"
        self._background = (
            asset_manager.load_image(BACKGROUND_IMAGE_PATH, WINDOW_SIZE)
            if BACKGROUND_IMAGE_PATH.is_file() else None
        )
        # A placa já possui título e coroa: não desenhar por cima.
        self._title_image = self._load_asset("ranking_title_board.png", (490, 150))
        self._title_fallback = Label(
            "Top Scores", title_font, (520, 70), color=Theme.CREAM,
            outline_color=Theme.CHOCOLATE_BROWN, outline_width=4,
        )
        self._mascot = self._load_asset("kitty_mascot.png", (183, 207))
        self._paw = self._load_asset("paw_icon.png", (42, 42))
        self._flowers = self._load_asset("flowers.png", (110, 70))
        self._sparkle = self._load_asset("sparkle.png", (45, 45))
        self._medals = [
            self._load_asset(f"medal_{color}.png", (52, 53))
            for color in ("gold", "silver", "bronze")
        ]
        # Painel com acabamento rosa e creme.
        self._outer = Panel(
            pygame.Rect(164, 124, 700, 319),
            background_color=(255, 206, 207), radius=38, opacity=255,
        )
        self._inner = Panel(
            pygame.Rect(174, 134, 680, 299),
            background_color=(255, 244, 223), border_color=(242, 173, 167),
            radius=30, border_width=3, opacity=255, shadow=False,
        )
        self._back_button = Button(
            "Back to Main Menu", pygame.Rect(344, 465, 360, 53),
            body_font, on_back, background_color=Theme.HONEY_GOLD,
        )
        self._back_button.set_focus(True)
        self._rows = []
        self._message = None
        self.set_scores([])

    def _load_asset(self, filename, bounds):
        path = self._asset_dir / filename
        if not path.is_file():
            return None
        image = self._asset_manager.load_image(path)
        width, height = image.get_size()
        scale = min(bounds[0] / width, bounds[1] / height)
        size = (max(1, round(width * scale)), max(1, round(height * scale)))
        return self._asset_manager.load_image(path, size)

    @staticmethod
    def _blit(surface, image, **position):
        if image is not None:
            surface.blit(image, image.get_rect(**position))

    def set_scores(self, scores, database_error=False):
        # A consulta permanece sob responsabilidade da classe Game.
        self._rows.clear()
        self._message = None
        if database_error or not scores:
            message = "Unable to load scores." if database_error else "No scores yet. Start your adventure!"
            self._message = Label(message, self._body_font, (514, 285))
            return
        for index, row in enumerate(scores[:5]):
            self._rows.append(LeaderboardRow(
                rank=index + 1, row=row, y=149 + index * 55,
                font=self._row_font, small_font=self._small_font,
                medal=self._medals[index] if index < 3 else None,
            ))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_m):
            self._on_back()
            return
        self._back_button.handle_event(event)

    def update(self, dt):
        pass

    def draw(self, surface):
        if self._background is not None:
            surface.blit(self._background, (0, 0))
        else:
            surface.fill(Theme.SAGE_GREEN)
        self._outer.draw(surface)
        self._inner.draw(surface)
        for row in self._rows:
            row.draw(surface)
        if self._message is not None:
            self._message.draw(surface)
        if self._title_image is not None:
            self._blit(surface, self._title_image, midtop=(514, 4))
        else:
            self._title_fallback.draw(surface)
        self._blit(surface, self._sparkle, center=(186, 155))
        self._blit(surface, self._sparkle, center=(846, 148))
        self._blit(surface, self._mascot, midbottom=(96, 495))
        self._blit(surface, self._flowers, bottomright=(955, 535))
        self._blit(surface, self._paw, center=(309, 491))
        self._blit(surface, self._paw, center=(739, 491))
        self._back_button.draw(surface)
