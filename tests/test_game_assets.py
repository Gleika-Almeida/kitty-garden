"""Tests the integration between Game and AssetManager."""

import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch, call
from game.game import Game
from game.asset_manager import AssetManager

from game.settings import (
    TITLE_FONT_SIZE,
    SUBTITLE_FONT_SIZE,
    BODY_FONT_SIZE,
    TITLE_FONT_PATH,
    BODY_FONT_PATH,
)


class TestGameAssets(unittest.TestCase):
    """Tests graphical resource management within Game."""

    def setUp(self) -> None:
        # Cria uma instância independente para cada teste
        self.game = Game()

    def test_game_creates_asset_manager(self) -> None:
        # Verifica o tipo do gerenciador
        self.assertIsInstance(
            self.game.asset_manager,
            AssetManager
        )

    def test_game_reuses_asset_manager_instance(self) -> None:
        # Verifica se a mesma instância é reutilizada
        first = self.game.asset_manager
        second = self.game.asset_manager

        self.assertIs(first, second)

    @patch("game.game.pygame.init")
    @patch("game.game.pygame.display.set_mode")
    @patch("game.game.pygame.display.set_caption")
    @patch("game.game.pygame.time.Clock")
    def test_initialize_loads_fonts_using_asset_manager(
            self,
            mock_clock,
            mock_caption,
            mock_display,
            mock_init
    ) -> None:

        # Simula a disponibilidade das fontes personalizadas
        with patch.object(
                self.game,
                "_get_font_path",
                side_effect=lambda path: path
        ):
            # Intercepta o carregamento das fontes
            with patch.object(
                    self.game.asset_manager,
                    "load_font"
            ) as mock_load_font:
                self.game._initialize()

                # Valida os caminhos e tamanhos das fontes
                self.assertEqual(
                    mock_load_font.call_args_list,
                    [
                        call(
                            TITLE_FONT_PATH,
                            TITLE_FONT_SIZE
                        ),
                        call(
                            BODY_FONT_PATH,
                            SUBTITLE_FONT_SIZE
                        ),
                        call(
                            BODY_FONT_PATH,
                            BODY_FONT_SIZE
                        )
                    ]
                )

    @patch("game.game.pygame.init")
    @patch("game.game.pygame.display.set_mode")
    @patch("game.game.pygame.display.set_caption")
    @patch("game.game.pygame.time.Clock")
    def test_initialize_assigns_loaded_fonts(
        self,
        mock_clock,
        mock_caption,
        mock_display,
        mock_init
    ) -> None:

        # Cria três fontes simuladas
        title_font = Mock()
        subtitle_font = Mock()
        body_font = Mock()

        with patch.object(
            self.game.asset_manager,
            "load_font",
            side_effect=[
                title_font,
                subtitle_font,
                body_font
            ]
        ):
            self.game._initialize()

        # Verifica a atribuição das fontes
        self.assertIs(
            self.game._title_font,
            title_font
        )

        self.assertIs(
            self.game._subtitle_font,
            subtitle_font
        )

        self.assertIs(
            self.game._body_font,
            body_font
        )

    @patch("game.game.pygame.quit")
    def test_quit_clears_asset_cache(
        self,
        mock_quit
    ) -> None:

        # Verifica se o encerramento limpa o cache
        with patch.object(
            self.game.asset_manager,
            "clear_cache"
        ) as mock_clear:

            self.game.quit()

            mock_clear.assert_called_once_with()

    @patch("game.game.pygame.quit")
    def test_cache_is_cleared_before_pygame_quit(
        self,
        mock_quit
    ) -> None:

        # Registra a ordem das operações
        operations = []

        mock_quit.side_effect = lambda: (
            operations.append("pygame_quit")
        )

        with patch.object(
            self.game.asset_manager,
            "clear_cache",
            side_effect=lambda: (
                operations.append("clear_cache")
            )
        ):
            self.game.quit()

        # Valida a sequência de encerramento
        self.assertEqual(
            operations,
            [
                "clear_cache",
                "pygame_quit"
            ]
        )

        self.assertEqual(
            operations,
            [
                "clear_cache",
                "pygame_quit"
            ]
        )

        # NOVO TESTE 01

    def test_existing_custom_font_path(self) -> None:
        # Cria um arquivo temporário
        with TemporaryDirectory() as directory:
            path = Path(directory) / "font.ttf"
            path.touch()

            result = self.game._get_font_path(path)

            self.assertEqual(result, path)

        # NOVO TESTE 02

    def test_missing_custom_font_uses_default(self) -> None:
        # Simula uma fonte inexistente
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing.ttf"

            result = self.game._get_font_path(path)

            self.assertIsNone(result)

    if __name__ == "__main__":
        unittest.main()

    def _get_font_path(self, path: Path) -> Path | None:
        """Returns an available custom font path."""

        # Utiliza a fonte personalizada quando disponível
        if path.is_file():
            return path

        # Utiliza a fonte padrão quando o arquivo não existe
        return None

if __name__ == "__main__":
    unittest.main()