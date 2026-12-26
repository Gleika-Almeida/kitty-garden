"""Immutable configuration for playable side-scrolling garden scenarios."""

from dataclasses import dataclass, field
from pathlib import Path

from game.scenarios.round_rules import RoundRules
from game.settings import (
    ENCHANTED_GARDEN_DIR,
    SWEET_GARDEN_DIR,
    STARLIGHT_KINGDOM_DIR,
    GROUND_Y,
    WORLD_WIDTH,
)


@dataclass(frozen=True)
class LayerSpec:
    """Defines the image and movement of one background layer."""

    path: Path
    scroll_factor: float = 0.0
    drift_amplitude: float = 0.0
    drift_period: float = 16.0

    # Camadas preparadas para repetição não precisam ser espelhadas.
    repeat_mode: str = "mirror"
    drift_speed: float = 0.0

    # Altura normalizada da linha de apoio no PNG original.
    ground_anchor: float | None = None

    def __post_init__(self) -> None:
        if not 0.0 <= self.scroll_factor <= 1.0:
            raise ValueError("Scroll factor must be between 0 and 1.")
        if self.drift_period <= 0:
            raise ValueError("Drift period must be positive.")
        if self.repeat_mode not in ("repeat", "mirror"):
            raise ValueError("Invalid layer repeat mode.")
        if self.ground_anchor is not None:
            if not 0.0 <= self.ground_anchor < 1.0:
                raise ValueError("Ground anchor must be between 0 and 1.")
            if self.scroll_factor != 1.0 or self.drift_speed or self.drift_amplitude:
                raise ValueError("Ground must follow the world without ambient drift.")


@dataclass(frozen=True)
class Scenario:
    """Defines the environment and entity placement for a round."""

    name: str
    background_path: Path
    butterfly_positions: tuple[tuple[int, int], ...]
    obstacle_positions: tuple[int, ...]
    layers: tuple[LayerSpec, ...] = ()
    world_width: int = WORLD_WIDTH
    rules: RoundRules = field(default_factory=RoundRules)


# As coordenadas agora pertencem ao mundo, não à janela.
# Cada jardim mantém dez borboletas e dois arbustos.
DEFAULT_SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        name="Enchanted Garden",
        background_path=ENCHANTED_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (225, GROUND_Y - 40),
            (480, GROUND_Y - 40),
            (705, GROUND_Y - 40),
            (960, GROUND_Y - 120),
            (1215, GROUND_Y - 40),
            (1460, GROUND_Y - 120),
            (1720, GROUND_Y - 40),
            (2030, GROUND_Y - 120),
            (2320, GROUND_Y - 40),
            (2690, GROUND_Y - 40),
        ),
        obstacle_positions=(825, 1880),
        rules=RoundRules(
            time_limit=70.0, capture_margin=10, butterfly_amplitude=4.0,
            butterfly_speed=2.5, damage_cooldown=2.0
        ),
        # Do fundo para o primeiro plano. Terreno acompanha a câmera 1:1.
        layers=(
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer07_Sky.png",
                      repeat_mode="repeat"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer06_Rocks.png",
                      0.12, repeat_mode="repeat"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer05_Hills.png",
                      0.25, repeat_mode="repeat"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer04_Clouds.png",
                      0.10, repeat_mode="repeat", drift_speed=-7.0),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer03_Hills_Castle.png",
                      0.42, repeat_mode="repeat"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer02_Trees_rocks.png",
                      0.75, repeat_mode="repeat"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer01_Ground.png",
                      1.0, repeat_mode="repeat", ground_anchor=862 / 1080),
        ),
    ),
    Scenario(
        name="Sweet Garden",
        background_path=SWEET_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (210, GROUND_Y - 40),
            (460, GROUND_Y - 120),
            (715, GROUND_Y - 120),
            (980, GROUND_Y - 40),
            (1230, GROUND_Y - 65),
            (1470, GROUND_Y - 125),
            (1740, GROUND_Y - 40),
            (2040, GROUND_Y - 120),
            (2380, GROUND_Y - 65),
            (2690, GROUND_Y - 120),
        ),
        obstacle_positions=(845, 1900),
        rules=RoundRules(
            time_limit=60.0, capture_margin=7, butterfly_amplitude=6.0,
            butterfly_speed=3.5, damage_cooldown=1.75
        ),
        layers=(
            LayerSpec(SWEET_GARDEN_DIR / "layer06_sky.png",
                      repeat_mode="repeat"),
            LayerSpec(SWEET_GARDEN_DIR / "layer05_rocks.png",
                      0.20, repeat_mode="repeat"),
            LayerSpec(SWEET_GARDEN_DIR / "layer04_clouds.png",
                      0.10, repeat_mode="repeat", drift_speed=-6.0),
            LayerSpec(SWEET_GARDEN_DIR / "layer03_trees.png",
                      0.55, repeat_mode="repeat"),
            LayerSpec(SWEET_GARDEN_DIR / "layer02_cake.png",
                      0.72, repeat_mode="repeat"),
            LayerSpec(SWEET_GARDEN_DIR / "layer01_ground.png",
                      1.0, repeat_mode="repeat", ground_anchor=862 / 1080),
        ),
    ),
    Scenario(
        name="Starlight Kingdom",
        background_path=STARLIGHT_KINGDOM_DIR / "background.png",
        butterfly_positions=(
            (225, GROUND_Y - 65),
            (470, GROUND_Y - 125),
            (710, GROUND_Y - 120),
            (965, GROUND_Y - 125),
            (1220, GROUND_Y - 65),
            (1490, GROUND_Y - 125),
            (1740, GROUND_Y - 120),
            (2070, GROUND_Y - 130),
            (2380, GROUND_Y - 40),
            (2690, GROUND_Y - 65),
        ),
        obstacle_positions=(800, 1930),
        rules=RoundRules(
            time_limit=50.0, capture_margin=4, butterfly_amplitude=10.0,
            butterfly_speed=4.5, damage_cooldown=1.5
        ),
        layers=(
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer09_Sky.png",
                      repeat_mode="repeat"),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer08_Stars_1.png",
                      0.04, 3, 18, repeat_mode="repeat"),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer07_Stars_2.png",
                      0.08, 5, 16, repeat_mode="repeat"),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer06_Stars_3.png",
                      0.12, 7, 14, repeat_mode="repeat"),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer05_Castle.png",
                      0.30, repeat_mode="repeat"),
            # Path é uma névoa translúcida, não o terreno de colisão.
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer04_Path.png",
                      0.24, repeat_mode="repeat", drift_speed=-3.0),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer03_Clouds_3.png",
                      0.38, repeat_mode="repeat", drift_speed=-5.0),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer02_Clouds_2.png",
                      0.65, repeat_mode="repeat", drift_speed=-2.0),
            # As nuvens inferiores acompanham o chão físico, sem deriva.
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer01_Clouds_1.png",
                      1.0, repeat_mode="repeat", ground_anchor=955 / 1080),
        ),
    ),
)
