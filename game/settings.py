"""Global configuration for Kitty Garden."""

from typing import Final

# Configurações da janela
GAME_TITLE: Final[str] = "Kitty Garden"
WINDOW_WIDTH: Final[int] = 960
WINDOW_HEIGHT: Final[int] = 540

WINDOW_SIZE: Final[tuple[int, int]] = (
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)

# Configurações de desempenho
FPS: Final[int] = 60

# Paleta de cores
SAGE_GREEN: Final[tuple[int, int, int]] = (157, 187, 154)
FOREST_GREEN: Final[tuple[int, int, int]] = (73, 107, 82)
CREAM: Final[tuple[int, int, int]] = (255, 241, 214)
BLOSSOM_PINK: Final[tuple[int, int, int]] = (234, 177, 189)
LAVENDER: Final[tuple[int, int, int]] = (198, 183, 219)
SKY_BLUE: Final[tuple[int, int, int]] = (185, 220, 235)
HONEY_YELLOW: Final[tuple[int, int, int]] = (242, 209, 124)