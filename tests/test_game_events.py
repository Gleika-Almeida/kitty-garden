"""Unit tests for game events and state transitions."""

import unittest
from unittest.mock import patch

import pygame

from game.game import Game
from game.game_state import GameState


class TestGameEvents(unittest.TestCase):
    """Tests keyboard events and application transitions."""

    def setUp(self) -> None:
        # Cria uma instância independente para cada teste
        self.game = Game()

    def _simulate_key(self, key: int) -> None:
        """Simulates a keyboard event."""

        # Cria um evento de teclado simulado
        event = pygame.event.Event(
            pygame.KEYDOWN,
            key=key
        )

        # Substitui temporariamente a fila de eventos
        with patch(
            "game.game.pygame.event.get",
            return_value=[event]
        ):
            self.game.handle_events()

    def _simulate_quit(self) -> None:
        """Simulates a window close event."""

        # Cria um evento de encerramento
        event = pygame.event.Event(pygame.QUIT)

        # Simula o recebimento do evento
        with patch(
            "game.game.pygame.event.get",
            return_value=[event]
        ):
            self.game.handle_events()

    def test_enter_starts_game_from_menu(self) -> None:
        # Simula o pressionamento de Enter
        self._simulate_key(pygame.K_RETURN)

        self.assertEqual(
            self.game.state,
            GameState.PLAYING
        )

    def test_enter_does_not_restart_playing(self) -> None:
        # Prepara o estado inicial
        self.game.change_state(GameState.PLAYING)

        # Verifica se Enter mantém o estado atual
        self._simulate_key(pygame.K_RETURN)

        self.assertEqual(
            self.game.state,
            GameState.PLAYING
        )

    def test_escape_pauses_game(self) -> None:
        self.game.change_state(GameState.PLAYING)

        # Simula a tecla Esc durante a partida
        self._simulate_key(pygame.K_ESCAPE)

        self.assertEqual(
            self.game.state,
            GameState.PAUSED
        )

    def test_escape_resumes_game(self) -> None:
        self.game.change_state(GameState.PAUSED)

        # Simula a retomada da partida
        self._simulate_key(pygame.K_ESCAPE)

        self.assertEqual(
            self.game.state,
            GameState.PLAYING
        )

    def test_escape_does_not_change_menu(self) -> None:
        # Esc não deve alterar o estado MENU
        self._simulate_key(pygame.K_ESCAPE)

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_m_returns_from_playing_to_menu(self) -> None:
        self.game.change_state(GameState.PLAYING)

        # Simula o retorno ao menu
        self._simulate_key(pygame.K_m)

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_m_returns_from_paused_to_menu(self) -> None:
        self.game.change_state(GameState.PAUSED)

        # Simula o retorno ao menu durante a pausa
        self._simulate_key(pygame.K_m)

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_quit_from_menu(self) -> None:
        # Simula uma aplicação em execução
        self.game._running = True

        self._simulate_quit()

        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )

    def test_quit_from_playing(self) -> None:
        self.game.change_state(GameState.PLAYING)
        self.game._running = True

        self._simulate_quit()

        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )

    def test_quit_from_paused(self) -> None:
        self.game.change_state(GameState.PAUSED)
        self.game._running = True

        self._simulate_quit()

        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )

    def test_unknown_key_does_not_change_state(self) -> None:
        # Simula uma tecla sem comportamento definido
        self._simulate_key(pygame.K_F12)

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_keyup_event_is_ignored(self) -> None:
        # Simula a liberação da tecla Enter
        event = pygame.event.Event(
            pygame.KEYUP,
            key=pygame.K_RETURN
        )

        with patch(
            "game.game.pygame.event.get",
            return_value=[event]
        ):
            self.game.handle_events()

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_empty_event_queue(self) -> None:
        # Simula uma fila sem eventos
        with patch(
            "game.game.pygame.event.get",
            return_value=[]
        ) as mock_events:

            self.game.handle_events()

            mock_events.assert_called_once_with()

        self.assertEqual(
            self.game.state,
            GameState.MENU
        )

    def test_quit_stops_remaining_event_processing(self) -> None:
        self.game._running = True

        # Simula dois eventos consecutivos
        events = [
            pygame.event.Event(pygame.QUIT),
            pygame.event.Event(
                pygame.KEYDOWN,
                key=pygame.K_RETURN
            )
        ]

        with patch(
            "game.game.pygame.event.get",
            return_value=events
        ):
            with patch.object(
                self.game,
                "_handle_keyboard_event"
            ) as mock_keyboard:

                self.game.handle_events()

                # Nenhum evento de teclado deve ser
                # processado após a solicitação de saída
                mock_keyboard.assert_not_called()

        self.assertFalse(self.game.running)

        self.assertEqual(
            self.game.state,
            GameState.EXIT
        )


if __name__ == "__main__":
    unittest.main()