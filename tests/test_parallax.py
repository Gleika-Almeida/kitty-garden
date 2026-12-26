"""Unit tests for camera-driven parallax and its scrolling fallback."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

import pygame

from game.background import Background
from game.parallax import ParallaxLayer
from game.scenarios.scenario import DEFAULT_SCENARIOS, LayerSpec
from game.settings import WINDOW_SIZE, WINDOW_WIDTH


class TestParallaxLayer(unittest.TestCase):
    """Tests drawing to real off-screen surfaces."""

    def setUp(self) -> None:
        self.image = pygame.Surface((8, 4))
        for x in range(8):
            self.image.fill((20 + x * 25, 100, 150), (x, 0, 1, 4))

    def create_layer(self, **kwargs) -> ParallaxLayer:
        spec = LayerSpec(Path("layer.png"), **kwargs)
        return ParallaxLayer(self.image, spec, self.image.get_size())

    def test_static_layer_stays_at_origin(self) -> None:
        layer = self.create_layer()
        self.assertEqual(layer.scroll_at(0, 0), 0)
        self.assertEqual(layer.scroll_at(1920, 100), 0)

    def test_near_layers_move_faster_than_distant_layers(self) -> None:
        near = self.create_layer(scroll_factor=1.0)
        far = self.create_layer(scroll_factor=0.25)
        self.assertEqual(near.scroll_at(400, 0), 400)
        self.assertEqual(far.scroll_at(400, 0), 100)

    def test_camera_can_move_in_both_directions(self) -> None:
        layer = self.create_layer(scroll_factor=0.5)
        self.assertEqual(layer.scroll_at(1200, 0), 600)
        self.assertEqual(layer.scroll_at(100, 0), 50)

    def test_ambient_motion_changes_over_time(self) -> None:
        layer = self.create_layer(drift_amplitude=12, drift_period=16)
        self.assertEqual(layer.scroll_at(0, 4), 12)
        self.assertEqual(layer.scroll_at(0, 12), -12)

    def test_tiling_leaves_no_gaps_in_either_direction(self) -> None:
        layer = self.create_layer(scroll_factor=1.0)
        surface = pygame.Surface(self.image.get_size())
        for offset in (-17, -8, -1, 0, 1, 7, 8, 9, 1000):
            with self.subTest(offset=offset):
                surface.fill((0, 0, 0))
                layer.draw(surface, offset, 0)
                for x in range(surface.get_width()):
                    self.assertNotEqual(surface.get_at((x, 0))[:3], (0, 0, 0))

    def test_mirrored_tiles_have_matching_edge_pixels(self) -> None:
        layer = self.create_layer(scroll_factor=1.0)
        surface = pygame.Surface(self.image.get_size())
        layer.draw(surface, 4, 0)
        self.assertEqual(surface.get_at((3, 0)), surface.get_at((4, 0)))

    def test_transformations_only_occur_at_creation(self) -> None:
        spec = LayerSpec(Path("layer.png"), scroll_factor=0.5)
        with patch("game.parallax.pygame.transform.smoothscale",
                   wraps=pygame.transform.smoothscale) as scale, \
             patch("game.parallax.pygame.transform.flip",
                   wraps=pygame.transform.flip) as flip:
            layer = ParallaxLayer(self.image, spec, (16, 8))
            surface = pygame.Surface((16, 8))
            layer.draw(surface, 100, 0)
            layer.draw(surface, 200, 1)

            scale.assert_called_once_with(self.image, (16, 8))
            flip.assert_called_once()

    def test_invalid_layer_configuration(self) -> None:
        with self.assertRaises(ValueError):
            self.create_layer(scroll_factor=1.1)
        with self.assertRaises(ValueError):
            self.create_layer(drift_period=0)


class TestParallaxBackground(unittest.TestCase):
    """Validates layer ordering and scrolling fallback."""

    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.composite = self.root / "background.png"
        self.composite.touch()
        self.sky = self.root / "sky.png"
        self.sky.touch()
        self.ground = self.root / "ground.png"
        self.ground.touch()
        self.specs = (LayerSpec(self.sky), LayerSpec(self.ground, 1.0))
        self.assets = Mock()
        self.assets.load_image.return_value = pygame.Surface(WINDOW_SIZE)

    def test_all_layers_are_loaded_in_order(self) -> None:
        with patch("game.background.ParallaxLayer") as layer:
            background = Background(self.assets, self.composite, self.specs)

        self.assertTrue(background.parallax_enabled)
        self.assertEqual(
            self.assets.load_image.call_args_list,
            [call(self.sky), call(self.ground)]
        )
        self.assertEqual([c.args[1] for c in layer.call_args_list], list(self.specs))

    def test_missing_layer_uses_scrolling_composite(self) -> None:
        self.ground.unlink()
        background = Background(self.assets, self.composite, self.specs)

        self.assertFalse(background.parallax_enabled)
        self.assets.load_image.assert_called_once_with(self.composite, WINDOW_SIZE)
        self.assertEqual(background._fallback_layer.scroll_at(500, 0), 500)

    def test_different_aspect_ratios_use_composite(self) -> None:
        self.assets.load_image.side_effect = [
            pygame.Surface((960, 540)),
            pygame.Surface((960, 100)),
            pygame.Surface(WINDOW_SIZE)
        ]
        background = Background(self.assets, self.composite, self.specs)

        self.assertFalse(background.parallax_enabled)
        self.assets.load_image.assert_called_with(self.composite, WINDOW_SIZE)

    def test_update_passes_camera_pixels_and_accumulates_time(self) -> None:
        with patch("game.background.ParallaxLayer") as layer:
            background = Background(self.assets, self.composite, self.specs)

        background.update(0.2, WINDOW_WIDTH)
        background.update(0.1, WINDOW_WIDTH)
        background.draw(Mock())

        self.assertEqual(layer.return_value.draw.call_count, 2)
        args = layer.return_value.draw.call_args.args
        self.assertEqual(args[1], WINDOW_WIDTH)
        self.assertAlmostEqual(args[2], 0.3)

    def test_scenario_layer_counts_and_world_aligned_terrain(self) -> None:
        self.assertEqual([len(s.layers) for s in DEFAULT_SCENARIOS], [7, 6, 9])
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                terrain = [
                    spec for spec in scenario.layers
                    if "ground" in spec.path.name.lower()
                    or "path" in spec.path.name.lower()
                ]
                self.assertEqual(len(terrain), 1)
                self.assertEqual(terrain[0].scroll_factor, 1.0)
                self.assertEqual(terrain[0].drift_amplitude, 0)
                self.assertEqual(scenario.layers[0].scroll_factor, 0.0)


if __name__ == "__main__":
    unittest.main()
