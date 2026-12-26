"""Immutable configuration for playable garden scenarios."""

from dataclasses import dataclass
from pathlib import Path

from game.settings import (
    ENCHANTED_GARDEN_DIR,
    SWEET_GARDEN_DIR,
    STARLIGHT_KINGDOM_DIR,
    GROUND_Y,
)


@dataclass(frozen=True)
class LayerSpec:
    """Defines the image and movement of one background layer."""

    path: Path
    player_shift: float = 0.0
    drift_amplitude: float = 0.0
    drift_period: float = 16.0


@dataclass(frozen=True)
class Scenario:
    """Defines the visual environment and entity placement for a round."""

    name: str
    background_path: Path
    butterfly_positions: tuple[tuple[int, int], ...]
    obstacle_positions: tuple[int, ...]
    layers: tuple[LayerSpec, ...] = ()


# Cada jardim mantém dez borboletas, dois arbustos e a mesma física.
# As alturas são relativas ao chão para preservar a jogabilidade.
DEFAULT_SCENARIOS: tuple[Scenario, ...] = (
    Scenario(
        name="Enchanted Garden",
        background_path=ENCHANTED_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (190, GROUND_Y - 40),
            (260, GROUND_Y - 105),
            (330, GROUND_Y - 40),
            (400, GROUND_Y - 115),
            (470, GROUND_Y - 40),
            (540, GROUND_Y - 115),
            (610, GROUND_Y - 40),
            (680, GROUND_Y - 105),
            (750, GROUND_Y - 40),
            (850, GROUND_Y - 105),
        ),
        obstacle_positions=(300, 650),
        # Camadas em ordem de profundidade: céu primeiro.
        layers=(
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer07_Sky.png"),
            LayerSpec(
                ENCHANTED_GARDEN_DIR / "layer06_Rocks.png",
                player_shift=10
            ),
            LayerSpec(
                ENCHANTED_GARDEN_DIR / "layer05_Hills.png",
                player_shift=18,
                drift_amplitude=5,
                drift_period=18
            ),
            LayerSpec(
                ENCHANTED_GARDEN_DIR / "layer04_Clouds.png",
                player_shift=10,
                drift_amplitude=32,
                drift_period=9
            ),
            LayerSpec(
                ENCHANTED_GARDEN_DIR / "layer03_Hills_Castle.png",
                player_shift=24,
                drift_amplitude=4,
                drift_period=20
            ),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer02_Trees_rocks.png"),
            LayerSpec(ENCHANTED_GARDEN_DIR / "layer01_Ground.png"),
        ),
    ),
    Scenario(
        name="Sweet Garden",
        background_path=SWEET_GARDEN_DIR / "background.png",
        butterfly_positions=(
            (180, GROUND_Y - 40),
            (250, GROUND_Y - 65),
            (320, GROUND_Y - 105),
            (390, GROUND_Y - 40),
            (460, GROUND_Y - 65),
            (530, GROUND_Y - 105),
            (600, GROUND_Y - 40),
            (680, GROUND_Y - 105),
            (760, GROUND_Y - 65),
            (850, GROUND_Y - 40),
        ),
        obstacle_positions=(350, 710),
        # Camadas em ordem de profundidade: céu primeiro.
        layers=(
            LayerSpec(SWEET_GARDEN_DIR / "layer06_sky.png"),
            LayerSpec(
                SWEET_GARDEN_DIR / "layer05_rocks.png",
                player_shift=14
            ),
            LayerSpec(
                SWEET_GARDEN_DIR / "layer04_clouds.png",
                player_shift=12,
                drift_amplitude=34,
                drift_period=9
            ),
            LayerSpec(
                SWEET_GARDEN_DIR / "layer03_trees.png",
                player_shift=24,
                drift_amplitude=5,
                drift_period=16
            ),
            LayerSpec(SWEET_GARDEN_DIR / "layer02_cake.png"),
            LayerSpec(SWEET_GARDEN_DIR / "layer01_ground.png"),
        ),
    ),
    Scenario(
        name="Starlight Kingdom",
        background_path=STARLIGHT_KINGDOM_DIR / "background.png",
        butterfly_positions=(
            (190, GROUND_Y - 65),
            (260, GROUND_Y - 105),
            (330, GROUND_Y - 40),
            (410, GROUND_Y - 115),
            (480, GROUND_Y - 65),
            (550, GROUND_Y - 40),
            (620, GROUND_Y - 115),
            (700, GROUND_Y - 105),
            (780, GROUND_Y - 40),
            (860, GROUND_Y - 115),
        ),
        obstacle_positions=(280, 690),
        # Camadas em ordem de profundidade: céu primeiro.
        layers=(
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer09_Sky.png"),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer08_Stars_1.png",
                player_shift=5,
                drift_amplitude=5,
                drift_period=16
            ),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer07_Stars_2.png",
                player_shift=8,
                drift_amplitude=8,
                drift_period=13
            ),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer06_Stars_3.png",
                player_shift=12,
                drift_amplitude=12,
                drift_period=10
            ),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer05_Castle.png",
                player_shift=22
            ),
            LayerSpec(STARLIGHT_KINGDOM_DIR / "layer04_Path.png"),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer03_Clouds_3.png",
                player_shift=10,
                drift_amplitude=26,
                drift_period=12
            ),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer02_Clouds_2.png",
                player_shift=18,
                drift_amplitude=32,
                drift_period=10
            ),
            LayerSpec(
                STARLIGHT_KINGDOM_DIR / "layer01_Clouds_1.png",
                player_shift=24,
                drift_amplitude=36,
                drift_period=8
            ),
        ),
    ),
)
