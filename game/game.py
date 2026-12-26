from collections.abc import Callable
from pathlib import Path
import sqlite3

import pygame

from game.ui.screens.result_screen import ResultScreen
from game.ui.screens.pause_screen import PauseScreen
from game.asset_manager import AssetManager
from game.audio_manager import AudioManager
from game.game_state import GameState
from game.level import Level
from game.scenarios.scenario_manager import ScenarioManager
from game.database.score_repository import ScoreRepository
from game.ui.screens.main_menu_screen import MainMenuScreen
from game.ui.screens.ranking_screen import RankingScreen


from game.settings import (
    GAME_TITLE,
    WINDOW_SIZE,
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    FPS,
    SAGE_GREEN,
    FOREST_GREEN,
    SKY_BLUE,
    LAVENDER,
    CREAM,
    HONEY_YELLOW,
    TITLE_FONT_SIZE,
    SUBTITLE_FONT_SIZE,
    BODY_FONT_SIZE,
    TITLE_FONT_PATH,
    BODY_FONT_PATH,
    SHOW_FPS,
    MAX_DELTA_TIME,
)


class Game:
    """Coordinates the game lifecycle and states."""

    def __init__(self) -> None:

        # Ciclo de vida
        self._running: bool = False
        self._state: GameState = GameState.MENU

        # Recursos gráficos
        self._window: pygame.Surface | None = None
        self._clock: pygame.time.Clock | None = None

        # Gerenciamento de assets
        self._asset_manager = AssetManager()

        # Gerenciamento de áudio
        self._audio_manager = AudioManager()

        # Gerencia a progressão contínua dos jardins
        self._scenario_manager = ScenarioManager()

        # Partida atual
        self._level: Level | None = None

        # Interface gráfica
        self._main_menu: MainMenuScreen | None = None
        self._ranking_screen: RankingScreen | None = None
        self._result_screen: ResultScreen | None = None
        self._pause_screen: PauseScreen | None = None

        # Persistência
        self._score_repository: ScoreRepository | None = None
        self._top_scores: list[tuple] = []
        self._round_saved = False
        self._database_error = False

        # Tipografia
        self._title_font: pygame.font.Font | None = None
        self._subtitle_font: pygame.font.Font | None = None
        self._body_font: pygame.font.Font | None = None

    # ==================================================
    # Properties
    # ==================================================

    @property
    def state(self) -> GameState:
        return self._state

    @property
    def running(self) -> bool:
        return self._running

    @property
    def asset_manager(self) -> AssetManager:
        return self._asset_manager

    # ==================================================
    # Initialization
    # ==================================================

    def _get_font_path(self, path: Path) -> Path | None:

        if path.is_file():
            return path

        return None

    def _initialize(self) -> None:

        pygame.init()

        self._window = pygame.display.set_mode(
            WINDOW_SIZE
        )

        pygame.display.set_caption(GAME_TITLE)

        self._clock = pygame.time.Clock()

        title_path = self._get_font_path(
            TITLE_FONT_PATH
        )

        body_path = self._get_font_path(
            BODY_FONT_PATH
        )

        self._title_font = self._asset_manager.load_font(
            title_path,
            TITLE_FONT_SIZE
        )

        self._subtitle_font = self._asset_manager.load_font(
            body_path,
            SUBTITLE_FONT_SIZE
        )

        self._body_font = self._asset_manager.load_font(
            body_path,
            BODY_FONT_SIZE
        )

    def _initialize_main_menu(self) -> None:
        """Creates the main menu when needed."""

        if self._main_menu is not None:
            return

        if (
            self._title_font is None
            or self._subtitle_font is None
            or self._body_font is None
        ):
            return

        self._main_menu = MainMenuScreen(
            asset_manager=self._asset_manager,
            title_font=self._title_font,
            subtitle_font=self._subtitle_font,
            body_font=self._body_font,
            on_start=self._with_click_sound(self._start_game),
            on_ranking=self._with_click_sound(self._open_ranking),
            on_exit=self._with_click_sound(self.request_exit)
        )


    def _initialize_result_screen(self) -> None:
        """Creates the completed round interface."""

        if self._result_screen is not None:
            return

        if (
            self._level is None
            or self._title_font is None
            or self._body_font is None
        ):
            return

        self._result_screen = ResultScreen(
            asset_manager=self._asset_manager,
            title_font=self._title_font,
            body_font=self._body_font,
            on_restart=self._with_click_sound(self._start_game),
            on_menu=self._with_click_sound(self._return_to_menu),
            victory=self._state == GameState.VICTORY,
            score=self._level.score,
            seeds=self._level.seeds,
            lives=self._level.lives,
            saved=self._round_saved
        )

    def _initialize_pause_screen(self) -> None:
        """Creates the pause interface."""

        if self._pause_screen is not None:
            return

        if (
            self._title_font is None
            or self._body_font is None
        ):
            return

        self._pause_screen = PauseScreen(
            asset_manager=self._asset_manager,
            title_font=self._title_font,
            body_font=self._body_font,
            on_resume=self._with_click_sound(self._resume_game),
            on_menu=self._with_click_sound(self._return_to_menu)
        )

    def _with_click_sound(
        self,
        action: Callable[[], None]
    ) -> Callable[[], None]:
        """Wraps a UI action with its sound effect."""

        def wrapped_action() -> None:

            # Reproduz o som apenas ao ativar uma ação da interface
            self._audio_manager.play_sound("click")

            # Preserva o comportamento original do botão
            action()

        return wrapped_action

    def _resume_game(self) -> None:
        """Resumes the current round."""

        self.change_state(GameState.PLAYING)

    # ==================================================
    # Menu actions
    # ==================================================

    def _start_game(self) -> None:
        """Starts a new round."""

        # Reinicia os dados da partida
        self._level = None
        self._round_saved = False
        self._database_error = False

        # Libera as interfaces da partida anterior
        self._result_screen = None
        self._pause_screen = None

        self.change_state(GameState.PLAYING)

    def _open_ranking(self) -> None:
        """Loads and opens the ranking screen."""

        # Consulta os dados do SQLite
        self._load_scores()

        # Inicializa a interface quando necessário
        self._initialize_ranking_screen()

        # Atualiza as pontuações exibidas
        if self._ranking_screen is not None:
            self._ranking_screen.set_scores(
                self._top_scores,
                self._database_error
            )

        self.change_state(GameState.SCORES)

    def _initialize_ranking_screen(self) -> None:
        """Initializes the ranking interface."""

        if self._ranking_screen is not None:
            return

        if (
            self._title_font is None
            or self._body_font is None
        ):
            return

        self._ranking_screen = RankingScreen(
            asset_manager=self._asset_manager,
            title_font=self._title_font,
            body_font=self._body_font,
            on_back=self._with_click_sound(self._return_to_menu)
        )

    def _return_to_menu(self) -> None:
        """Returns to the main menu."""

        self._level = None
        self._result_screen = None
        self._pause_screen = None

        self.change_state(GameState.MENU)

    # ==================================================
    # Game loop
    # ==================================================

    def run(self) -> None:

        self._initialize()

        if self._clock is None:
            raise RuntimeError(
                "Game clock was not initialized."
            )

        # Inicializa o áudio sem impedir a execução se estiver indisponível
        if self._audio_manager.initialize():
            self._audio_manager.preload_sounds()
            self._audio_manager.play_music("menu.ogg")

        self._running = True

        print(f"Starting {GAME_TITLE}...")
        print(f"Current state: {self._state.name}")

        while self._running:

            dt = self._clock.tick(FPS) / 1000.0
            dt = min(dt, MAX_DELTA_TIME)

            self.handle_events()

            if not self._running:
                break

            self.update(dt)
            self.draw()

    # ==================================================
    # Event handling
    # ==================================================

    def handle_events(self) -> None:
        """Processes game and interface events."""

        for event in pygame.event.get():

            previous_state = self._state

            # Encerramento da aplicação
            if event.type == pygame.QUIT:
                self.request_exit()
                break

            # Controle global de áudio antes dos eventos específicos de tela
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_F2
            ):
                muted = self._audio_manager.toggle_mute()
                print("Audio muted." if muted else "Audio unmuted.")
                continue

            # Menu principal
            if (
                    self._state == GameState.MENU
                    and self._main_menu is not None
            ):
                self._main_menu.handle_event(event)

            # Ranking
            elif (
                    self._state == GameState.SCORES
                    and self._ranking_screen is not None
            ):
                self._ranking_screen.handle_event(event)

            # Pausa
            elif (
                    self._state == GameState.PAUSED
                    and self._pause_screen is not None
            ):
                self._pause_screen.handle_event(event)

            # Vitória e derrota
            elif (
                    self._state in (
                    GameState.VICTORY,
                    GameState.DEFEAT
            )
                    and self._result_screen is not None
            ):
                self._result_screen.handle_event(event)

            # Controles da partida
            elif event.type == pygame.KEYDOWN:

                self._handle_keyboard_event(event)

            # Evita processar eventos da tela anterior
            if self._state != previous_state:
                break

    def _handle_keyboard_event(
        self,
        event: pygame.event.Event
    ) -> None:

        if event.key == pygame.K_RETURN:

            if self._state in (
                GameState.MENU,
                GameState.VICTORY,
                GameState.DEFEAT
            ):

                self._start_game()

        elif event.key == pygame.K_ESCAPE:

            if self._state == GameState.PLAYING:

                self.change_state(GameState.PAUSED)

            elif self._state == GameState.PAUSED:

                self.change_state(GameState.PLAYING)

            elif self._state == GameState.SCORES:

                self.change_state(GameState.MENU)

        elif event.key == pygame.K_r:

            if self._state == GameState.MENU:

                self._open_ranking()

        elif event.key == pygame.K_m:

            if self._state in (
                GameState.PLAYING,
                GameState.PAUSED,
                GameState.VICTORY,
                GameState.DEFEAT,
                GameState.SCORES
            ):

                self._level = None
                self.change_state(GameState.MENU)

    # ==================================================
    # Database management
    # ==================================================

    def _get_score_repository(self) -> ScoreRepository:

        if self._score_repository is None:

            self._score_repository = ScoreRepository()

        return self._score_repository

    def _save_round_result(self) -> None:

        if self._level is None or self._round_saved:
            return

        if not (
            self._level.victory
            or self._level.defeat
        ):
            return

        result = (
            "DEFEAT"
            if self._level.defeat
            else "VICTORY"
        )

        try:

            repository = self._get_score_repository()

            repository.save_score(
                score=self._level.score,
                seeds=self._level.seeds,
                lives=self._level.lives,
                result=result
            )

            self._round_saved = True
            self._database_error = False

            print("Round result saved successfully.")

        except (sqlite3.Error, OSError) as error:

            self._database_error = True

            print(f"Database error: {error}")

    def _load_scores(self) -> None:

        try:

            repository = self._get_score_repository()

            self._top_scores = repository.get_top_scores(
                limit=5
            )

            self._database_error = False

        except (sqlite3.Error, OSError) as error:

            self._top_scores = []
            self._database_error = True

            print(f"Database error: {error}")

    # ==================================================
    # Game update
    # ==================================================

    def update(self, dt: float) -> None:

        if self._state == GameState.MENU:

            if self._main_menu is not None:
                self._main_menu.update(dt)

        elif self._state == GameState.PLAYING:

            if self._level is None:

                scenario = self._scenario_manager.current

                self._level = Level(
                    asset_manager=self._asset_manager,
                    audio_manager=self._audio_manager,
                    scenario=scenario
                )

                print(f"Current scenario: {scenario.name}")

                self._round_saved = False

            self._level.update(dt)

            if self._level.defeat:

                self._save_round_result()
                self.change_state(GameState.DEFEAT)

            elif self._level.victory:

                self._save_round_result()

                # Prepara o próximo jardim sem modificar a rodada concluída.
                next_scenario = self._scenario_manager.advance()
                print(f"Next scenario: {next_scenario.name}")

                self.change_state(GameState.VICTORY)

    # ==================================================
    # Rendering helpers
    # ==================================================

    def _draw_text(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        position: tuple[int, int]
    ) -> None:

        if self._window is None:
            return

        text_surface = font.render(
            text,
            True,
            color
        )

        text_rect = text_surface.get_rect(
            center=position
        )

        self._window.blit(
            text_surface,
            text_rect
        )

    def _draw_fps(self) -> None:

        if (
            self._window is None
            or self._clock is None
            or self._body_font is None
        ):
            return

        fps = self._clock.get_fps()

        fps_surface = self._body_font.render(
            f"FPS: {fps:.1f}",
            True,
            FOREST_GREEN
        )

        self._window.blit(
            fps_surface,
            (15, 15)
        )

    # ==================================================
    # Ranking screen
    # ==================================================

    def _draw_scores(self) -> None:
        """Renders the customized ranking screen."""

        if self._window is None:
            return

        if self._ranking_screen is None:

            self._initialize_ranking_screen()

            if self._ranking_screen is not None:
                self._ranking_screen.set_scores(
                    self._top_scores,
                    self._database_error
                )

        if self._ranking_screen is not None:
            self._ranking_screen.draw(
                self._window
            )

    # ==================================================
    # Rendering
    # ==================================================

    def draw(self) -> None:
        """Renders the current game state."""

        if (
                self._window is None
                or self._title_font is None
                or self._subtitle_font is None
                or self._body_font is None
        ):
            return

        # ==============================================
        # Main menu
        # ==============================================

        if self._state == GameState.MENU:

            self._initialize_main_menu()

            if self._main_menu is not None:
                self._main_menu.draw(
                    self._window
                )

        # ==============================================
        # Playing
        # ==============================================

        elif self._state == GameState.PLAYING:

            if self._level is not None:

                self._level.draw(
                    self._window
                )

            else:

                self._window.fill(SKY_BLUE)

        # ==============================================
        # Pause
        # ==============================================

        elif self._state == GameState.PAUSED:

            # Renderiza a partida congelada
            if self._level is not None:

                self._level.draw(
                    self._window
                )

            else:

                self._window.fill(SKY_BLUE)

            # Inicializa a interface de pausa
            self._initialize_pause_screen()

            # Sobrepõe a interface ao cenário
            if self._pause_screen is not None:
                self._pause_screen.draw(
                    self._window
                )

        # ==============================================
        # Victory and defeat
        # ==============================================

        elif self._state in (
                GameState.VICTORY,
                GameState.DEFEAT
        ):

            self._initialize_result_screen()

            if self._result_screen is not None:

                self._result_screen.draw(
                    self._window
                )

            else:

                self._window.fill(SAGE_GREEN)

        # ==============================================
        # Ranking
        # ==============================================

        elif self._state == GameState.SCORES:

            self._draw_scores()

        pygame.display.flip()

    # ==================================================
    # State management
    # ==================================================

    def _update_audio_for_state(self, state: GameState) -> None:
        """Updates audio according to the current state."""

        # Menu e ranking compartilham a mesma música
        if state in (GameState.MENU, GameState.SCORES):
            self._audio_manager.play_music("menu.ogg")

        # Inicia ou retoma a música do jardim
        elif state == GameState.PLAYING:
            self._audio_manager.play_music("garden.mp3")

        # Pausa a música sem perder a posição atual
        elif state == GameState.PAUSED:
            self._audio_manager.pause_music()

        # Interrompe a música e reproduz o efeito de resultado
        elif state == GameState.VICTORY:
            self._audio_manager.stop_music()
            self._audio_manager.play_sound("victory")

        elif state == GameState.DEFEAT:
            self._audio_manager.stop_music()
            self._audio_manager.play_sound("defeat")

        # Interrompe a música ao encerrar a aplicação
        elif state == GameState.EXIT:
            self._audio_manager.stop_music()

    def change_state(self, state: GameState) -> None:
        """Changes the current game state."""

        if self._state == state:
            return

        previous_state = self._state

        self._state = state

        # Restaura o foco do menu
        if (
                state == GameState.MENU
                and self._main_menu is not None
        ):
            self._main_menu.reset_focus()

        # Restaura o foco da pausa
        if (
                state == GameState.PAUSED
                and self._pause_screen is not None
        ):
            self._pause_screen.reset_focus()

        # Garante resultados atualizados
        if state in (
                GameState.VICTORY,
                GameState.DEFEAT
        ):
            self._result_screen = None

        # Sincroniza o áudio somente ao mudar de estado
        self._update_audio_for_state(state)

        print(
            f"State changed: "
            f"{previous_state.name} -> "
            f"{self._state.name}"
        )

    # ==================================================
    # Shutdown
    # ==================================================

    def request_exit(self) -> None:

        self._running = False
        self.change_state(GameState.EXIT)

    def quit(self) -> None:

        self.request_exit()

        # Libera a partida e as interfaces
        self._level = None
        self._main_menu = None
        self._ranking_screen = None
        self._result_screen = None
        self._pause_screen = None

        # Libera as referências do banco
        self._score_repository = None
        self._top_scores.clear()

        # Libera os recursos gráficos
        self._window = None
        self._clock = None

        self._title_font = None
        self._subtitle_font = None
        self._body_font = None

        # Libera o áudio antes do encerramento do Pygame
        self._audio_manager.shutdown()

        self._asset_manager.clear_cache()

        pygame.quit()

        print("Game closed successfully.")