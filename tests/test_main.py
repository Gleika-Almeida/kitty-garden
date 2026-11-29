"""Unit tests for the application entry point."""

import unittest
from unittest.mock import patch, call

from main import main


class TestMain(unittest.TestCase):
    """Tests application execution and exception handling."""

    @patch("main.Game")
    def test_main_creates_game_instance(self, mock_game_class) -> None:
        # Executa o ponto de entrada da aplicação
        main()

        # Verifica se apenas uma instância foi criada
        mock_game_class.assert_called_once_with()

    @patch("main.Game")
    def test_main_runs_game_once(self, mock_game_class) -> None:
        # Obtém a instância simulada da classe Game
        mock_game = mock_game_class.return_value

        # Executa a aplicação
        main()

        # Verifica se o Game Loop foi iniciado apenas uma vez
        mock_game.run.assert_called_once_with()

    @patch("main.Game")
    def test_main_quits_after_normal_execution(
        self,
        mock_game_class
    ) -> None:
        # Obtém a instância simulada
        mock_game = mock_game_class.return_value

        # Simula uma execução normal
        main()

        # Verifica a liberação dos recursos
        mock_game.quit.assert_called_once_with()

    @patch("main.Game")
    def test_main_execution_order(self, mock_game_class) -> None:
        # Obtém a instância simulada
        mock_game = mock_game_class.return_value

        # Executa o ponto de entrada
        main()

        # Verifica a ordem de execução dos métodos
        self.assertEqual(
            mock_game.method_calls,
            [
                call.run(),
                call.quit()
            ]
        )

    @patch("main.Game")
    def test_main_handles_keyboard_interrupt(
        self,
        mock_game_class
    ) -> None:
        # Obtém a instância simulada
        mock_game = mock_game_class.return_value

        # Simula uma interrupção pelo usuário
        mock_game.run.side_effect = KeyboardInterrupt

        # Intercepta a mensagem exibida no terminal
        with patch("builtins.print") as mock_print:

            main()

            # Verifica a mensagem de interrupção
            mock_print.assert_called_once_with(
                "\nGame interrupted by the user."
            )

        # Verifica se o jogo foi encerrado corretamente
        mock_game.run.assert_called_once_with()
        mock_game.quit.assert_called_once_with()

    @patch("main.Game")
    def test_main_quits_after_runtime_error(
        self,
        mock_game_class
    ) -> None:
        # Obtém a instância simulada
        mock_game = mock_game_class.return_value

        # Simula um erro inesperado durante a execução
        mock_game.run.side_effect = RuntimeError(
            "Unexpected runtime error"
        )

        # Verifica se a exceção continua sendo propagada
        with self.assertRaisesRegex(
            RuntimeError,
            "Unexpected runtime error"
        ):
            main()

        # Verifica se os recursos foram liberados
        mock_game.quit.assert_called_once_with()

    @patch("main.Game")
    def test_main_quits_after_value_error(
        self,
        mock_game_class
    ) -> None:
        # Obtém a instância simulada
        mock_game = mock_game_class.return_value

        # Simula um erro relacionado a um valor inválido
        mock_game.run.side_effect = ValueError(
            "Invalid game configuration"
        )

        # Verifica se a exceção continua sendo propagada
        with self.assertRaisesRegex(
            ValueError,
            "Invalid game configuration"
        ):
            main()

        # Garante a execução da rotina de limpeza
        mock_game.quit.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()