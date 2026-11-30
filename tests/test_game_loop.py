"""Unit tests for the main game loop and time management."""

import unittest
from unittest.mock import Mock, patch, call

from game.game import Game
from game.game_state import GameState

from game.settings import (
    GAME_TITLE,
    WINDOW_SIZE,
    FPS,
    MAX_DELTA_TIME,
    TITLE_FONT_SIZE,
    SUBTITLE_FONT_SIZE,
    BODY_FONT_SIZE,
)


class TestGameLoop(unittest.TestCase):
    """Tests game initialization, loop execution and delta time."""

    def setUp(self) -> None:
        # Cria uma instância independente para cada teste
        self.game = Game()

        # Cria um relógio simulado
        self.clock = Mock()

        # Simula um intervalo de 16 milissegundos
        self.clock.tick.return_value = 16

        # Injeta o relógio simulado na aplicação
        self.game._clock = self.clock

    def _run_single_frame(self, milliseconds: int) -> None:
        """Runs one complete frame before requesting exit."""

        # Configura o intervalo retornado pelo relógio
        self.clock.tick.return_value = milliseconds

        # Controla o encerramento do Game Loop
        with patch.object(
            self.game,
            "_initialize"
        ):
            with patch.object(
                self.game,
                "handle_events",
                side_effect=[
                    None,
                    self.game.request_exit
                ]
            ) as mock_events:

                # A primeira chamada permite executar um quadro.
                # A segunda solicita o encerramento.
                mock_events.side_effect = [
                    None,
                    None
                ]

                def controlled_events() -> None:
                    # Encerra na segunda iteração
                    if mock_events.call_count >= 2:
                        self.game.request_exit()

                mock_events.side_effect = controlled_events

                self.game.run()

    @patch.object(Game, "_get_font_path", return_value=None)
    def test_initialize_graphical_resources(
            self,
            mock_font_path
    ) -> None:
        # Simula as dependências gráficas do Pygame
        with patch("game.game.pygame.init") as mock_init, \
                patch("game.game.pygame.display.set_mode") as mock_display, \
                patch("game.game.pygame.display.set_caption") as mock_caption, \
                patch("game.game.pygame.time.Clock") as mock_clock, \
                patch("game.game.pygame.font.Font") as mock_font:

            # Configura três objetos de fonte independentes
            title_font = Mock()
            subtitle_font = Mock()
            body_font = Mock()

            mock_font.side_effect = [
                title_font,
                subtitle_font,
                body_font
            ]

            # Executa a inicialização real da classe
            self.game._initialize()

            # Verifica a inicialização do Pygame
            mock_init.assert_called_once_with()

            # Verifica a criação da janela
            mock_display.assert_called_once_with(WINDOW_SIZE)

            # Verifica o título
            mock_caption.assert_called_once_with(GAME_TITLE)

            # Verifica a criação do relógio
            mock_clock.assert_called_once_with()

            # Verifica as configurações das fontes
            self.assertEqual(
                mock_font.call_args_list,
                [
                    call(None, TITLE_FONT_SIZE),
                    call(None, SUBTITLE_FONT_SIZE),
                    call(None, BODY_FONT_SIZE)
                ]
            )

            # Verifica as referências armazenadas
            self.assertIs(
                self.game._window,
                mock_display.return_value
            )

            self.assertIs(
                self.game._clock,
                mock_clock.return_value
            )

            self.assertIs(
                self.game._title_font,
                title_font
            )

            self.assertIs(
                self.game._subtitle_font,
                subtitle_font
            )

            self.assertIs(
                self.game._body_font,
                body_font
            )

    def test_run_initializes_only_once(self) -> None:
        # Teste de regressão contra inicialização duplicada
        with patch.object(
            self.game,
            "_initialize"
        ) as mock_initialize:

            with patch.object(
                self.game,
                "handle_events",
                side_effect=self.game.request_exit
            ):
                self.game.run()

            # A inicialização deve ocorrer somente uma vez
            mock_initialize.assert_called_once_with()

        self.assertFalse(self.game.running)
        self.assertEqual(self.game.state, GameState.EXIT)

    def test_delta_time_conversion(self) -> None:
        # Verifica a conversão de milissegundos para segundos
        with patch.object(
            self.game,
            "update"
        ) as mock_update, patch.object(
            self.game,
            "draw"
        ):
            self._run_single_frame(16)

            mock_update.assert_called_once_with(0.016)

    def test_delta_time_is_limited(self) -> None:
        # Simula um intervalo excessivo de 500 ms
        with patch.object(
            self.game,
            "update"
        ) as mock_update, patch.object(
            self.game,
            "draw"
        ):
            self._run_single_frame(500)

            # O intervalo não deve ultrapassar o limite
            mock_update.assert_called_once_with(
                MAX_DELTA_TIME
            )

    def test_delta_time_preserves_valid_values(self) -> None:
        # Simula um intervalo válido de 50 ms
        with patch.object(
            self.game,
            "update"
        ) as mock_update, patch.object(
            self.game,
            "draw"
        ):
            self._run_single_frame(50)

            mock_update.assert_called_once_with(0.05)

    def test_game_loop_respects_fps_configuration(self) -> None:
        # Simula uma solicitação imediata de saída
        with patch.object(
            self.game,
            "_initialize"
        ):
            with patch.object(
                self.game,
                "handle_events",
                side_effect=self.game.request_exit
            ):
                self.game.run()

        # Verifica o argumento fornecido ao relógio
        self.clock.tick.assert_called_once_with(FPS)

    def test_update_is_not_called_after_exit(self) -> None:
        # Solicita o encerramento durante os eventos
        with patch.object(
            self.game,
            "_initialize"
        ), patch.object(
            self.game,
            "handle_events",
            side_effect=self.game.request_exit
        ), patch.object(
            self.game,
            "update"
        ) as mock_update:

            self.game.run()

            # Não deve atualizar depois da saída
            mock_update.assert_not_called()

    def test_draw_is_not_called_after_exit(self) -> None:
        # Solicita o encerramento durante os eventos
        with patch.object(
            self.game,
            "_initialize"
        ), patch.object(
            self.game,
            "handle_events",
            side_effect=self.game.request_exit
        ), patch.object(
            self.game,
            "draw"
        ) as mock_draw:

            self.game.run()

            # Não deve renderizar depois da saída
            mock_draw.assert_not_called()

    def test_game_loop_execution_order(self) -> None:
        # Registra a ordem de execução dos métodos
        execution_order = []

        def handle_events() -> None:
            execution_order.append("events")

            # Encerra na segunda iteração
            if execution_order.count("events") >= 2:
                self.game.request_exit()

        def update(dt: float) -> None:
            execution_order.append("update")

        def draw() -> None:
            execution_order.append("draw")

        with patch.object(
            self.game,
            "_initialize"
        ), patch.object(
            self.game,
            "handle_events",
            side_effect=handle_events
        ), patch.object(
            self.game,
            "update",
            side_effect=update
        ), patch.object(
            self.game,
            "draw",
            side_effect=draw
        ):
            self.game.run()

        # Verifica a sequência do Game Loop
        self.assertEqual(
            execution_order,
            [
                "events",
                "update",
                "draw",
                "events"
            ]
        )

    def test_game_loop_processes_multiple_frames(self) -> None:
        # Simula diferentes intervalos de tempo
        self.clock.tick.side_effect = [
            16,
            32,
            50
        ]

        # Controla três iterações do Game Loop
        with patch.object(
            self.game,
            "_initialize"
        ), patch.object(
            self.game,
            "update"
        ) as mock_update, patch.object(
            self.game,
            "draw"
        ) as mock_draw:

            event_count = 0

            def handle_events() -> None:
                nonlocal event_count

                event_count += 1

                # Encerra antes da atualização do terceiro quadro
                if event_count >= 3:
                    self.game.request_exit()

            with patch.object(
                self.game,
                "handle_events",
                side_effect=handle_events
            ):
                self.game.run()

            # Somente dois quadros devem ser atualizados
            self.assertEqual(
                mock_update.call_args_list,
                [
                    call(0.016),
                    call(0.032)
                ]
            )

            # Somente dois quadros devem ser renderizados
            self.assertEqual(mock_draw.call_count, 2)

            # O relógio é consultado nas três iterações
            self.assertEqual(self.clock.tick.call_count, 3)

    def test_run_raises_error_without_clock(self) -> None:
        # Simula uma inicialização incompleta
        self.game._clock = None

        with patch.object(
            self.game,
            "_initialize"
        ):
            # Verifica a exceção esperada
            with self.assertRaisesRegex(
                RuntimeError,
                "Game clock was not initialized."
            ):
                self.game.run()

        self.assertFalse(self.game.running)


if __name__ == "__main__":
    unittest.main()