"""Horizontal parallax with authored repeat modes and terrain alignment."""

import math

import pygame

from game.scenarios.scenario import LayerSpec
from game.settings import GROUND_Y, WINDOW_HEIGHT


class ParallaxLayer:
    """Draws tiled background layers at a fraction of camera speed."""

    def __init__(
        self,
        image: pygame.Surface,
        spec: LayerSpec,
        window_size: tuple[int, int]
    ) -> None:
        self._spec = spec
        self._tile_width, _ = window_size

        # Preserva o canvas das camadas e suas transparências.
        self._image = (
            image if image.get_size() == window_size
            else pygame.transform.smoothscale(image, window_size)
        )

        if spec.ground_anchor is not None:
            self._image = self._align_ground(
                self._image, spec.ground_anchor
            )

        # Os PNGs dos jardins já foram desenhados para repetição.
        # O espelhamento continua disponível para imagens genéricas.
        self._mirrored = (
            pygame.transform.flip(self._image, True, False)
            if spec.repeat_mode == "mirror" and (
                spec.scroll_factor or spec.drift_amplitude or spec.drift_speed
            )
            else self._image
        )

    @staticmethod
    def _align_ground(
        image: pygame.Surface,
        anchor: float
    ) -> pygame.Surface:
        """Aligns the artwork with the flat gameplay ground."""

        width, height = image.get_size()
        # A linha de apoio é proporcional à altura da janela.
        target_y = round(height * GROUND_Y / WINDOW_HEIGHT)
        offset_y = target_y - round(height * anchor)
        if offset_y == 0:
            return image

        # Nunca altera a imagem original do cache.
        aligned = pygame.Surface((width, height), pygame.SRCALPHA)
        aligned.blit(image, (0, offset_y))

        # Ao subir a arte, estende uma faixa inferior, não uma única
        # linha de pixels: isso preserva a textura sem criar listras.
        if offset_y < 0:
            strip_height = max(1, height // 12)
            start_y = height - strip_height
            bottom = image.subsurface((0, start_y, width, strip_height))
            extension = pygame.transform.smoothscale(
                bottom, (width, strip_height - offset_y)
            )
            destination_y = start_y + offset_y
            aligned.fill((0, 0, 0, 0), (
                0, destination_y, width, height - destination_y
            ))
            aligned.blit(extension, (0, destination_y))

        return aligned

    def scroll_at(self, camera_x: float, elapsed: float) -> int:
        """Returns the layer scroll in pixels before tiling."""
        displacement = camera_x * self._spec.scroll_factor

        # Deriva contínua das nuvens, mesmo com o jogador parado.
        displacement += self._spec.drift_speed * elapsed

        # Mantém movimentos suaves de oscilação quando configurados.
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
        """Draws tiles without leaving gaps in either direction."""
        tile_index, remainder = divmod(
            self.scroll_at(camera_x, elapsed), self._tile_width
        )
        x = -remainder

        while x < self._tile_width:
            image = self._mirrored if tile_index % 2 else self._image
            surface.blit(image, (x, 0))
            x += self._tile_width
            tile_index += 1
