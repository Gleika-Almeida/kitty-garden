"""Tests for camera tracking, world coordinates and side-scrolling gameplay."""

import unittest
from collections import defaultdict
from unittest.mock import Mock, patch

import pygame

from game.camera import Camera
from game.entities.collectible import Collectible
from game.entities.obstacle import Obstacle
from game.entities.player import Player
from game.level import Level
from game.particles import Particle, ParticleSystem
from game.scenarios.scenario import DEFAULT_SCENARIOS
from game.settings import (
    GROUND_Y, PLAYER_WIDTH, WINDOW_WIDTH, WINDOW_SIZE, WORLD_WIDTH
)


class TestCamera(unittest.TestCase):
    def setUp(self) -> None:
        self.camera = Camera(3000, 1000, 0.25, 0.5)

    def test_starts_at_origin(self) -> None:
        self.assertEqual(self.camera.x, 0)

    def test_target_within_dead_zone_does_not_move_camera(self) -> None:
        self.camera.follow(400)
        self.assertEqual(self.camera.x, 0)
        self.camera.follow(1000)
        self.camera.follow(950)
        self.assertEqual(self.camera.x, 500)

    def test_follows_to_right_and_left(self) -> None:
        self.camera.follow(1000)
        self.assertEqual(self.camera.x, 500)
        self.camera.follow(600)
        self.assertEqual(self.camera.x, 350)

    def test_clamps_both_world_edges(self) -> None:
        self.camera.follow(5000)
        self.assertEqual(self.camera.x, 2000)
        self.camera.follow(-100)
        self.assertEqual(self.camera.x, 0)

    def test_equal_world_and_viewport_width_remains_static(self) -> None:
        camera = Camera(1000, 1000)
        camera.follow(950)
        self.assertEqual(camera.x, 0)

    def test_converts_world_position_to_screen(self) -> None:
        self.camera.follow(1000)
        self.assertEqual(self.camera.world_to_screen_x(1200), 700)

    def test_invalid_configuration(self) -> None:
        for args in [(500, 1000), (1000, 0), (1000, 500, 0.8, 0.2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Camera(*args)


class TestWorldRendering(unittest.TestCase):
    def test_player_can_walk_beyond_first_screen_and_clamps_at_world_end(self) -> None:
        player = Player(world_width=WORLD_WIDTH)
        player.set_movement(False, True, False)
        for _ in range(1000):
            player.update(1 / 60)
        self.assertEqual(player.rect.right, WORLD_WIDTH)
        player.set_movement(True, False, False)
        for _ in range(1000):
            player.update(1 / 60)
        self.assertEqual(player.rect.left, 0)

    def test_draw_offsets_player_without_changing_hitbox(self) -> None:
        player = Player(world_width=WORLD_WIDTH)
        player.set_movement(False, True, False)
        for _ in range(240):
            player.update(1 / 60)
        original = player.rect.copy()
        self.assertGreater(original.x, WINDOW_WIDTH)
        surface = pygame.Surface(WINDOW_SIZE)
        player.draw(surface, original.x - 100)
        self.assertNotEqual(surface.get_at((100 + PLAYER_WIDTH // 2, original.centery))[:3],
                            (0, 0, 0))
        self.assertEqual(player.rect, original)

    def test_draw_offsets_butterfly_and_obstacle_without_moving_hitboxes(self) -> None:
        surface = pygame.Surface(WINDOW_SIZE)
        with patch.object(Collectible, "_load_sprite", return_value=None), \
             patch.object(Obstacle, "_load_image", return_value=None):
            butterfly = Collectible(1300, GROUND_Y - 100)
            obstacle = Obstacle(1600)

        for entity in (butterfly, obstacle):
            with self.subTest(entity=type(entity).__name__):
                original = entity.rect.copy()
                entity.draw(surface, 1200)
                center = original.move(-1200, 0).center
                self.assertNotEqual(surface.get_at(center)[:3], (0, 0, 0))
                self.assertEqual(entity.rect, original)

    def test_particles_scroll_with_world(self) -> None:
        particles = ParticleSystem()
        particle = Particle(1300, 100, 0, 0, 1, (255, 100, 150), 5)
        particles._add(particle)
        surface = pygame.Surface(WINDOW_SIZE)
        particles.draw(surface, 1200)
        self.assertEqual(surface.get_at((100, 100))[:3], particle.color)
        self.assertEqual(particle.x, 1300)


class TestScrollingLevel(unittest.TestCase):
    def setUp(self) -> None:
        for target in (
            "game.level.Background", "game.level.HUD",
            "game.entities.player.Player._load_animations",
            "game.entities.collectible.Collectible._load_sprite",
            "game.entities.obstacle.Obstacle._load_image",
        ):
            patcher = patch(target, return_value=None) if "_load_" in target else patch(target)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_each_scenario_scrolls_and_preserves_collection_and_hud(self) -> None:
        for scenario in DEFAULT_SCENARIOS:
            with self.subTest(scenario=scenario.name):
                level = Level(Mock(), scenario=scenario)
                self.assertEqual(level._camera.x, 0)
                target = level._collectibles[-1]
                level.player._position.update(target.position)
                level.player._sync_rect()
                with patch("game.level.pygame.key.get_pressed",
                           return_value=defaultdict(bool)):
                    level.update(0)
                self.assertTrue(target.collected)
                self.assertEqual(level.seeds, 1)
                self.assertEqual(level.score, 10)
                self.assertGreater(level._camera.x, WINDOW_WIDTH)
                level._background.update.assert_called_with(0, level._camera.x)
                surface = pygame.Surface(WINDOW_SIZE)
                level.draw(surface)
                level._hud.draw.assert_called_with(
                    surface, 3, 10, 1, scenario.rules.time_limit
                )

    def test_camera_follows_real_movement_and_resets_for_next_scenario(self) -> None:
        level = Level(Mock(), scenario=DEFAULT_SCENARIOS[0])
        keys = defaultdict(bool, {pygame.K_RIGHT: True})
        with patch("game.level.pygame.key.get_pressed", return_value=keys):
            for _ in range(300):
                level.update(1 / 60)
        self.assertGreater(level.player.rect.x, WINDOW_WIDTH)
        old_x = level._camera.x
        keys[pygame.K_RIGHT] = False
        keys[pygame.K_LEFT] = True
        with patch("game.level.pygame.key.get_pressed", return_value=keys):
            for _ in range(180):
                level.update(1 / 60)
        self.assertLess(level._camera.x, old_x)
        self.assertEqual(Level(Mock(), scenario=DEFAULT_SCENARIOS[1])._camera.x, 0)


if __name__ == "__main__":
    unittest.main()
