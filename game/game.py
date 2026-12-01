"""Main game controller for Kitty Garden."""

from pathlib import Path
import sqlite3

import pygame

from game.asset_manager import AssetManager
from game.game_state import GameState
from game.level import Level
from game.database.score_repository import ScoreRepository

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
    """Coordinates the game lifecycle and state management."""

    def __init__(self) -> None:
        """Initializes the game attributes."""

        # Controle do ciclo de vida
        self._running: bool = False
        self._state: GameState = GameState.MENU

        # Recursos gráficos
        self._window: pygame.Surface | None = None
        self._clock: pygame.time.Clock | None = None

        # Gerenciador de recursos
        self._asset_manager: AssetManager = AssetManager()

        # Partida atual
        self._level: Level | None = None

        # Repositório de pontuações
        self._score_repository: ScoreRepository | None = None

        # Pontuações consultadas
        self._top_scores: list[tuple] = []

        # Controle de persistência
        self._round_saved: bool = False
        self._database_error: bool = False

        # Recursos de tipografia
        self._title_font: pygame.font.Font | None = None
        self._subtitle_font: pygame.font.Font | None = None
        self._body_font: pygame.font.Font | None = None

    # ==================================================
    # Properties
    # ==================================================

    @property
    def state(self) -> GameState:
        """Returns the current game state."""

        return self._state

    @property
    def running(self) -> bool:
        """Returns whether the game is running."""

        return self._running

    @property
    def asset_manager(self) -> AssetManager:
        """Returns the resource manager."""

        return self._asset_manager

    # ==================================================
    # Initialization
    # ==================================================

    def _get_font_path(self, path: Path) -> Path | None:
        """Returns an available custom font path."""

        if path.is_file():
            return path

        return None

    def _initialize(self) -> None:
        """Initializes Pygame and graphical resources."""

        # Inicializa o Pygame
        pygame.init()

        # Cria a janela principal
        self._window = pygame.display.set_mode(WINDOW_SIZE)

        pygame.display.set_caption(GAME_TITLE)

        # Inicializa o relógio
        self._clock = pygame.time.Clock()

        # Resolve os caminhos das fontes
        title_path = self._get_font_path(TITLE_FONT_PATH)
        body_path = self._get_font_path(BODY_FONT_PATH)

        # Carrega as fontes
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

    # ==================================================
    # Game loop
    # ==================================================

    def run(self) -> None:
        """Starts and executes the main game loop."""

        self._initialize()

        if self._clock is None:
            raise RuntimeError(
                "Game clock was not initialized."
            )

        self._running = True

        print(f"Starting {GAME_TITLE}...")
        print(f"Current state: {self._state.name}")

        while self._running:

            # Calcula o delta time
            dt = self._clock.tick(FPS) / 1000.0

            dt = min(dt, MAX_DELTA_TIME)

            # Processa os eventos
            self.handle_events()

            if not self._running:
                break

            # Atualiza a lógica
            self.update(dt)

            # Renderiza o jogo
            self.draw()

    # ==================================================
    # Event handling
    # ==================================================

    def handle_events(self) -> None:
        """Processes Pygame events."""

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.request_exit()
                break

            elif event.type == pygame.KEYDOWN:
                self._handle_keyboard_event(event)

    def _handle_keyboard_event(
        self,
        event: pygame.event.Event
    ) -> None:
        """Processes keyboard commands."""

        # Inicia ou reinicia uma partida
        if event.key == pygame.K_RETURN:

            if self._state in (
                GameState.MENU,
                GameState.VICTORY,
                GameState.DEFEAT
            ):
                self._level = None
                self._round_saved = False
                self._database_error = False

                self.change_state(GameState.PLAYING)

        # Pausa ou continua uma partida
        elif event.key == pygame.K_ESCAPE:

            if self._state == GameState.PLAYING:
                self.change_state(GameState.PAUSED)

            elif self._state == GameState.PAUSED:
                self.change_state(GameState.PLAYING)

            elif self._state == GameState.SCORES:
                self.change_state(GameState.MENU)

        # Abre o ranking
        elif event.key == pygame.K_r:

            if self._state == GameState.MENU:
                self._load_scores()
                self.change_state(GameState.SCORES)

        # Retorna ao menu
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
        """Returns the score repository."""

        # Inicializa o repositório sob demanda
        if self._score_repository is None:
            self._score_repository = ScoreRepository()

        return self._score_repository

    def _save_round_result(self) -> None:
        """Saves the completed round."""

        # Impede registros duplicados
        if self._level is None or self._round_saved:
            return

        if not (self._level.victory or self._level.defeat):
            return

        # Identifica o resultado da partida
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

            # Evita encerrar o jogo por falha no banco
            self._database_error = True

            print(f"Database error: {error}")

    def _load_scores(self) -> None:
        """Loads the highest scores from SQLite."""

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
        """Updates the current game state."""

        if self._state == GameState.PLAYING:

            # Cria a partida quando necessário
            if self._level is None:

                self._level = Level(
                    self._asset_manager
                )

                self._round_saved = False

            # Atualiza a partida
            self._level.update(dt)

            # Verifica a derrota
            if self._level.defeat:

                self._save_round_result()

                self.change_state(
                    GameState.DEFEAT
                )

            # Verifica a vitória
            elif self._level.victory:

                self._save_round_result()

                self.change_state(
                    GameState.VICTORY
                )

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
        """Draws centered text on the game window."""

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
        """Displays the current frame rate."""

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
        """Displays the highest game scores."""

        if (
            self._window is None
            or self._title_font is None
            or self._body_font is None
        ):
            return

        self._window.fill(SAGE_GREEN)

        center_x = WINDOW_WIDTH // 2

        # Título do ranking
        self._draw_text(
            "Top Scores",
            self._title_font,
            FOREST_GREEN,
            (center_x, 70)
        )

        # Tratamento de falhas no banco
        if self._database_error:

            self._draw_text(
                "Unable to load scores.",
                self._body_font,
                FOREST_GREEN,
                (center_x, 260)
            )

        # Ranking vazio
        elif not self._top_scores:

            self._draw_text(
                "No scores yet!",
                self._body_font,
                FOREST_GREEN,
                (center_x, 260)
            )

        # Exibe as cinco melhores partidas
        else:

            for index, row in enumerate(self._top_scores):

                score, seeds, lives, result, date = row

                y = 135 + index * 62

                # Destaca a melhor pontuação
                color = (
                    HONEY_YELLOW
                    if index == 0
                    else CREAM
                )

                pygame.draw.rect(
                    self._window,
                    color,
                    (100, y, WINDOW_WIDTH - 200, 48),
                    border_radius=12
                )

                label = (
                    f"#{index + 1}     "
                    f"Score: {score}     "
                    f"Seeds: {seeds}/10     "
                    f"Lives: {lives}     "
                    f"{result}"
                )

                self._draw_text(
                    label,
                    self._body_font,
                    FOREST_GREEN,
                    (center_x, y + 24)
                )

        self._draw_text(
            "Press M or ESC to return",
            self._body_font,
            FOREST_GREEN,
            (center_x, 490)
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

        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        # ==============================================
        # Main menu
        # ==============================================

        if self._state == GameState.MENU:

            self._window.fill(SAGE_GREEN)

            self._draw_text(
                GAME_TITLE,
                self._title_font,
                FOREST_GREEN,
                (center_x, center_y - 120)
            )

            self._draw_text(
                "A Little Cozy Adventure",
                self._subtitle_font,
                FOREST_GREEN,
                (center_x, center_y - 60)
            )

            self._draw_text(
                "Collect 10 magic seeds!",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y)
            )

            self._draw_text(
                "Press ENTER to Start",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 60)
            )

            self._draw_text(
                "Press R to View Ranking",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 105)
            )

            self._draw_text(
                "A/D: Move | SPACE: Jump",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 165)
            )

        # ==============================================
        # Playing
        # ==============================================

        elif self._state == GameState.PLAYING:

            if self._level is not None:
                self._level.draw(self._window)

            else:
                self._window.fill(SKY_BLUE)

        # ==============================================
        # Paused
        # ==============================================

        elif self._state == GameState.PAUSED:

            self._window.fill(LAVENDER)

            self._draw_text(
                "Game Paused",
                self._title_font,
                FOREST_GREEN,
                (center_x, center_y - 40)
            )

            self._draw_text(
                "ESC: Resume | M: Main Menu",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 40)
            )

        # ==============================================
        # Victory and defeat
        # ==============================================

        elif self._state in (
            GameState.VICTORY,
            GameState.DEFEAT
        ):

            victory = self._state == GameState.VICTORY

            self._window.fill(
                SAGE_GREEN if victory else LAVENDER
            )

            title = (
                "Garden Completed!"
                if victory
                else "Try Again!"
            )

            message = (
                "You collected all magic seeds!"
                if victory
                else "Every garden needs a little patience."
            )

            self._draw_text(
                title,
                self._title_font,
                FOREST_GREEN,
                (center_x, center_y - 100)
            )

            self._draw_text(
                message,
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y - 40)
            )

            score = (
                self._level.score
                if self._level is not None
                else 0
            )

            self._draw_text(
                f"Score: {score}",
                self._subtitle_font,
                FOREST_GREEN,
                (center_x, center_y + 10)
            )

            # Confirma o salvamento da partida
            save_message = (
                "Score saved!"
                if self._round_saved
                else "Score could not be saved."
            )

            self._draw_text(
                save_message,
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 65)
            )

            self._draw_text(
                "ENTER: Play Again | M: Menu",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 120)
            )

        # ==============================================
        # Ranking
        # ==============================================

        elif self._state == GameState.SCORES:

            self._draw_scores()

        # Exibe o FPS fora da partida
        if SHOW_FPS and self._state != GameState.PLAYING:
            self._draw_fps()

        pygame.display.flip()

    # ==================================================
    # State management
    # ==================================================

    def change_state(self, state: GameState) -> None:
        """Changes the current game state."""

        if self._state == state:
            return

        previous_state = self._state

        self._state = state

        print(
            f"State changed: "
            f"{previous_state.name} -> "
            f"{self._state.name}"
        )

    # ==================================================
    # Application shutdown
    # ==================================================

    def request_exit(self) -> None:
        """Requests application termination."""

        self._running = False

        self.change_state(
            GameState.EXIT
        )

    def quit(self) -> None:
        """Releases resources and closes the application."""

        self.request_exit()

        # Libera os dados da partida
        self._level = None
        self._score_repository = None
        self._top_scores.clear()

        # Libera os recursos gráficos
        self._window = None
        self._clock = None
        self._title_font = None
        self._subtitle_font = None
        self._body_font = None

        # Limpa o cache
        self._asset_manager.clear_cache()

        # Encerra o Pygame
        pygame.quit()

        print("Game closed successfully.")