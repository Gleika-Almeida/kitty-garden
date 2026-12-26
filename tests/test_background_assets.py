"""Integration tests with the original garden backgrounds when installed."""

import unittest

import pygame

from game.background import Background
from game.scenarios.scenario import DEFAULT_SCENARIOS
from game.settings import GROUND_Y, WINDOW_SIZE


HAS_BACKGROUNDS = all(
    spec.path.is_file()
    for scenario in DEFAULT_SCENARIOS
    for spec in scenario.layers
)


class ImageLoader:
    """Loads real PNGs without opening a display for the tests."""

    def load_image(self, path, size=None):
        image = pygame.image.load(str(path))
        return pygame.transform.smoothscale(image, size) if size else image


@unittest.skipUnless(HAS_BACKGROUNDS, "Original garden backgrounds not installed")
class TestOriginalBackgrounds(unittest.TestCase):
    def test_all_three_gardens_render_with_parallax_at_camera_positions(self):
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                background = Background(
                    ImageLoader(), scenario.background_path, scenario.layers
                )
                self.assertTrue(background.parallax_enabled)
                self.assertEqual(len(background._layers), len(scenario.layers))
                surface = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
                background.draw(surface)
                initial = pygame.image.tobytes(surface, "RGBA")
                for offset in (480, 960, 1919, 1920, 0):
                    background.update(0.5, offset)
                    background.draw(surface)
                    # O céu opaco cobre a janela, inclusive nas emendas.
                    self.assertEqual(
                        pygame.mask.from_surface(surface, 254).count(),
                        WINDOW_SIZE[0] * WINDOW_SIZE[1]
                    )
                    if offset:
                        self.assertNotEqual(
                            pygame.image.tobytes(surface, "RGBA"), initial
                        )

    def test_original_ground_layers_are_opaque_at_bottom_and_aligned(self):
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                background = Background(
                    ImageLoader(), scenario.background_path, scenario.layers
                )
                ground = background._layers[-1]._image
                width, height = WINDOW_SIZE
                for x in range(0, width, 20):
                    self.assertEqual(ground.get_at((x, height - 1)).a, 255)
                # Compara a linha mediana (os contornos naturais variam).
                tops = [
                    next(y for y in range(height) if ground.get_at((x, y)).a >= 192)
                    for x in range(0, width, 8)
                ]
                tops.sort()
                self.assertLessEqual(abs(tops[len(tops) // 2] - GROUND_Y), 2)


if __name__ == "__main__":
    unittest.main()
