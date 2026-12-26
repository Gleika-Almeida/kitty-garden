"""Horizontal parallax rendering for a fixed-size game window."""

import math

import pygame

from game.scenarios.scenario import LayerSpec


class ParallaxLayer:
    """Renders a single layer with bounded movement and overscan."""

    def __init__(
        self,
        image: pygame.Surface,
        spec: LayerSpec,
        window_size: tuple[int, int]
    ) -> None:
        self._spec = spec
        width, height = window_size

        # Margem horizontal evita expor bordas durante o movimento.
        self._padding = math.ceil(
            abs(spec.player_shift) + abs(spec.drift_amplitude)
        )

        size = (width + 2 * self._padding, height)

        # Redimensiona apenas na criação da camada, nunca a cada quadro.
        self._image = (
            image
            if image.get_size() == size
            else pygame.transform.smoothscale(image, size)
        )

    def offset_at(self, player_offset: float, elapsed: float) -> int:
        """Calculates the horizontal drawing position."""
        normalized = max(-1.0, min(1.0, player_offset))

        # Objetos distantes se deslocam contra o movimento do jogador.
        movement = -normalized * self._spec.player_shift

        # Nuvens e estrelas possuem uma oscilação ambiental suave.
        if self._spec.drift_amplitude and self._spec.drift_period > 0:
            phase = math.tau * elapsed / self._spec.drift_period
            movement += self._spec.drift_amplitude * math.sin(phase)

        # Limita a posição às margens da imagem.
        return -self._padding + round(
            max(-self._padding, min(self._padding, movement))
        )

    def draw(
        self,
        surface: pygame.Surface,
        player_offset: float,
        elapsed: float
    ) -> None:
        """Draws the layer on the target surface."""
        surface.blit(
            self._image,
            (self.offset_at(player_offset, elapsed), 0)
        )
