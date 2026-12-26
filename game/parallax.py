"""Seam-covering horizontal parallax for a side-scrolling viewport."""

import math

import pygame

from game.scenarios.scenario import LayerSpec


class ParallaxLayer:
    """Draws repeating, mirrored tiles at a fraction of the camera speed."""

    def __init__(
        self,
        image: pygame.Surface,
        spec: LayerSpec,
        window_size: tuple[int, int]
    ) -> None:
        self._spec = spec
        self._tile_width, _ = window_size

        # Mantém a mesma escala vertical do background original.
        self._image = (
            image if image.get_size() == window_size
            else pygame.transform.smoothscale(image, window_size)
        )

        # Alterna a orientação para que as bordas vizinhas coincidam.
        # A transformação acontece uma única vez, não a cada quadro.
        self._mirrored = (
            pygame.transform.flip(self._image, True, False)
            if spec.scroll_factor or spec.drift_amplitude
            else self._image
        )

    def scroll_at(self, camera_x: float, elapsed: float) -> int:
        """Returns the layer scroll in world pixels, before tiling."""
        displacement = camera_x * self._spec.scroll_factor

        # Movimento ambiental independente do gatinho.
        if self._spec.drift_amplitude:
            phase = math.tau * elapsed / self._spec.drift_period
            displacement += self._spec.drift_amplitude * math.sin(phase)

        return round(displacement)

    def draw(
        self,
        surface: pygame.Surface,
        camera_x: float,
        elapsed: float
    ) -> None:
        """Draws all tiles required to cover the visible width."""
        tile_index, remainder = divmod(
            self.scroll_at(camera_x, elapsed), self._tile_width
        )
        x = -remainder

        # O módulo funciona nos dois sentidos, inclusive deslocamento negativo.
        while x < self._tile_width:
            image = self._mirrored if tile_index % 2 else self._image
            surface.blit(image, (x, 0))
            x += self._tile_width
            tile_index += 1
