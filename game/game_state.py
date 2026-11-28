"""Defines the available game states."""

from enum import Enum, auto


class GameState(Enum):
    """Represents the lifecycle states of the game."""

    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    VICTORY = auto()
    DEFEAT = auto()
    SCORES = auto()
    EXIT = auto()