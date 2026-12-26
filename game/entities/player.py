"""Player movement, physics and animation."""

import pygame
import re

from game.entities.entity import Entity
from game.settings import (
    KITTY_DIR,
    PLAYER_START_X,
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_SPEED,
    PLAYER_SPRITE_SIZE,
    WINDOW_WIDTH,
    GROUND_Y,
    GRAVITY,
    JUMP_SPEED,
    CREAM,
    FOREST_GREEN,
    BLOSSOM_PINK,
)


class Player(Entity):
    """Controls Kitty movement and animations."""

    def __init__(self, asset_manager=None, world_width: int = WINDOW_WIDTH):
        super().__init__(
            PLAYER_START_X,
            GROUND_Y - PLAYER_HEIGHT,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )

        if world_width < PLAYER_WIDTH:
            raise ValueError("World width must fit the player.")

        self._world_width = world_width
        self._velocity = pygame.Vector2(0, 0)
        self._direction = 0
        self._facing_right = True
        self._on_ground = True
        self._jump_held = False

        # Controle das animações
        self._animations = {}
        self._animation = "idle"
        self._frame_index = 0
        self._animation_timer = 0.0

        self._animation_fps = {
            "idle": 6,
            "run": 12,
            "jump": 12,
            "fall": 8
        }

        if asset_manager is not None:
            self._load_animations(asset_manager)

    def _load_animations(self, asset_manager):
        # Carrega os frames de cada animação
        for state in ("idle", "run", "jump", "fall"):
            directory = KITTY_DIR / state

            files = sorted(
                directory.glob("*.png"),
                key=lambda path: [
                    int(part) if part.isdigit() else part
                    for part in re.split(
                        r"(\d+)", path.name
                    )
                ]
            )

            frames = []

            for path in files:
                image = asset_manager.load_image(path)

                # Preserva as proporções do sprite
                width, height = image.get_size()

                scale = min(
                    PLAYER_SPRITE_SIZE[0] / width,
                    PLAYER_SPRITE_SIZE[1] / height
                )

                size = (
                    max(1, round(width * scale)),
                    max(1, round(height * scale))
                )

                image = pygame.transform.smoothscale(
                    image, size
                )

                flipped = pygame.transform.flip(
                    image, True, False
                )

                frames.append((image, flipped))

            self._animations[state] = frames

    @property
    def on_ground(self):
        return self._on_ground

    def set_movement(self, left, right, jump):
        self._direction = int(right) - int(left)

        if self._direction != 0:
            self._facing_right = self._direction > 0

        # Impede salto duplo
        if (
            jump
            and not self._jump_held
            and self._on_ground
        ):
            self._velocity.y = -JUMP_SPEED
            self._on_ground = False

        self._jump_held = jump

    def update(self, dt):
        # Movimento horizontal
        self._velocity.x = self._direction * PLAYER_SPEED
        self._position.x += self._velocity.x * dt

        # Gravidade
        self._velocity.y += GRAVITY * dt
        self._position.y += self._velocity.y * dt

        # Limites do mundo, que agora é maior que a janela
        self._position.x = max(
            0,
            min(
                self._position.x,
                self._world_width - PLAYER_WIDTH
            )
        )

        # Colisão com o chão
        ground = GROUND_Y - PLAYER_HEIGHT

        if self._position.y >= ground:
            self._position.y = ground
            self._velocity.y = 0
            self._on_ground = True
        else:
            self._on_ground = False

        self._sync_rect()
        self._update_animation(dt)

    def _update_animation(self, dt):
        # Seleciona a animação conforme o movimento
        if not self._on_ground:
            state = (
                "jump"
                if self._velocity.y < 0
                else "fall"
            )
        elif self._direction != 0:
            state = "run"
        else:
            state = "idle"

        if state != self._animation:
            self._animation = state
            self._frame_index = 0
            self._animation_timer = 0

        frames = self._animations.get(state, [])

        if not frames:
            return

        duration = 1 / self._animation_fps[state]

        self._animation_timer += dt

        while self._animation_timer >= duration:
            self._animation_timer -= duration

            if state == "jump":
                self._frame_index = min(
                    self._frame_index + 1,
                    len(frames) - 1
                )
            else:
                self._frame_index = (
                    self._frame_index + 1
                ) % len(frames)

    def draw(self, surface, camera_x: int = 0):
        # A área de colisão permanece no mundo; apenas o desenho muda.
        screen_rect = self._rect.move(-camera_x, 0)
        frames = self._animations.get(
            self._animation, []
        )

        # Utiliza idle se outra animação estiver ausente
        if not frames:
            frames = self._animations.get("idle", [])

        if frames:
            index = self._frame_index % len(frames)

            image = frames[index][
                0 if self._facing_right else 1
            ]

            rect = image.get_rect(
                midbottom=screen_rect.midbottom
            )

            surface.blit(image, rect)

        else:
            # Personagem alternativo
            pygame.draw.ellipse(
                surface, CREAM, screen_rect
            )

            x, y = screen_rect.center

            pygame.draw.circle(
                surface, FOREST_GREEN,
                (x - 10, y - 5), 4
            )

            pygame.draw.circle(
                surface, FOREST_GREEN,
                (x + 10, y - 5), 4
            )

            pygame.draw.circle(
                surface, BLOSSOM_PINK,
                (x, y + 5), 4
            )
