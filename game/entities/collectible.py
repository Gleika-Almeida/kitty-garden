"""Magic butterfly collectible."""

import math

import pygame

from game.entities.entity import Entity
from game.settings import (
    COLLECTIBLES_DIR,
    HONEY_YELLOW,
    BLOSSOM_PINK,
    FOREST_GREEN,
    CREAM
)


class Collectible(Entity):
    """Represents a magical butterfly."""

    # Configurações da borboleta
    WIDTH = 38
    HEIGHT = 38

    SPRITE_SIZE = (46, 46)

    FLOAT_AMPLITUDE = 6
    FLOAT_SPEED = 3.5
    FLAP_SPEED = 12.0

    FRAME_COUNT = 12

    # Cache de imagens compartilhado
    _sprite_cache = None

    def __init__(
        self, x, y,
        float_amplitude: float = FLOAT_AMPLITUDE,
        float_speed: float = FLOAT_SPEED
    ):

        super().__init__(
            x,
            y,
            self.WIDTH,
            self.HEIGHT
        )

        # Estado do objeto coletável
        self.collected = False
        self.value = 10

        # Posição inicial
        self._origin_x = x
        self._origin_y = y

        # Cada jardim define a intensidade do voo das borboletas.
        self._float_amplitude = float_amplitude
        self._float_speed = float_speed

        # Controle de animação
        self._time = 0.0

        # Variação de movimento entre borboletas
        self._phase = x * 0.025

        # Carrega o sprite compartilhado
        self._sprite = self._load_sprite()

        # Prepara os frames de batimento das asas
        self._frames = self._create_frames()

    def _load_sprite(self):
        """Loads the butterfly image."""

        if Collectible._sprite_cache is not None:

            return Collectible._sprite_cache

        path = (
            COLLECTIBLES_DIR
            / "butterfly"
            / "butterfly.png"
        )

        if not path.is_file():

            print(f"Butterfly asset not found: {path}")
            return None

        try:

            image = pygame.image.load(
                str(path)
            )

            # Converte somente se houver vídeo inicializado
            if pygame.display.get_surface() is not None:

                image = image.convert_alpha()

            # Remove margens transparentes
            bounds = image.get_bounding_rect()

            if bounds.width > 0 and bounds.height > 0:

                image = image.subsurface(bounds).copy()

            # Preserva as proporções
            width, height = image.get_size()

            scale = min(
                self.SPRITE_SIZE[0] / width,
                self.SPRITE_SIZE[1] / height
            )

            size = (
                max(1, round(width * scale)),
                max(1, round(height * scale))
            )

            image = pygame.transform.smoothscale(
                image, size
            )

            Collectible._sprite_cache = image

            return image

        except (pygame.error, OSError) as error:

            print(f"Butterfly loading error: {error}")

            return None

    def _create_frames(self):
        """Creates simulated wing-flapping frames."""

        if self._sprite is None:
            return []

        frames = []

        width, height = self._sprite.get_size()

        for index in range(self.FRAME_COUNT):

            phase = (
                index / self.FRAME_COUNT
            ) * math.tau

            # Simula o movimento das asas
            horizontal_scale = (
                0.65
                + 0.35 * abs(math.cos(phase))
            )

            frame_width = max(
                1,
                round(width * horizontal_scale)
            )

            frame = pygame.transform.smoothscale(
                self._sprite,
                (frame_width, height)
            )

            frames.append(frame)

        return frames

    def update(self, dt):
        """Updates the floating animation."""

        if self.collected:
            return

        self._time += dt

        # Movimento vertical suave
        self._position.y = (
            self._origin_y
            + math.sin(
                self._time * self._float_speed
                + self._phase
            ) * self._float_amplitude
        )

        # Pequeno movimento horizontal
        self._position.x = (
            self._origin_x
            + math.sin(
                self._time * 2.0
                + self._phase
            ) * 4
        )

        # Atualiza a área de colisão
        self._sync_rect()

    def draw(self, surface, camera_x: int = 0):
        """Draws the animated butterfly."""

        if self.collected:
            return

        if self._frames:

            frame_index = int(
                self._time * self.FLAP_SPEED
            ) % len(self._frames)

            frame = self._frames[frame_index]

            rect = frame.get_rect(
                center=self.rect.move(-camera_x, 0).center
            )

            surface.blit(frame, rect)

        else:

            self._draw_fallback(surface, camera_x)

    def _draw_fallback(self, surface, camera_x: int = 0):
        """Draws a butterfly when the asset is absent."""

        x, y = self.rect.move(-camera_x, 0).center

        # Asas
        pygame.draw.ellipse(
            surface,
            BLOSSOM_PINK,
            (x - 18, y - 15, 18, 24)
        )

        pygame.draw.ellipse(
            surface,
            BLOSSOM_PINK,
            (x, y - 15, 18, 24)
        )

        # Contornos
        pygame.draw.ellipse(
            surface,
            FOREST_GREEN,
            (x - 18, y - 15, 18, 24),
            2
        )

        pygame.draw.ellipse(
            surface,
            FOREST_GREEN,
            (x, y - 15, 18, 24),
            2
        )

        # Corpo
        pygame.draw.ellipse(
            surface,
            HONEY_YELLOW,
            (x - 4, y - 7, 8, 21)
        )

        # Cabeça
        pygame.draw.circle(
            surface,
            CREAM,
            (x, y - 9),
            6
        )
