"""Unit tests for the gameplay particle effects."""

import unittest
from random import Random
from unittest.mock import Mock, patch

from game.particles import Particle, ParticleSystem


class TestParticle(unittest.TestCase):
    """Validates particle lifespan, movement and transparency."""

    def create_particle(self) -> Particle:
        return Particle(
            x=0, y=0, vx=20, vy=-10, lifetime=1.0,
            color=(255, 200, 220), radius=4, gravity=20
        )

    def test_initial_state(self) -> None:
        particle = self.create_particle()
        self.assertTrue(particle.alive)
        self.assertEqual(particle.alpha, 255)

    def test_movement_and_gravity(self) -> None:
        particle = self.create_particle()
        particle.update(0.5)
        self.assertAlmostEqual(particle.x, 10.0)
        self.assertAlmostEqual(particle.y, -2.5)
        self.assertAlmostEqual(particle.vy, 0.0)
        self.assertAlmostEqual(particle.age, 0.5)

    def test_motion_is_independent_of_frame_interval(self) -> None:
        first = self.create_particle()
        second = self.create_particle()
        first.update(0.8)
        for _ in range(8):
            second.update(0.1)
        self.assertAlmostEqual(first.x, second.x)
        self.assertAlmostEqual(first.y, second.y)

    def test_particle_fades_and_expires(self) -> None:
        particle = self.create_particle()
        particle.update(0.5)
        self.assertEqual(particle.alpha, 128)
        particle.update(1.0)
        self.assertFalse(particle.alive)
        self.assertEqual(particle.alpha, 0)

    def test_negative_delta_does_not_move_particle(self) -> None:
        particle = self.create_particle()
        particle.update(-1)
        self.assertEqual((particle.x, particle.y, particle.age), (0, 0, 0))


class TestParticleSystem(unittest.TestCase):
    """Validates emission, limits, cleanup and graphics calls."""

    def setUp(self) -> None:
        self.system = ParticleSystem(rng=Random(42))

    def test_collection_emits_hearts_and_sparkles(self) -> None:
        self.system.emit_collect((100, 200))
        self.assertEqual(self.system.count, 10)
        self.assertEqual(
            {p.shape for p in self.system._particles},
            {"heart", "sparkle"}
        )

    def test_jump_emits_dust(self) -> None:
        self.system.emit_jump((100, 200))
        self.assertEqual(self.system.count, 5)
        self.assertTrue(all(p.shape == "circle" for p in self.system._particles))

    def test_damage_emits_sparkles(self) -> None:
        self.system.emit_damage((100, 200))
        self.assertEqual(self.system.count, 6)

    def test_particle_limit(self) -> None:
        system = ParticleSystem(max_particles=12, rng=Random(42))
        for _ in range(5):
            system.emit_collect((100, 200))
        self.assertEqual(system.count, 12)

    def test_expired_particles_are_removed(self) -> None:
        self.system.emit_jump((100, 200))
        self.system.emit_collect((100, 200))
        self.system.emit_damage((100, 200))
        self.system.update(2.0)
        self.assertEqual(self.system.count, 0)

    def test_clear_removes_all_particles(self) -> None:
        self.system.emit_collect((100, 200))
        self.system.clear()
        self.assertEqual(self.system.count, 0)

    def test_overlay_is_reused_between_frames(self) -> None:
        self.system.emit_collect((100, 200))
        surface = Mock()
        surface.get_size.return_value = (960, 540)
        with patch("game.particles.pygame.Surface") as make_surface, \
             patch("game.particles.pygame.draw") as draw:
            overlay = make_surface.return_value
            overlay.get_size.return_value = (960, 540)

            self.system.draw(surface)
            self.system.draw(surface)

            make_surface.assert_called_once()
            self.assertEqual(overlay.fill.call_count, 2)
            self.assertEqual(surface.blit.call_count, 2)
            self.assertGreater(draw.polygon.call_count, 0)
            self.assertGreater(draw.circle.call_count, 0)


if __name__ == "__main__":
    unittest.main()
