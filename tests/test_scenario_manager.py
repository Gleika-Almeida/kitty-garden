"""Unit tests for the scenario configuration and progression."""

import unittest
from dataclasses import FrozenInstanceError

from game.scenarios.scenario import DEFAULT_SCENARIOS
from game.scenarios.scenario_manager import ScenarioManager
from game.settings import GROUND_Y, WINDOW_WIDTH


class TestScenarioManager(unittest.TestCase):
    """Validates scenario rotation without initializing Pygame."""

    def setUp(self) -> None:
        self.manager = ScenarioManager()

    def test_initial_scenario(self) -> None:
        self.assertEqual(self.manager.current.name, "Enchanted Garden")
        self.assertEqual(self.manager.current_index, 0)

    def test_advance_to_second_scenario(self) -> None:
        self.assertEqual(self.manager.advance().name, "Sweet Garden")
        self.assertEqual(self.manager.current_index, 1)

    def test_advance_to_third_scenario(self) -> None:
        self.manager.advance()
        self.assertEqual(self.manager.advance().name, "Starlight Kingdom")

    def test_rotation_wraps_to_first_scenario(self) -> None:
        for _ in DEFAULT_SCENARIOS:
            self.manager.advance()

        self.assertEqual(self.manager.current, DEFAULT_SCENARIOS[0])
        self.assertEqual(self.manager.current_index, 0)

    def test_empty_scenario_collection_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ScenarioManager(())

    def test_single_scenario_wraps_to_itself(self) -> None:
        manager = ScenarioManager((DEFAULT_SCENARIOS[0],))
        self.assertEqual(manager.advance(), DEFAULT_SCENARIOS[0])

    def test_scenarios_have_consistent_round_configuration(self) -> None:
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                self.assertEqual(len(scenario.butterfly_positions), 10)
                self.assertEqual(len(scenario.obstacle_positions), 2)
                self.assertEqual(scenario.background_path.name, "background.png")
                self.assertEqual(len(set(scenario.butterfly_positions)), 10)
                self.assertGreater(scenario.world_width, WINDOW_WIDTH)
                self.assertGreater(max(x for x, _ in scenario.butterfly_positions),
                                   2 * WINDOW_WIDTH)
                self.assertGreater(min(abs(x - obstacle)
                                       for x, _ in scenario.butterfly_positions
                                       for obstacle in scenario.obstacle_positions), 60)
                for x, y in scenario.butterfly_positions:
                    self.assertTrue(0 < x < scenario.world_width)
                    self.assertTrue(0 < y < GROUND_Y)
                for x in scenario.obstacle_positions:
                    self.assertTrue(0 < x < scenario.world_width)

    def test_scenario_configuration_is_immutable(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            self.manager.current.name = "Changed"

    def test_managers_have_independent_progression(self) -> None:
        other = ScenarioManager()
        self.manager.advance()
        self.assertEqual(other.current_index, 0)


if __name__ == "__main__":
    unittest.main()
