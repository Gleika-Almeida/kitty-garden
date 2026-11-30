"""Manages the application lifecycle."""

import pygame

from game.game_state import GameState
from game.asset_manager import AssetManager
from pathlib import Path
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
    TITLE_FONT_SIZE,
    SUBTITLE_FONT_SIZE,
    BODY_FONT_SIZE,
    TITLE_FONT_PATH,
    BODY_FONT_PATH,
    SHOW_FPS,
    MAX_DELTA_TIME,
)


class Game:
    """Main controller of the Kitty Garden application."""

    def __init__(self) -> None:
        """Initializes the game attributes."""

        # Controle do ciclo de vida
        self._running: bool = False
        self._state: GameState = GameState.MENU

        # Recursos gráficos
        self._window: pygame.Surface | None = None
        self._clock: pygame.time.Clock | None = None

        # Gerenciador centralizado de recursos
        self._asset_manager: AssetManager = AssetManager()

        # Recursos de tipografia
        self._title_font: pygame.font.Font | None = None
        self._subtitle_font: pygame.font.Font | None = None
        self._body_font: pygame.font.Font | None = None

    def _initialize(self) -> None:
        """Initializes Pygame and graphical resources."""

        # Inicializa os módulos do Pygame
        pygame.init()

        # Cria a janela principal
        self._window = pygame.display.set_mode(WINDOW_SIZE)

        # Define o título da janela
        pygame.display.set_caption(GAME_TITLE)

        # Inicializa o controlador de FPS
        self._clock = pygame.time.Clock()

        # Resolve os caminhos das fontes
        title_path = self._get_font_path(TITLE_FONT_PATH)
        body_path = self._get_font_path(BODY_FONT_PATH)

        # Carrega a fonte dos títulos
        self._title_font = self._asset_manager.load_font(
            title_path,
            TITLE_FONT_SIZE
        )

        # Carrega a fonte dos subtítulos
        self._subtitle_font = self._asset_manager.load_font(
            body_path,
            SUBTITLE_FONT_SIZE
        )

        # Carrega a fonte dos textos
        self._body_font = self._asset_manager.load_font(
            body_path,
            BODY_FONT_SIZE
        )

    def _get_font_path(self, path: Path) -> Path | None:
        """Returns an available custom font path."""

        # Utiliza a fonte personalizada quando disponível
        if path.is_file():
            return path

        # Utiliza a fonte padrão quando o arquivo não existe
        return None

    @property
    def state(self) -> GameState:
        """Returns the current game state."""
        return self._state

    @property
    def running(self) -> bool:
        """Indicates whether the game is running."""
        return self._running

    @property
    def asset_manager(self) -> AssetManager:
        """Returns the game resource manager."""

        return self._asset_manager

    def run(self) -> None:
        """Starts and manages the main game loop."""

        self._initialize()

        if self._clock is None:
            raise RuntimeError("Game clock was not initialized.")

        self._running = True

        print(f"Starting {GAME_TITLE}...")
        print(f"Current state: {self._state.name}")

        while self._running:

            # Calcula o Delta Time em segundos
            dt = self._clock.tick(FPS) / 1000.0

            # Limita intervalos excessivos
            dt = min(dt, MAX_DELTA_TIME)

            # Processa os eventos
            self.handle_events()

            if not self._running:
                break

            # Atualiza a lógica do jogo
            self.update(dt)

            # Renderiza o quadro atual
            self.draw()

    def handle_events(self) -> None:
        """Processes application events."""

        for event in pygame.event.get():

            # Verifica a solicitação de encerramento
            if event.type == pygame.QUIT:
                self.request_exit()
                break

            # Processa os eventos do teclado
            elif event.type == pygame.KEYDOWN:
                self._handle_keyboard_event(event)

    def _handle_keyboard_event(
            self,
            event: pygame.event.Event
    ) -> None:
        """Handles keyboard input according to the current state."""

        # Inicia a partida a partir do menu
        if event.key == pygame.K_RETURN:

            if self._state == GameState.MENU:
                self.change_state(GameState.PLAYING)

        # Pausa ou retoma a partida
        elif event.key == pygame.K_ESCAPE:

            if self._state == GameState.PLAYING:
                self.change_state(GameState.PAUSED)

            elif self._state == GameState.PAUSED:
                self.change_state(GameState.PLAYING)

        # Retorna temporariamente ao menu principal
        elif event.key == pygame.K_m:

            if self._state in (
                    GameState.PLAYING,
                    GameState.PAUSED
            ):
                self.change_state(GameState.MENU)

    def _draw_text(
            self,
            text: str,
            font: pygame.font.Font,
            color: tuple[int, int, int],
            position: tuple[int, int]
    ) -> None:
        """Renders and centers text on the game window."""

        if self._window is None:
            return

        # Transforma o texto em uma superfície
        text_surface = font.render(
            text,
            True,
            color
        )

        # Define a posição central do texto
        text_rect = text_surface.get_rect(
            center=position
        )

        # Desenha o texto na janela
        self._window.blit(
            text_surface,
            text_rect
        )

    def update(self, dt: float) -> None:
        """Updates the game logic according to its current state."""

        # Atualiza a jogabilidade somente durante a partida
        if self._state == GameState.PLAYING:
            pass

    def _draw_fps(self) -> None:
        """Displays the current frame rate."""

        if (
            self._window is None
            or self._clock is None
            or self._body_font is None
        ):
            return

        # Obtém a taxa de quadros atual
        fps = self._clock.get_fps()

        # Renderiza o indicador de desempenho
        fps_surface = self._body_font.render(
            f"FPS: {fps:.1f}",
            True,
            FOREST_GREEN
        )

        # Posiciona o indicador no canto superior esquerdo
        self._window.blit(
            fps_surface,
            (15, 15)
        )

    def draw(self) -> None:
        """Renders the current game frame."""

        # Verifica se os recursos gráficos estão disponíveis
        if (
                self._window is None
                or self._title_font is None
                or self._subtitle_font is None
                or self._body_font is None
        ):
            return

        # Coordenadas centrais da janela
        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        # Renderiza o menu provisório
        if self._state == GameState.MENU:

            self._window.fill(SAGE_GREEN)

            self._draw_text(
                GAME_TITLE,
                self._title_font,
                FOREST_GREEN,
                (center_x, center_y - 100)
            )

            self._draw_text(
                "A Little Cozy Adventure",
                self._subtitle_font,
                FOREST_GREEN,
                (center_x, center_y - 40)
            )

            self._draw_text(
                "Press ENTER to Start",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 60)
            )

        # Renderiza o estado de execução
        elif self._state == GameState.PLAYING:

            self._window.fill(SKY_BLUE)

            self._draw_text(
                "Playing",
                self._title_font,
                FOREST_GREEN,
                (center_x, center_y - 40)
            )

            self._draw_text(
                "ESC: Pause | M: Main Menu",
                self._body_font,
                FOREST_GREEN,
                (center_x, center_y + 40)
            )

        # Renderiza o estado de pausa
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

        # Exibe informações de desempenho
        if SHOW_FPS:
            self._draw_fps()

        # Apresenta o quadro renderizado
        pygame.display.flip()

    def change_state(self, state: GameState) -> None:
        """Changes the current game state."""

        # Evita transições redundantes
        if self._state == state:
            return

        previous_state = self._state

        self._state = state

        # Registra a transição no terminal
        print(
            f"State changed: "
            f"{previous_state.name} -> {self._state.name}"
        )

    def request_exit(self) -> None:
        """Requests a controlled application shutdown."""

        # Solicita a interrupção do Game Loop
        self._running = False

        # Atualiza o estado da aplicação
        self.change_state(GameState.EXIT)

    def quit(self) -> None:
        """Releases resources and closes the application."""

        # Solicita o encerramento do jogo
        self.request_exit()

        # Libera as referências gráficas
        self._window = None
        self._clock = None
        self._title_font = None
        self._subtitle_font = None
        self._body_font = None

        # Limpa o cache de recursos
        self._asset_manager.clear_cache()

        # Encerra os módulos do pygame
        pygame.quit()

        print("Game closed successfully.")
