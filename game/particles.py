"""Lightweight visual effects for Kitty Garden."""

from dataclasses import dataclass
from random import Random

import pygame


Color = tuple[int, int, int]
Position = tuple[float, float]


@dataclass
class Particle:
    """Stores the position, movement and lifespan of one particle."""

    x: float
    y: float
    vx: float
    vy: float
    lifetime: float
    color: Color
    radius: int
    shape: str = "circle"
    gravity: float = 0.0
    age: float = 0.0

    @property
    def alive(self) -> bool:
        """Indicates whether the particle is still visible."""
        return self.age < self.lifetime

    @property
    def alpha(self) -> int:
        """Calculates transparency based on the remaining lifespan."""
        if self.lifetime <= 0:
            return 0
        return round(255 * max(0.0, min(1.0, 1 - self.age / self.lifetime)))

    def update(self, dt: float) -> None:
        """Updates the particle using elapsed time in seconds."""
        dt = min(max(0.0, dt), max(0.0, self.lifetime - self.age))

        # Integra a posição com a aceleração vertical.
        self.x += self.vx * dt
        self.y += self.vy * dt + 0.5 * self.gravity * dt * dt
        self.vy += self.gravity * dt
        self.age += dt


class ParticleSystem:
    """Creates, updates and renders bounded visual effects."""

    def __init__(
        self,
        max_particles: int = 120,
        rng: Random | None = None
    ) -> None:
        if max_particles <= 0:
            raise ValueError("max_particles must be positive.")

        self._max_particles = max_particles
        self._rng = rng if rng is not None else Random()
        self._particles: list[Particle] = []
        self._overlay: pygame.Surface | None = None

    @property
    def count(self) -> int:
        """Returns the number of active particles."""
        return len(self._particles)

    def _add(self, particle: Particle) -> None:
        # Descarta o efeito mais antigo se o limite for atingido.
        if self.count >= self._max_particles:
            self._particles.pop(0)

        self._particles.append(particle)

    def emit_collect(self, position: Position) -> None:
        """Emits hearts and sparkles when a butterfly is collected."""
        x, y = position
        colors = ((245, 154, 187), (255, 218, 124), (235, 192, 246), (255, 248, 223))

        for index in range(10):
            self._add(Particle(
                x=x,
                y=y,
                vx=self._rng.uniform(-76, 76),
                vy=self._rng.uniform(-115, -38),
                lifetime=self._rng.uniform(0.45, 0.85),
                color=self._rng.choice(colors),
                radius=self._rng.randint(3, 6),
                shape="heart" if index % 3 == 0 else "sparkle",
                gravity=45.0
            ))

    def emit_jump(self, position: Position) -> None:
        """Emits a small dust puff at the start of a jump."""
        x, y = position

        for _ in range(5):
            self._add(Particle(
                x=x + self._rng.uniform(-16, 16),
                y=y - 3,
                vx=self._rng.uniform(-48, 48),
                vy=self._rng.uniform(-35, -12),
                lifetime=self._rng.uniform(0.22, 0.38),
                color=self._rng.choice(((255, 241, 214), (222, 211, 190))),
                radius=self._rng.randint(2, 5),
                shape="circle",
                gravity=15.0
            ))

    def emit_damage(self, position: Position) -> None:
        """Emits a brief petal-like effect when damage is received."""
        x, y = position

        for _ in range(6):
            self._add(Particle(
                x=x,
                y=y,
                vx=self._rng.uniform(-75, 75),
                vy=self._rng.uniform(-85, -25),
                lifetime=self._rng.uniform(0.35, 0.55),
                color=self._rng.choice(((234, 150, 172), (255, 205, 188))),
                radius=self._rng.randint(3, 5),
                shape="sparkle",
                gravity=60.0
            ))

    def update(self, dt: float) -> None:
        """Updates particles and removes expired elements."""
        for particle in self._particles:
            particle.update(dt)

        self._particles = [
            particle for particle in self._particles
            if particle.alive
        ]

    def clear(self) -> None:
        """Clears all active visual effects."""
        self._particles.clear()

    def draw(self, surface: pygame.Surface, camera_x: int = 0) -> None:
        """Draws fading particles on a reusable transparent surface."""
        if not self._particles:
            return

        size = surface.get_size()

        # Reutiliza uma superfície transparente entre os quadros.
        if self._overlay is None or self._overlay.get_size() != size:
            self._overlay = pygame.Surface(size, pygame.SRCALPHA)

        self._overlay.fill((0, 0, 0, 0))

        for particle in self._particles:
            self._draw_particle(self._overlay, particle, camera_x)

        surface.blit(self._overlay, (0, 0))

    @staticmethod
    def _draw_particle(
        surface: pygame.Surface, particle: Particle, camera_x: int = 0
    ) -> None:
        # Partículas permanecem ligadas à posição original no mundo.
        x, y = round(particle.x) - camera_x, round(particle.y)
        radius = max(1, particle.radius)
        color = (*particle.color, particle.alpha)

        if particle.shape == "heart":
            # Duas curvas e uma ponta formam um pequeno coração.
            half = max(1, radius // 2)
            pygame.draw.circle(surface, color, (x - half, y - half), half)
            pygame.draw.circle(surface, color, (x + half, y - half), half)
            pygame.draw.polygon(
                surface, color,
                [(x - radius, y - half), (x + radius, y - half),
                 (x, y + radius)]
            )

        elif particle.shape == "sparkle":
            # Estrela estilizada de quatro pontas.
            inner = max(1, radius // 3)
            pygame.draw.polygon(surface, color, [
                (x, y - radius), (x + inner, y - inner),
                (x + radius, y), (x + inner, y + inner),
                (x, y + radius), (x - inner, y + inner),
                (x - radius, y), (x - inner, y - inner)
            ])

        else:
            pygame.draw.circle(surface, color, (x, y), radius)
