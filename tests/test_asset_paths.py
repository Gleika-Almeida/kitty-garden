"""Unit tests for asset path configuration."""

import unittest
from pathlib import Path

from game.settings import (
    BASE_DIR,
    ASSETS_DIR,
    PUBLIC_ASSETS_DIR,
    LOCAL_ASSETS_DIR,
    PUBLIC_IMAGES_DIR,
    LOCAL_IMAGES_DIR,
    BACKGROUNDS_DIR,
    CHARACTERS_DIR,
    COLLECTIBLES_DIR,
    OBSTACLES_DIR,
    TILESETS_DIR,
    UI_DIR,
    LOCAL_CHARACTERS_DIR,
    LOCAL_DECORATIONS_DIR,
    LOCAL_BACKGROUNDS_DIR,
    LOCAL_TILESETS_DIR,
    FONTS_DIR,
    AUDIO_DIR,
    MUSIC_DIR,
    SFX_DIR,
    LICENSES_DIR,
)

class TestAssetPaths(unittest.TestCase):
    """Tests asset directory configuration."""

    def test_base_directory_is_absolute(self) -> None:
        # Verifica se o caminho raiz é absoluto
        self.assertTrue(BASE_DIR.is_absolute())

    def test_base_directory_contains_main_file(self) -> None:
        # Verifica se a raiz corresponde ao projeto
        self.assertTrue(
            (BASE_DIR / "main.py").is_file()
        )

    def test_assets_directory_path(self) -> None:
        # Verifica o caminho principal dos assets
        self.assertEqual(
            ASSETS_DIR,
            BASE_DIR / "assets"
        )

    def test_public_assets_directory_path(self) -> None:
        # Verifica o caminho dos recursos públicos
        self.assertEqual(
            PUBLIC_ASSETS_DIR,
            ASSETS_DIR / "public"
        )

        self.assertEqual(
            PUBLIC_IMAGES_DIR,
            PUBLIC_ASSETS_DIR / "images"
        )

    def test_local_assets_directory_path(self) -> None:
        # Verifica o caminho dos recursos locais
        self.assertEqual(
            LOCAL_ASSETS_DIR,
            ASSETS_DIR / "local"
        )

        self.assertEqual(
            LOCAL_IMAGES_DIR,
            LOCAL_ASSETS_DIR / "images"
        )

    def test_public_and_local_paths_are_distinct(self) -> None:
        # Garante a separação entre os recursos
        self.assertNotEqual(
            PUBLIC_ASSETS_DIR.resolve(),
            LOCAL_ASSETS_DIR.resolve()
        )

        self.assertFalse(
            PUBLIC_ASSETS_DIR.resolve().is_relative_to(
                LOCAL_ASSETS_DIR.resolve()
            )
        )

        self.assertFalse(
            LOCAL_ASSETS_DIR.resolve().is_relative_to(
                PUBLIC_ASSETS_DIR.resolve()
            )
        )

    def test_character_directory_paths(self) -> None:
        # Verifica os caminhos dos personagens
        self.assertEqual(
            CHARACTERS_DIR,
            PUBLIC_IMAGES_DIR / "characters"
        )

        self.assertEqual(
            LOCAL_CHARACTERS_DIR,
            LOCAL_IMAGES_DIR / "characters"
        )

    def test_fonts_directory_path(self) -> None:
        # Verifica o caminho das fontes
        self.assertEqual(
            FONTS_DIR,
            PUBLIC_ASSETS_DIR / "fonts"
        )

    def test_audio_directory_paths(self) -> None:
        # Verifica o caminho principal de áudio
        self.assertEqual(
            AUDIO_DIR,
            PUBLIC_ASSETS_DIR / "audio"
        )

        # Verifica os caminhos de música e efeitos
        self.assertEqual(
            MUSIC_DIR,
            AUDIO_DIR / "music"
        )

        self.assertEqual(
            SFX_DIR,
            AUDIO_DIR / "sfx"
        )

    def test_licenses_directory_path(self) -> None:
        # Verifica o caminho das licenças
        self.assertEqual(
            LICENSES_DIR,
            PUBLIC_ASSETS_DIR / "licenses"
        )

    def test_paths_use_pathlib(self) -> None:
        # Reúne todos os caminhos configurados
        paths = [
            BASE_DIR,
            ASSETS_DIR,
            PUBLIC_ASSETS_DIR,
            LOCAL_ASSETS_DIR,
            PUBLIC_IMAGES_DIR,
            LOCAL_IMAGES_DIR,
            BACKGROUNDS_DIR,
            CHARACTERS_DIR,
            COLLECTIBLES_DIR,
            OBSTACLES_DIR,
            TILESETS_DIR,
            UI_DIR,
            LOCAL_CHARACTERS_DIR,
            LOCAL_DECORATIONS_DIR,
            LOCAL_BACKGROUNDS_DIR,
            LOCAL_TILESETS_DIR,
            FONTS_DIR,
            AUDIO_DIR,
            MUSIC_DIR,
            SFX_DIR,
            LICENSES_DIR,
        ]

        # Verifica o tipo e a natureza de cada caminho
        for path in paths:
            with self.subTest(path=path):
                self.assertIsInstance(path, Path)
                self.assertTrue(path.is_absolute())

if __name__ == "__main__":
    unittest.main()