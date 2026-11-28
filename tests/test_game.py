"""Unit tests for the Game class."""

import unittest

from game.game import Game
from game.game_state import GameState


class TestGame(unittest.TestCase):
    """Tests the initial game lifecycle."""

    def setUp(self) -> None:
        # Cria uma nova instância antes de cada teste
        self.game = Game()

    def test_initial_state(self) -> None:
        # Verifica o estado inicial do jogo
        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_initial_running_status(self) -> None:
        # Verifica se o jogo começa desativado
        self.assertFalse(self.game.running)

    def test_run_starts_game(self) -> None:
        # Inicia o jogo
        self.game.run()

        # Verifica se está em execução
        self.assertTrue(self.game.running)

    def test_change_state(self) -> None:
        # Altera o estado do jogo
        self.game.change_state(GameState.PLAYING)

        # Verifica o novo estado
        self.assertEqual(
            self.game.state,
            GameState.PLAYING
        )

    def test_quit_stops_game(self) -> None:
        # Inicia e encerra o jogo
        self.game.run()
        self.game.quit()

        # Verifica o encerramento
        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )


if __name__ == "__main__":
    unittest.main()