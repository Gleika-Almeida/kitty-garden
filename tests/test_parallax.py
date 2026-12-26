"""Unit tests for parallax rendering and its static fallback."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, call, patch

from game.background import Background
from game.parallax import ParallaxLayer
from game.scenarios.scenario import DEFAULT_SCENARIOS, LayerSpec
from game.settings import WINDOW_SIZE, WINDOW_WIDTH


class TestParallaxLayer(unittest.TestCase):
    """Tests movement without opening a Pygame window."""

    def setUp(self) -> None:
        self.image = Mock()
        self.image.get_size.return_value = WINDOW_SIZE

    def create_layer(self, **kwargs) -> ParallaxLayer:
        spec = LayerSpec(Path("layer.png"), **kwargs)
        with patch("game.parallax.pygame.transform.smoothscale"):
            return ParallaxLayer(self.image, spec, WINDOW_SIZE)

    def test_static_layer_stays_at_origin(self) -> None:
        layer = self.create_layer()
        self.assertEqual(layer.offset_at(-1.0, 0), 0)
        self.assertEqual(layer.offset_at(1.0, 100), 0)

    def test_layer_moves_against_player(self) -> None:
        layer = self.create_layer(player_shift=10)
        self.assertGreater(layer.offset_at(-1.0, 0), layer.offset_at(1.0, 0))

    def test_offset_is_clamped_to_image_bounds(self) -> None:
        layer = self.create_layer(player_shift=10, drift_amplitude=5)
        for x in (-100, -1, 0, 1, 100):
            for time in (0, 4, 8, 12):
                with self.subTest(x=x, time=time):
                    self.assertTrue(-30 <= layer.offset_at(x, time) <= 0)

    def test_ambient_motion_changes_over_time(self) -> None:
        layer = self.create_layer(drift_amplitude=12, drift_period=16)
        self.assertNotEqual(layer.offset_at(0, 0), layer.offset_at(0, 4))

    def test_overscan_resizes_only_at_creation(self) -> None:
        spec = LayerSpec(Path("layer.png"), player_shift=10, drift_amplitude=5)
        with patch("game.parallax.pygame.transform.smoothscale") as scale:
            layer = ParallaxLayer(self.image, spec, WINDOW_SIZE)
            surface = Mock()

            layer.draw(surface, 0, 0)
            layer.draw(surface, 1, 1)

            scale.assert_called_once_with(
                self.image, (WINDOW_SIZE[0] + 30, WINDOW_SIZE[1])
            )
            self.assertEqual(surface.blit.call_count, 2)


class TestParallaxBackground(unittest.TestCase):
    """Validates layer ordering and background fallback."""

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
        self.specs = (LayerSpec(self.sky), LayerSpec(self.ground))
        self.assets = Mock()
        self.assets.load_image.return_value.get_size.return_value = WINDOW_SIZE

    def test_all_layers_are_loaded_in_order(self) -> None:
        with patch("game.background.ParallaxLayer") as layer:
            background = Background(self.assets, self.composite, self.specs)

        self.assertTrue(background.parallax_enabled)
        self.assertEqual(
            self.assets.load_image.call_args_list,
            [call(self.sky), call(self.ground)]
        )
        self.assertEqual([c.args[1] for c in layer.call_args_list], list(self.specs))

    def test_missing_layer_uses_composite(self) -> None:
        self.ground.unlink()

        background = Background(self.assets, self.composite, self.specs)

        self.assertFalse(background.parallax_enabled)
        self.assets.load_image.assert_called_once_with(self.composite, WINDOW_SIZE)

    def test_different_aspect_ratios_use_composite(self) -> None:
        sky = Mock()
        sky.get_size.return_value = (960, 540)
        ground = Mock()
        ground.get_size.return_value = (960, 100)
        self.assets.load_image.side_effect = [sky, ground, Mock()]

        background = Background(self.assets, self.composite, self.specs)

        self.assertFalse(background.parallax_enabled)
        self.assets.load_image.assert_called_with(self.composite, WINDOW_SIZE)

    def test_update_normalizes_position_and_accumulates_time(self) -> None:
        with patch("game.background.ParallaxLayer") as layer:
            background = Background(self.assets, self.composite, self.specs)

        background.update(0.2, WINDOW_WIDTH)
        background.update(0.1, WINDOW_WIDTH)
        background.draw(Mock())

        self.assertEqual(layer.return_value.draw.call_count, 2)
        args = layer.return_value.draw.call_args.args
        self.assertEqual(args[1], 1.0)
        self.assertAlmostEqual(args[2], 0.3)

    def test_scenario_layer_counts_and_static_terrain(self) -> None:
        self.assertEqual([len(s.layers) for s in DEFAULT_SCENARIOS], [7, 6, 9])
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                terrain = [
                    spec for spec in scenario.layers
                    if "ground" in spec.path.name.lower()
                    or "path" in spec.path.name.lower()
                ]
                self.assertEqual(len(terrain), 1)
                self.assertEqual(terrain[0].player_shift, 0)
                self.assertEqual(terrain[0].drift_amplitude, 0)


if __name__ == "__main__":
    unittest.main()
