"""Regression tests for difficulty progression and forgiving gameplay."""

import unittest
from collections import defaultdict
from dataclasses import FrozenInstanceError
from unittest.mock import Mock, patch

import pygame

from game.entities.collectible import Collectible
from game.entities.player import Player
from game.level import Level
from game.scenarios.round_rules import RoundRules
from game.scenarios.scenario import DEFAULT_SCENARIOS
from game.settings import GROUND_Y, PLAYER_HEIGHT, PLAYER_SPEED, PLAYER_WIDTH


class TestRoundRules(unittest.TestCase):
    def test_default_rules_keep_original_behavior(self):
        rules = RoundRules()
        self.assertEqual(rules.time_limit, 60.0)
        self.assertEqual(rules.capture_margin, 0)
        self.assertEqual(rules.butterfly_amplitude, 6.0)
        self.assertEqual(rules.butterfly_speed, 3.5)
        self.assertEqual(rules.damage_cooldown, 2.0)

    def test_rules_are_immutable(self):
        with self.assertRaises(FrozenInstanceError):
            RoundRules().time_limit = 1

    def test_invalid_rules_are_rejected(self):
        invalid = (
            dict(time_limit=0), dict(time_limit=float("nan")),
            dict(capture_margin=-1), dict(capture_margin=1.5),
            dict(butterfly_amplitude=-1), dict(butterfly_speed=-1),
            dict(damage_cooldown=-1),
        )
        for values in invalid:
            with self.subTest(values=values), self.assertRaises(ValueError):
                RoundRules(**values)

    def test_difficulty_progresses_without_adding_obstacles(self):
        rules = [s.rules for s in DEFAULT_SCENARIOS]
        self.assertEqual([r.time_limit for r in rules], [70, 60, 50])
        self.assertEqual([r.capture_margin for r in rules], [10, 7, 4])
        self.assertEqual([r.butterfly_amplitude for r in rules], [4, 6, 10])
        heights = [
            sum(y <= GROUND_Y - 115 for _, y in s.butterfly_positions)
            for s in DEFAULT_SCENARIOS
        ]
        self.assertEqual(heights, [3, 5, 6])
        for scenario in DEFAULT_SCENARIOS:
            self.assertEqual(len(scenario.butterfly_positions), 10)
            self.assertEqual(len(scenario.obstacle_positions), 2)


class TestMovementBalance(unittest.TestCase):
    def test_jump_is_higher_and_player_speed_is_consistent(self):
        player = Player()
        start = player.position
        player.set_movement(False, True, True)
        player.update(1 / 60)
        self.assertAlmostEqual(player.position.x - start.x, PLAYER_SPEED / 60)
        min_y = player.position.y
        for _ in range(59):
            player.update(1 / 60)
            min_y = min(min_y, player.position.y)
        self.assertGreaterEqual(start.y - min_y, 110)
        self.assertTrue(player.on_ground)
        self.assertEqual(player.rect.bottom, GROUND_Y)

    def test_butterfly_motion_uses_configured_amplitude_and_speed(self):
        with patch.object(Collectible, "_load_sprite", return_value=None):
            butterfly = Collectible(0, 200, float_amplitude=10, float_speed=2)
        # Em t=pi/4, seno(2*t) = 1.
        from math import pi
        butterfly.update(pi / 4)
        self.assertAlmostEqual(butterfly.position.y, 210)
        butterfly.update(pi / 2)
        self.assertAlmostEqual(butterfly.position.y, 190)


