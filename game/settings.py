"""Global configuration for Kitty Garden."""

from pathlib import Path
from typing import Final

# Configurações da janela
GAME_TITLE: Final[str] = "Kitty Garden"
WINDOW_WIDTH: Final[int] = 960
WINDOW_HEIGHT: Final[int] = 540

# Cada fase possui três larguras de janela para exploração horizontal.
WORLD_WIDTH: Final[int] = WINDOW_WIDTH * 3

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

# Configurações de tipografia
TITLE_FONT_SIZE: Final[int] = 64
SUBTITLE_FONT_SIZE: Final[int] = 32
BODY_FONT_SIZE: Final[int] = 24

# Configurações de depuração
SHOW_FPS: Final[bool] = True

# Intervalo máximo de atualização em segundos
MAX_DELTA_TIME: Final[float] = 0.1

# ==================================================
# Asset paths
# ==================================================

# Diretório raiz do projeto
BASE_DIR: Final[Path] = Path(__file__).resolve().parent.parent

# Diretório principal dos recursos
ASSETS_DIR: Final[Path] = BASE_DIR / "assets"

# Recursos públicos e locais
PUBLIC_ASSETS_DIR: Final[Path] = ASSETS_DIR / "public"
LOCAL_ASSETS_DIR: Final[Path] = ASSETS_DIR / "local"

# Diretórios de imagens
PUBLIC_IMAGES_DIR: Final[Path] = PUBLIC_ASSETS_DIR / "images"
LOCAL_IMAGES_DIR: Final[Path] = LOCAL_ASSETS_DIR / "images"

# Recursos gráficos públicos
BACKGROUNDS_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "backgrounds"
CHARACTERS_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "characters"
COLLECTIBLES_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "collectibles"
OBSTACLES_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "obstacles"
TILESETS_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "tilesets"
UI_DIR: Final[Path] = PUBLIC_IMAGES_DIR / "ui"

# Recursos gráficos locais
LOCAL_CHARACTERS_DIR: Final[Path] = LOCAL_IMAGES_DIR / "characters"
LOCAL_DECORATIONS_DIR: Final[Path] = LOCAL_IMAGES_DIR / "decorations"
LOCAL_BACKGROUNDS_DIR: Final[Path] = LOCAL_IMAGES_DIR / "backgrounds"
LOCAL_TILESETS_DIR: Final[Path] = LOCAL_IMAGES_DIR / "tilesets"
OBSTACLE_IMAGE_PATH: Final[Path] = OBSTACLES_DIR / "bush.png"

# Recursos de tipografia
FONTS_DIR: Final[Path] = PUBLIC_ASSETS_DIR / "fonts"

# ==================================================
# Custom typography
# ==================================================

# Fontes utilizadas na interface
TITLE_FONT_PATH: Final[Path] = FONTS_DIR / "fredoka.ttf"
BODY_FONT_PATH: Final[Path] = FONTS_DIR / "nunito.ttf"

# Recursos de áudio
AUDIO_DIR: Final[Path] = PUBLIC_ASSETS_DIR / "audio"
MUSIC_DIR: Final[Path] = AUDIO_DIR / "music"
SFX_DIR: Final[Path] = AUDIO_DIR / "sfx"

# Licenças dos recursos externos
LICENSES_DIR: Final[Path] = PUBLIC_ASSETS_DIR / "licenses"

# ==================================================
# Gameplay configuration
# ==================================================

# Configurações do terreno
GROUND_Y: Final[int] = 430
GROUND_HEIGHT: Final[int] = WINDOW_HEIGHT - GROUND_Y

# Dimensões físicas do personagem (hitbox)
PLAYER_WIDTH: Final[int] = 64
PLAYER_HEIGHT: Final[int] = 60

# Dimensões visuais do personagem
PLAYER_SPRITE_SIZE: Final[tuple[int, int]] = (96, 96)

# Posição inicial do personagem
PLAYER_START_X: Final[int] = 100

# Configurações de movimento e física
PLAYER_SPEED: Final[float] = 260.0
GRAVITY: Final[float] = 1500.0
JUMP_SPEED: Final[float] = 600.0

# ==================================================
# Character assets
# ==================================================

# Diretório principal do personagem
KITTY_DIR: Final[Path] = CHARACTERS_DIR / "kitty"

# Diretórios das animações
KITTY_IDLE_DIR: Final[Path] = KITTY_DIR / "idle"
KITTY_RUN_DIR: Final[Path] = KITTY_DIR / "run"
KITTY_JUMP_DIR: Final[Path] = KITTY_DIR / "jump"
KITTY_FALL_DIR: Final[Path] = KITTY_DIR / "fall"
KITTY_HURT_DIR: Final[Path] = KITTY_DIR / "hurt"
KITTY_DEAD_DIR: Final[Path] = KITTY_DIR / "dead"

# Imagem inicial do personagem
PLAYER_IMAGE_PATH: Final[Path] = (
    KITTY_IDLE_DIR / "idle1.png"
)

# ==================================================
# Background assets
# ==================================================

# Diretórios dos cenários
ENCHANTED_GARDEN_DIR: Final[Path] = (
    BACKGROUNDS_DIR / "enchanted_garden"
)

SWEET_GARDEN_DIR: Final[Path] = (
    BACKGROUNDS_DIR / "sweet_garden"
)

STARLIGHT_KINGDOM_DIR: Final[Path] = (
    BACKGROUNDS_DIR / "starlight_kingdom"
)

# Cenário inicial da partida
BACKGROUND_IMAGE_PATH: Final[Path] = (
    ENCHANTED_GARDEN_DIR / "background.png"
)

# ==================================================
# Database configuration
# ==================================================

# Diretório de armazenamento dos dados
DATA_DIR: Final[Path] = BASE_DIR / "data"

# Caminho do banco de dados SQLite
DATABASE_PATH: Final[Path] = DATA_DIR / "kitty_garden.db"
