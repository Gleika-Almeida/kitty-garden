"""Visual theme for the Kitty Garden user interface."""

from typing import Final


class Theme:
    """Centralizes the visual identity of the game."""

    # ==================================================
    # Color palette
    # ==================================================

    CREAM: Final = (255, 241, 214)
    CHOCOLATE_BROWN: Final = (80, 51, 38)

    BLOSSOM_PINK: Final = (234, 177, 189)
    HONEY_GOLD: Final = (242, 209, 124)

    FOREST_GREEN: Final = (73, 107, 82)
    SAGE_GREEN: Final = (157, 187, 154)

    VICTORY_GREEN: Final = (67, 139, 66)
    SOFT_CORAL: Final = (237, 146, 149)

    LAVENDER: Final = (198, 183, 219)

    WHITE: Final = (255, 255, 255)

    # ==================================================
    # Interface colors
    # ==================================================

    TEXT_PRIMARY: Final = CHOCOLATE_BROWN
    TEXT_LIGHT: Final = CREAM

    BUTTON_DEFAULT: Final = CREAM
    BUTTON_HOVER: Final = HONEY_GOLD
    BUTTON_PRESSED: Final = BLOSSOM_PINK

    BUTTON_BORDER: Final = CHOCOLATE_BROWN
    PANEL_BACKGROUND: Final = CREAM
    PANEL_BORDER: Final = CHOCOLATE_BROWN

    SHADOW_COLOR: Final = (40, 30, 20, 90)

    # ==================================================
    # Typography
    # ==================================================

    TITLE_SIZE: Final = 64
    SUBTITLE_SIZE: Final = 30
    BODY_SIZE: Final = 24
    BUTTON_TEXT_SIZE: Final = 26
    SMALL_TEXT_SIZE: Final = 18

    TITLE_OUTLINE_WIDTH: Final = 4

    # ==================================================
    # Component dimensions
    # ==================================================

    BUTTON_WIDTH: Final = 420
    BUTTON_HEIGHT: Final = 54

    BUTTON_RADIUS: Final = 24
    BUTTON_BORDER_WIDTH: Final = 3

    PANEL_RADIUS: Final = 24
    PANEL_BORDER_WIDTH: Final = 3
    PANEL_PADDING: Final = 20

    SHADOW_OFFSET: Final = 5

    SPACING_SMALL: Final = 8
    SPACING_MEDIUM: Final = 16
    SPACING_LARGE: Final = 24

    # ==================================================
    # Animation configuration
    # ==================================================

    BUTTON_ANIMATION_SPEED: Final = 12.0