class TestBalancedLevel(unittest.TestCase):
    def setUp(self):
        for target in (
            "game.level.Background", "game.level.HUD",
            "game.entities.player.Player._load_animations",
            "game.entities.collectible.Collectible._load_sprite",
            "game.entities.obstacle.Obstacle._load_image",
        ):
            patcher = (
                patch(target, return_value=None) if "_load_" in target
                else patch(target)
            )
            patcher.start()
            self.addCleanup(patcher.stop)
        self.keys = defaultdict(bool)
        key_patcher = patch("game.level.pygame.key.get_pressed",
                            return_value=self.keys)
        key_patcher.start()
        self.addCleanup(key_patcher.stop)

    def create_level(self, index=0):
        return Level(Mock(), audio_manager=Mock(), scenario=DEFAULT_SCENARIOS[index])

    def move_to(self, level, x):
        level.player._position.update(x, GROUND_Y - PLAYER_HEIGHT)
        level.player._sync_rect()

    def test_round_uses_scenario_time_movement_and_lives(self):
        for index, scenario in enumerate(DEFAULT_SCENARIOS):
            with self.subTest(scenario=scenario.name):
                level = self.create_level(index)
                self.assertEqual(level.lives, 3)
                self.assertEqual(level.time_remaining, scenario.rules.time_limit)
                for butterfly in level._collectibles:
                    self.assertEqual(butterfly._float_amplitude,
                                     scenario.rules.butterfly_amplitude)
                    self.assertEqual(butterfly._float_speed,
                                     scenario.rules.butterfly_speed)
                level.update(1)
                self.assertAlmostEqual(level.time_remaining, scenario.rules.time_limit - 1)

    def test_capture_margin_is_forgiving_and_does_not_change_hitbox(self):
        level = self.create_level()
        butterfly = level._collectibles[0]
        butterfly._phase = 0
        self.move_to(level, butterfly.rect.left - PLAYER_WIDTH - 5)
        hitbox = level.player.rect.copy()
        self.assertFalse(hitbox.colliderect(butterfly.rect))
        level.update(0)
        self.assertTrue(butterfly.collected)
        self.assertEqual(level.player.rect, hitbox)
        self.assertEqual(level.score, 10)
        self.assertEqual(level.seeds, 1)
        level.update(0)
        self.assertEqual(level.score, 10)
        level._audio_manager.play_sound.assert_called_once_with("collect")

    def test_capture_margin_does_not_expand_obstacle_collision(self):
        level = self.create_level()
        obstacle = level._obstacles[0]
        self.move_to(level, obstacle.rect.left - PLAYER_WIDTH - 5)
        level.update(0)
        self.assertEqual(level.lives, 3)

    def test_continuous_bush_contact_only_costs_one_life(self):
        level = self.create_level()
        self.move_to(level, level._obstacles[0].rect.left)
        level.update(0)
        self.assertEqual(level.lives, 2)
        level.update(level.scenario.rules.damage_cooldown + 1)
        self.assertEqual(level.lives, 2)
        level._audio_manager.play_sound.assert_called_once_with("damage")

    def test_new_contact_after_cooldown_can_cause_damage(self):
        level = self.create_level()
        x = level._obstacles[0].rect.left
        self.move_to(level, x)
        level.update(0)
        self.move_to(level, x - 150)
        level.update(level.scenario.rules.damage_cooldown + 0.1)
        self.move_to(level, x)
        level.update(0)
        self.assertEqual(level.lives, 1)

    def test_contact_during_protection_stays_safe_until_leaving(self):
        level = self.create_level()
        x = level._obstacles[0].rect.left
        self.move_to(level, x)
        level.update(0)
        self.move_to(level, x - 150)
        level.update(0.1)
        self.move_to(level, x)
        level.update(0.1)
        level.update(level.scenario.rules.damage_cooldown + 1)
        self.assertEqual(level.lives, 2)

    def test_timeout_still_ends_round_and_score_does_not_change(self):
        level = self.create_level(2)
        level.time_remaining = 0.01
        level.update(0.02)
        self.assertTrue(level.defeat)
        self.assertEqual(level.time_remaining, 0)
        level.update(1)
        self.assertEqual(level.score, 0)

    def test_all_scenarios_are_reachable_with_regular_keyboard_controls(self):
        # Simula entradas normais; não teletransporta o personagem.
        for fps in (60, 30):
            for index, scenario in enumerate(DEFAULT_SCENARIOS):
                with self.subTest(scenario=scenario.name, fps=fps):
                    level = self.create_level(index)
                    self.keys.clear()
                    for _ in range(int(scenario.rules.time_limit * fps) + 1):
                        target = next(
                            (b for b in level._collectibles if not b.collected),
                            None
                        )
                        if target is None or level.defeat:
                            break
                        distance = target.rect.centerx - level.player.rect.centerx
                        self.keys[pygame.K_RIGHT] = distance > 12
                        self.keys[pygame.K_LEFT] = distance < -12
                        obstacle_ahead = distance > 0 and any(
                            20 < (o.rect.centerx - level.player.rect.centerx) < 105
                            for o in level._obstacles
                        )
                        high_target = (
                            target.rect.centery < GROUND_Y - 72
                            and abs(distance) < 100
                        )
                        self.keys[pygame.K_SPACE] = level.player.on_ground and (
                            high_target or obstacle_ahead
                        )
                        level.update(1 / fps)
                    self.assertTrue(level.victory)
                    self.assertFalse(level.defeat)
                    self.assertEqual(level.seeds, 10)
                    self.assertEqual(level.score, 100)
                    self.assertGreater(level.lives, 0)
                    self.assertGreater(level.time_remaining, 0)


if __name__ == "__main__":
    unittest.main()
