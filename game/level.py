import pygame

from game.audio_manager import AudioManager
from game.background import Background
from game.entity_factory import EntityFactory
from game.hud import HUD
from game.settings import GROUND_Y


class Level:
    """Manages the current gameplay round."""

    def __init__(
        self,
        asset_manager,
        audio_manager: AudioManager | None = None
    ):

        # Compartilha o gerenciador de áudio criado pela classe Game
        self._audio_manager = audio_manager

        # Inicializa o cenário
        self._background = Background(asset_manager)

        # Cria o personagem
        self._player = EntityFactory.create(
            "player",
            asset_manager=asset_manager
        )

        # Inicializa a interface da partida
        self._hud = HUD(asset_manager)

        # Configurações iniciais da rodada
        self.lives = 3
        self.score = 0
        self.seeds = 0
        self.time_remaining = 60.0

        self.victory = False
        self.defeat = False

        # Proteção temporária após receber dano
        self._damage_cooldown = 0.0

        # Posições das dez borboletas
        positions = [
            (190, GROUND_Y - 40),
            (260, GROUND_Y - 105),
            (330, GROUND_Y - 40),
            (400, GROUND_Y - 115),
            (470, GROUND_Y - 40),
            (540, GROUND_Y - 115),
            (610, GROUND_Y - 40),
            (680, GROUND_Y - 105),
            (750, GROUND_Y - 40),
            (850, GROUND_Y - 105)
        ]

        # Cria as borboletas utilizando Simple Factory
        self._collectibles = [
            EntityFactory.create(
                "collectible", x=x, y=y
            )
            for x, y in positions
        ]

        # Cria dois arbustos
        self._obstacles = [
            EntityFactory.create(
                "obstacle", x=x
            )
            for x in (300, 650)
        ]

    @property
    def player(self):
        """Returns the player instance."""

        return self._player

    def _play_sound(self, name: str) -> None:
        """Plays a gameplay sound when audio is available."""

        # A dependência opcional preserva o funcionamento sem áudio
        if self._audio_manager is not None:
            self._audio_manager.play_sound(name)

    def update(self, dt):
        """Updates the gameplay round."""

        if self.victory or self.defeat:
            return

        # Atualiza o cronômetro
        self.time_remaining = max(
            0.0,
            self.time_remaining - dt
        )

        # Atualiza a invulnerabilidade temporária
        self._damage_cooldown = max(
            0,
            self._damage_cooldown - dt
        )

        # Captura os comandos do teclado
        keys = pygame.key.get_pressed()

        # Registra o estado antes de processar o comando de salto
        was_on_ground = self._player.on_ground

        self._player.set_movement(
            keys[pygame.K_LEFT] or keys[pygame.K_a],
            keys[pygame.K_RIGHT] or keys[pygame.K_d],
            keys[pygame.K_SPACE]
            or keys[pygame.K_UP]
            or keys[pygame.K_w]
        )

        # O Player só sai do chão neste ponto quando aceita um novo salto
        if was_on_ground and not self._player.on_ground:
            self._play_sound("jump")

        # Atualiza o personagem
        self._player.update(dt)

        # Atualiza as borboletas e verifica a captura
        for butterfly in self._collectibles:

            butterfly.update(dt)

            if (
                not butterfly.collected
                and self._player.rect.colliderect(
                    butterfly.rect
                )
            ):
                butterfly.collected = True

                # Mantém a compatibilidade com o SQLite
                self.seeds += 1

                self.score += butterfly.value

                # Reproduz uma vez por borboleta capturada
                self._play_sound("collect")

        # Verifica colisões com os arbustos
        for obstacle in self._obstacles:

            if (
                self._damage_cooldown <= 0
                and self._player.rect.colliderect(
                    obstacle.rect
                )
            ):
                self.lives -= 1
                self._damage_cooldown = 2.0

                # Reproduz apenas quando uma vida é perdida
                self._play_sound("damage")

                break

        # Verifica a derrota
        if (
            self.lives <= 0
            or self.time_remaining <= 0
        ):
            self.defeat = True

        # Verifica a vitória
        elif self.seeds >= 10:
            self.victory = True

    def draw(self, surface):
        """Renders the gameplay round."""

        # Renderiza o cenário
        self._background.draw(surface)

        # Renderiza as borboletas
        for butterfly in self._collectibles:
            butterfly.draw(surface)

        # Renderiza os arbustos
        for obstacle in self._obstacles:
            obstacle.draw(surface)

        # Pisca temporariamente após receber dano
        if (
            self._damage_cooldown <= 0
            or int(self._damage_cooldown * 10) % 2 == 0
        ):
            self._player.draw(surface)

        # Renderiza o HUD personalizado
        self._hud.draw(
            surface,
            self.lives,
            self.score,
            self.seeds,
            self.time_remaining
        )