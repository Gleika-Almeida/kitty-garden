"""Manages the application lifecycle."""

from game.game_state import GameState
from game.settings import GAME_TITLE


class Game:
    """Main controller of the Kitty Garden application."""

    def __init__(self) -> None:
        # Inicializa os atributos internos do jogo
        self._running: bool = False
        self._state: GameState = GameState.MENU

    @property
    def state(self) -> GameState:
        """Returns the current game state."""
        return self._state

    @property
    def running(self) -> bool:
        """Indicates whether the game is running."""
        return self._running

    def run(self) -> None:
        """Starts the application."""
        self._running = True

        print(f"Starting {GAME_TITLE}...")
        print(f"Current state: {self._state.name}")
        print("Game core initialized successfully.")

    def change_state(self, state: GameState) -> None:
        """Changes the current game state."""
        self._state = state

    def quit(self) -> None:
        """Terminates the application."""
        self.change_state(GameState.EXIT)
        self._running = False

        print("Game closed successfully.")