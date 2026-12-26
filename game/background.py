"""Scrolling environment rendering with optional parallax layers."""

from pathlib import Path

import pygame

from game.parallax import ParallaxLayer
from game.scenarios.scenario import LayerSpec
from game.settings import (
    BACKGROUND_IMAGE_PATH,
    WINDOW_SIZE,
    WINDOW_WIDTH,
    GROUND_Y,
    GROUND_HEIGHT,
    SKY_BLUE,
    SAGE_GREEN,
)


class Background:
    """Renders the environment using layers or a scrolling fallback."""

    def __init__(
        self,
        asset_manager,
        image_path: Path | None = None,
        layers: tuple[LayerSpec, ...] = ()
    ):
        self._fallback_layer: ParallaxLayer | None = None
        self._layers: list[ParallaxLayer] = []
        self._elapsed = 0.0
        self._camera_x = 0.0

        path = (
            BACKGROUND_IMAGE_PATH
            if image_path is None
            else image_path
        )

        # Ativa o efeito somente se todas as camadas forem compatíveis.
        if layers:
            self._layers = self._load_layers(asset_manager, layers)

            if self._layers:
                print(f"Parallax enabled: {path.parent.name}")
                return

            print(f"Parallax fallback: {path.parent.name}")

        # Mesmo sem camadas válidas, a imagem completa acompanha a câmera.
        if path.is_file():
            try:
                image = asset_manager.load_image(path, WINDOW_SIZE)
                self._fallback_layer = ParallaxLayer(
                    image, LayerSpec(path, scroll_factor=1.0), WINDOW_SIZE
                )
            except (pygame.error, OSError, ValueError) as error:
                print(f"Background asset error: {error}")

    @property
    def parallax_enabled(self) -> bool:
        """Indicates whether the layered background is active."""
        return bool(self._layers)

    def _load_layers(
        self,
        asset_manager,
        specs: tuple[LayerSpec, ...]
    ) -> list[ParallaxLayer]:
        """Loads full-canvas images in back-to-front order."""

        missing = [spec.path for spec in specs if not spec.path.is_file()]

        if missing:
            for path in missing:
                print(f"Missing parallax layer: {path}")
            return []

        try:
            images = [
                asset_manager.load_image(spec.path)
                for spec in specs
            ]

            # Camadas recortadas ou com proporções diferentes não podem
            # ser alinhadas apenas redimensionando para o mesmo canvas.
            width, height = images[0].get_size()

            if width <= 0 or height <= 0:
                return []

            aspect_ratio = width / height

            for image, spec in zip(images, specs):
                w, h = image.get_size()

                if w <= 0 or h <= 0:
                    return []

                if abs((w / h) / aspect_ratio - 1.0) > 0.01:
                    print(
                        f"Incompatible parallax layer: {spec.path.name} "
                        f"({w}x{h}; expected aspect ratio {width}:{height})"
                    )
                    return []

            return [
                ParallaxLayer(image, spec, WINDOW_SIZE)
                for image, spec in zip(images, specs)
            ]

        except (pygame.error, OSError, ValueError) as error:
            print(f"Parallax asset error: {error}")
            return []

    def update(self, dt: float, camera_x: float) -> None:
        """Updates elapsed time and the camera position."""
        self._elapsed += max(0.0, dt)
        self._camera_x = camera_x

    def draw(self, surface):
        if self._layers:
            # Limpa o quadro para preservar a composição das transparências.
            surface.fill(SKY_BLUE)

            for layer in self._layers:
                layer.draw(
                    surface,
                    self._camera_x,
                    self._elapsed
                )

        elif self._fallback_layer is not None:
            surface.fill(SKY_BLUE)
            self._fallback_layer.draw(
                surface, self._camera_x, self._elapsed
            )

        else:
            # Mantém o cenário simples caso a composição também esteja ausente.
            surface.fill(SKY_BLUE)

            pygame.draw.rect(
                surface,
                SAGE_GREEN,
                (
                    0,
                    GROUND_Y,
                    WINDOW_WIDTH,
                    GROUND_HEIGHT
                )
            )
