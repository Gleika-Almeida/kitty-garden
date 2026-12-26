"""Obstacle entity for Kitty Garden."""

import pygame

from game.entities.entity import Entity
from game.settings import (
    GROUND_Y,
    OBSTACLE_IMAGE_PATH,
    FOREST_GREEN
)


class Obstacle(Entity):
    """Represents a static bush obstacle."""

    WIDTH = 38
    HEIGHT = 35

    SPRITE_SIZE = (58, 65)

    # Cache compartilhado de imagens
    _sprite_cache = None

    def __init__(self, x: int) -> None:

        # Calcula automaticamente a posição vertical
        y = GROUND_Y - self.HEIGHT

        super().__init__(
            x,
            y,
            self.WIDTH,
            self.HEIGHT
        )

        # Carrega a imagem do arbusto
        self._image = self._load_image()

    def _load_image(self):
        """Loads the bush sprite."""

        if Obstacle._sprite_cache is not None:
            return Obstacle._sprite_cache

        if not OBSTACLE_IMAGE_PATH.is_file():
            print(
                f"Obstacle asset not found: "
                f"{OBSTACLE_IMAGE_PATH}"
            )
            return None

        try:

            image = pygame.image.load(
                str(OBSTACLE_IMAGE_PATH)
            )

            if pygame.display.get_surface() is not None:
                image = image.convert_alpha()

            # Remove margens transparentes
            bounds = image.get_bounding_rect()

            if bounds.width > 0 and bounds.height > 0:
                image = image.subsurface(bounds).copy()

            # Preserva as proporções da imagem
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
                image,
                size
            )

            Obstacle._sprite_cache = image

            return image

        except (pygame.error, OSError) as error:

            print(f"Obstacle loading error: {error}")

            return None

    def update(self, dt: float) -> None:
        """Static obstacles do not move."""

        pass

    def draw(self, surface: pygame.Surface, camera_x: int = 0) -> None:
        """Renders the bush obstacle."""

        screen_rect = self.rect.move(-camera_x, 0)

        if self._image is not None:

            image_rect = self._image.get_rect(
                midbottom=screen_rect.midbottom
            )

            surface.blit(
                self._image,
                image_rect
            )

        else:

            pygame.draw.ellipse(
                surface,
                FOREST_GREEN,
                screen_rect
            )
