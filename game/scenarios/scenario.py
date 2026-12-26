"""Immutable configuration for playable side-scrolling garden scenarios."""

from dataclasses import dataclass
from pathlib import Path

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

    def __post_init__(self) -> None:
        if not 0.0 <= self.scroll_factor <= 1.0:
            raise ValueError("Scroll factor must be between 0 and 1.")
        if self.drift_period <= 0:
            raise ValueError("Drift period must be positive.")


@dataclass(frozen=True)
class Scenario:
    """Defines the environment and entity placement for a round."""

    name: str
    background_path: Path
    butterfly_positions: tuple[tuple[int, int], ...]
    obstacle_positions: tuple[int, ...]
    layers: tuple[LayerSpec, ...] = ()
    world_width: int = WORLD_WIDTH


# As coordenadas agora pertencem ao mundo, não à janela.
# Cada jardim mantém dez borboletas e dois arbustos.
DEFAULT_SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        name="Enchanted Garden",
        background_path=ENCHANTED_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (225, GROUND_Y - 40),
            (480, GROUND_Y - 105),
            (705, GROUND_Y - 40),
            (960, GROUND_Y - 105),
            (1215, GROUND_Y - 40),
            (1460, GROUND_Y - 115),
            (1720, GROUND_Y - 40),
            (2030, GROUND_Y - 105),
            (2320, GROUND_Y - 40),
            (2690, GROUND_Y - 105),
        ),
        obstacle_positions=(825, 1880),
        # Do fundo para o primeiro plano. Terreno acompanha a câmera 1:1.
        layers=(
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer07_Sky.png"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer06_Rocks.png", 0.25),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer05_Hills.png", 0.35),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer04_Clouds.png", 0.16, 32, 12),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer03_Hills_Castle.png", 0.5),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer02_Trees_rocks.png", 0.75),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer01_Ground.png", 1.0),
        ),
    ),
    Scenario(
        name="Sweet Garden",
        background_path=SWEET_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (210, GROUND_Y - 40),
            (460, GROUND_Y - 65),
            (715, GROUND_Y - 105),
            (980, GROUND_Y - 40),
            (1230, GROUND_Y - 65),
            (1470, GROUND_Y - 105),
            (1740, GROUND_Y - 40),
            (2040, GROUND_Y - 105),
            (2380, GROUND_Y - 65),
            (2690, GROUND_Y - 40),
        ),
        obstacle_positions=(845, 1900),
        layers=(
            LayerSpec(SWEET_GARDEN_DIR / "layer06_sky.png"),
            LayerSpec(SWEET_GARDEN_DIR / "layer05_rocks.png", 0.25),
            LayerSpec(SWEET_GARDEN_DIR / "layer04_clouds.png", 0.16, 34, 12),
            LayerSpec(SWEET_GARDEN_DIR / "layer03_trees.png", 0.55),
            LayerSpec(SWEET_GARDEN_DIR / "layer02_cake.png", 0.75),
            LayerSpec(SWEET_GARDEN_DIR / "layer01_ground.png", 1.0),
        ),
    ),
    Scenario(
        name="Starlight Kingdom",
        background_path=STARLIGHT_KINGDOM_DIR / "background.png",
        butterfly_positions=(
            (225, GROUND_Y - 65),
            (470, GROUND_Y - 105),
            (710, GROUND_Y - 40),
            (965, GROUND_Y - 115),
            (1220, GROUND_Y - 65),
            (1490, GROUND_Y - 40),
            (1740, GROUND_Y - 115),
            (2070, GROUND_Y - 105),
            (2380, GROUND_Y - 40),
            (2690, GROUND_Y - 115),
        ),
        obstacle_positions=(800, 1930),
        layers=(
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer09_Sky.png"),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer08_Stars_1.png", 0.08, 5, 16),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer07_Stars_2.png", 0.12, 8, 13),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer06_Stars_3.png", 0.18, 12, 10),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer05_Castle.png", 0.45),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer04_Path.png", 1.0),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer03_Clouds_3.png", 0.2, 26, 12),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer02_Clouds_2.png", 0.38, 32, 10),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer01_Clouds_1.png", 0.65, 36, 8),
        ),
    ),
)
