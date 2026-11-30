"""Unit tests for asset management."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch, call

from game.asset_manager import AssetManager
from game.settings import ASSETS_DIR


class TestAssetManager(unittest.TestCase):
    """Tests resource loading and caching."""

    def setUp(self) -> None:

        # Cria uma instância independente
        self.manager = AssetManager()

        # Cria um diretório temporário
        self.temp_dir = TemporaryDirectory()

        # Garante a remoção dos arquivos temporários
        self.addCleanup(self.temp_dir.cleanup)

        self.directory = Path(self.temp_dir.name)

        # Cria arquivos fictícios para os testes
        self.image_path = self.directory / "kitty.png"
        self.font_path = self.directory / "font.ttf"

        self.image_path.touch()
        self.font_path.touch()

    def test_initial_cache_is_empty(self) -> None:

        # Verifica o estado inicial
        self.assertEqual(
            self.manager.image_count(), 0
        )

        self.assertEqual(
            self.manager.font_count(), 0
        )

    def test_resolve_relative_path(self) -> None:

        # Simula um caminho relativo
        relative_path = Path(
            "public/images/characters/kitty.png"
        )

        result = self.manager._resolve_path(
            relative_path
        )

        self.assertEqual(
            result,
            (ASSETS_DIR / relative_path).resolve()
        )

    def test_resolve_absolute_path(self) -> None:

        # Verifica um caminho absoluto
        result = self.manager._resolve_path(
            self.image_path
        )

        self.assertEqual(
            result,
            self.image_path.resolve()
        )

    @patch("game.asset_manager.pygame.image.load")
    def test_load_image(self, mock_load) -> None:

        # Simula o carregamento da imagem
        surface = Mock()

        mock_load.return_value.convert_alpha.return_value = (
            surface
        )

        result = self.manager.load_image(
            self.image_path
        )

        self.assertIs(result, surface)

        mock_load.assert_called_once_with(
            str(self.image_path.resolve())
        )

        self.assertEqual(
            self.manager.image_count(), 1
        )

    @patch("game.asset_manager.pygame.image.load")
    def test_image_cache_reuses_resource(
        self,
        mock_load
    ) -> None:

        # Solicita duas vezes a mesma imagem
        first = self.manager.load_image(
            self.image_path
        )

        second = self.manager.load_image(
            self.image_path
        )

        # Verifica se o objeto foi compartilhado
        self.assertIs(first, second)

        mock_load.assert_called_once()

        self.assertEqual(
            self.manager.image_count(), 1
        )

    @patch("game.asset_manager.pygame.transform.smoothscale")
    @patch("game.asset_manager.pygame.image.load")
    def test_load_image_with_scaling(
        self,
        mock_load,
        mock_scale
    ) -> None:

        # Configura o retorno da imagem original
        original = Mock()
        resized = Mock()

        mock_load.return_value.convert_alpha.return_value = (
            original
        )

        mock_scale.return_value = resized

        # Solicita o redimensionamento
        result = self.manager.load_image(
            self.image_path,
            (96, 96)
        )

        mock_scale.assert_called_once_with(
            original,
            (96, 96)
        )

        self.assertIs(result, resized)

    @patch("game.asset_manager.pygame.transform.smoothscale")
    @patch("game.asset_manager.pygame.image.load")
    def test_different_image_sizes_use_distinct_cache(
        self,
        mock_load,
        mock_scale
    ) -> None:

        # Simula duas imagens redimensionadas
        mock_scale.side_effect = [
            Mock(),
            Mock()
        ]

        first = self.manager.load_image(
            self.image_path,
            (96, 96)
        )

        second = self.manager.load_image(
            self.image_path,
            (48, 48)
        )

        self.assertIsNot(first, second)

        self.assertEqual(
            self.manager.image_count(), 2
        )

        self.assertEqual(
            mock_scale.call_count, 2
        )

    @patch("game.asset_manager.pygame.image.load")
    def test_missing_image_raises_error(
        self,
        mock_load
    ) -> None:

        # Define um arquivo inexistente
        missing_path = self.directory / "missing.png"

        with self.assertRaises(FileNotFoundError):

            self.manager.load_image(
                missing_path
            )

        mock_load.assert_not_called()

        self.assertEqual(
            self.manager.image_count(), 0
        )

    def test_invalid_image_dimensions(self) -> None:

        # Verifica diferentes dimensões inválidas
        invalid_sizes = [
            (0, 96),
            (96, 0),
            (-10, 96),
            (96, -10)
        ]

        for size in invalid_sizes:

            with self.subTest(size=size):

                with self.assertRaises(ValueError):

                    self.manager.load_image(
                        self.image_path,
                        size
                    )

    @patch("game.asset_manager.pygame.font.Font")
    def test_load_default_font(
        self,
        mock_font
    ) -> None:

        # Carrega a fonte padrão do Pygame
        result = self.manager.load_font(
            None,
            24
        )

        mock_font.assert_called_once_with(
            None,
            24
        )

        self.assertIs(
            result,
            mock_font.return_value
        )

    @patch("game.asset_manager.pygame.font.Font")
    def test_load_custom_font(
        self,
        mock_font
    ) -> None:

        # Carrega uma fonte personalizada
        result = self.manager.load_font(
            self.font_path,
            32
        )

        mock_font.assert_called_once_with(
            str(self.font_path.resolve()),
            32
        )

        self.assertIs(
            result,
            mock_font.return_value
        )

    @patch("game.asset_manager.pygame.font.Font")
    def test_font_cache_reuses_resource(
        self,
        mock_font
    ) -> None:

        first = self.manager.load_font(
            None,
            24
        )

        second = self.manager.load_font(
            None,
            24
        )

        self.assertIs(first, second)

        mock_font.assert_called_once()

        self.assertEqual(
            self.manager.font_count(), 1
        )

    @patch("game.asset_manager.pygame.font.Font")
    def test_different_font_sizes_use_distinct_cache(
        self,
        mock_font
    ) -> None:

        mock_font.side_effect = [
            Mock(),
            Mock()
        ]

        first = self.manager.load_font(
            None,
            24
        )

        second = self.manager.load_font(
            None,
            32
        )

        self.assertIsNot(first, second)

        self.assertEqual(
            mock_font.call_args_list,
            [
                call(None, 24),
                call(None, 32)
            ]
        )

        self.assertEqual(
            self.manager.font_count(), 2
        )

    def test_invalid_font_size(self) -> None:

        # Verifica tamanhos inválidos
        for size in [0, -10]:

            with self.subTest(size=size):

                with self.assertRaises(ValueError):

                    self.manager.load_font(
                        None,
                        size
                    )

    @patch("game.asset_manager.pygame.font.Font")
    def test_missing_font_raises_error(
        self,
        mock_font
    ) -> None:

        missing_path = self.directory / "missing.ttf"

        with self.assertRaises(FileNotFoundError):

            self.manager.load_font(
                missing_path,
                24
            )

        mock_font.assert_not_called()

    @patch("game.asset_manager.pygame.font.Font")
    @patch("game.asset_manager.pygame.image.load")
    def test_clear_cache(
        self,
        mock_load,
        mock_font
    ) -> None:

        # Preenche os dois caches
        self.manager.load_image(
            self.image_path
        )

        self.manager.load_font(
            None,
            24
        )

        # Confirma o estado anterior
        self.assertEqual(
            self.manager.image_count(), 1
        )

        self.assertEqual(
            self.manager.font_count(), 1
        )

        # Limpa os recursos
        self.manager.clear_cache()

        self.assertEqual(
            self.manager.image_count(), 0
        )

        self.assertEqual(
            self.manager.font_count(), 0
        )


if __name__ == "__main__":
    unittest.main()