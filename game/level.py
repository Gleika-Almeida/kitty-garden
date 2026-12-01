"""Gameplay level and round rules."""

import pygame

from game.background import Background
from game.entity_factory import EntityFactory
from game.hud import HUD
from game.settings import GROUND_Y


class Level:
    """Manages the current gameplay round."""

    def __init__(self, asset_manager):

        self._background = Background(asset_manager)

        self._player = EntityFactory.create(
            "player",
            asset_manager=asset_manager
        )

        self._hud = HUD(asset_manager)

        self.lives = 3
        self.score = 0
        self.seeds = 0
        self.time_remaining = 60.0

        self.victory = False
        self.defeat = False

        # Proteção temporária após receber dano
        self._damage_cooldown = 0.0

        # Cria dez sementes
        positions = [
            (190, GROUND_Y - 40),
            (260, GROUND_Y - 105),
            (330, GROUND_Y - 40),
            (400, GROUND_Y - 115),
            (470, GROUND_Y - 40),
            (540, GROUND_Y - 115),
            (610, GROUND_Y - 40),
            (680, GROUND_Y - 105),
            (750, GROUND_Y - 40),
            (850, GROUND_Y - 105)
        ]

        self._collectibles = [
            EntityFactory.create(
                "collectible", x=x, y=y
            )
            for x, y in positions
        ]

        self._obstacles = [
            EntityFactory.create("obstacle", x=x)
            for x in (290, 510, 720)
        ]

    @property
    def player(self):
        return self._player

    def update(self, dt):

        if self.victory or self.defeat:
            return

        self.time_remaining = max(
            0.0,
            self.time_remaining - dt
        )

        self._damage_cooldown = max(
            0,
            self._damage_cooldown - dt
        )

        keys = pygame.key.get_pressed()

        self._player.set_movement(
            keys[pygame.K_LEFT] or keys[pygame.K_a],
            keys[pygame.K_RIGHT] or keys[pygame.K_d],
            keys[pygame.K_SPACE]
            or keys[pygame.K_UP]
            or keys[pygame.K_w]
        )

        self._player.update(dt)

        # Colisão com sementes
        for seed in self._collectibles:

            seed.update(dt)

            if (
                not seed.collected
                and self._player.rect.colliderect(
                    seed.rect
                )
            ):
                seed.collected = True
                self.seeds += 1
                self.score += seed.value

        # Colisão com obstáculos
        for obstacle in self._obstacles:

            if (
                self._damage_cooldown <= 0
                and self._player.rect.colliderect(
                    obstacle.rect
                )
            ):
                self.lives -= 1
                self._damage_cooldown = 2.0
                break

        # Verifica o encerramento da rodada
        if self.lives <= 0 or self.time_remaining <= 0:
            self.defeat = True

        elif self.seeds >= 10:
            self.victory = True

    def draw(self, surface):

        self._background.draw(surface)

        for seed in self._collectibles:
            seed.draw(surface)

        for obstacle in self._obstacles:
            obstacle.draw(surface)

        # Pisca temporariamente após receber dano
        if (
            self._damage_cooldown <= 0
            or int(self._damage_cooldown * 10) % 2 == 0
        ):
            self._player.draw(surface)

        self._hud.draw(
            surface,
            self.lives,
            self.score,
            self.seeds,
            self.time_remaining
        )