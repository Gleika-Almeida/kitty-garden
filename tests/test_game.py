"""Unit tests for the Game lifecycle."""

import unittest
from unittest.mock import Mock, patch

from game.game import Game
from game.game_state import GameState


class TestGame(unittest.TestCase):
    """Tests the application lifecycle and state management."""

    def setUp(self) -> None:
        # Cria uma instância independente para cada teste
        self.game = Game()

    def test_initial_state(self) -> None:
        # Verifica o estado inicial da aplicação
        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_initial_running_status(self) -> None:
        # Verifica se o jogo começa desativado
        self.assertFalse(self.game.running)

    @patch("game.game.pygame.init")
    def test_constructor_does_not_initialize_pygame(
        self,
        mock_init: Mock
    ) -> None:
        # Cria uma nova instância com o pygame simulado
        game = Game()

        # O construtor não deve inicializar o pygame
        mock_init.assert_not_called()

        self.assertFalse(game.running)

    def test_change_state(self) -> None:
        # Altera o estado da aplicação
        self.game.change_state(GameState.PLAYING)

        # Verifica o estado obtido
        self.assertEqual(
            self.game.state,
            GameState.PLAYING
        )

    def test_request_exit_stops_game(self) -> None:
        # Simula uma aplicação em execução
        self.game._running = True

        # Solicita o encerramento
        self.game.request_exit()

        # Verifica o encerramento do laço
        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )

    @patch("game.game.pygame.quit")
    def test_request_exit_does_not_release_resources(
        self,
        mock_quit: Mock
    ) -> None:
        # Solicita o encerramento
        self.game.request_exit()

        # A liberação dos recursos ainda não deve ocorrer
        mock_quit.assert_not_called()

    @patch("game.game.pygame.quit")
    def test_quit_stops_game(
        self,
        mock_quit: Mock
    ) -> None:
        # Simula uma aplicação em execução
        self.game._running = True

        # Executa o encerramento completo
        self.game.quit()

        # Verifica o estado final
        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )

        # Verifica se o pygame foi encerrado
        mock_quit.assert_called_once_with()

    @patch("game.game.pygame.quit")
    def test_quit_releases_resources(
        self,
        mock_quit: Mock
    ) -> None:
        # Simula os recursos utilizados pelo jogo
        self.game._window = Mock()
        self.game._clock = Mock()
        self.game._title_font = Mock()
        self.game._subtitle_font = Mock()
        self.game._body_font = Mock()

        # Executa o encerramento
        self.game.quit()

        # Verifica se as referências foram removidas
        self.assertIsNone(self.game._window)
        self.assertIsNone(self.game._clock)
        self.assertIsNone(self.game._title_font)
        self.assertIsNone(self.game._subtitle_font)
        self.assertIsNone(self.game._body_font)

        mock_quit.assert_called_once_with()

    def test_redundant_state_transition(self) -> None:
        # Simula o print para verificar a ausência de registros
        with patch("builtins.print") as mock_print:

            self.game.change_state(GameState.MENU)

            mock_print.assert_not_called()

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )


if __name__ == "__main__":
    unittest.main()