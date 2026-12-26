"""Gameplay level and round rules."""

import pygame

from game.audio_manager import AudioManager
from game.background import Background
from game.camera import Camera
from game.entity_factory import EntityFactory
from game.hud import HUD
from game.particles import ParticleSystem
from game.scenarios.scenario import DEFAULT_SCENARIOS, Scenario
from game.settings import WINDOW_WIDTH


class Level:
    """Manages the current gameplay round."""

    def __init__(
        self,
        asset_manager,
        audio_manager: AudioManager | None = None,
        scenario: Scenario | None = None
    ):

        # Compartilha o gerenciador de áudio criado pela classe Game
        self._audio_manager = audio_manager

        # Seleciona a configuração do cenário atual.
        self._scenario = (
            DEFAULT_SCENARIOS[0]
            if scenario is None
            else scenario
        )

        self._rules = self._scenario.rules

        # Cria uma câmera própria para cada fase.
        self._camera = Camera(self._scenario.world_width, WINDOW_WIDTH)

        # Inicializa o cenário com sua imagem específica.
        self._background = Background(
            asset_manager,
            image_path=self._scenario.background_path,
            layers=self._scenario.layers
        )

        # Cria o personagem
        self._player = EntityFactory.create(
            "player",
            asset_manager=asset_manager,
            world_width=self._scenario.world_width
        )

        # Inicializa a interface da partida
        self._hud = HUD(asset_manager)

        # Cria os efeitos visuais exclusivos desta rodada.
        self._particles = ParticleSystem()

        # Configurações iniciais da rodada
        self.lives = 3
        self.score = 0
        self.seeds = 0
        self.time_remaining = self._rules.time_limit

        self.victory = False
        self.defeat = False

        # Proteção temporária após receber dano
        self._damage_cooldown = 0.0
        # Registra contatos ativos para não punir o mesmo toque repetidamente.
        self._obstacle_contacts: set[int] = set()

        # Cria as borboletas utilizando Simple Factory
        self._collectibles = [
            EntityFactory.create(
                "collectible", x=x, y=y,
                float_amplitude=self._rules.butterfly_amplitude,
                float_speed=self._rules.butterfly_speed
            )
            for x, y in self._scenario.butterfly_positions
        ]

        # Cria dois arbustos
        self._obstacles = [
            EntityFactory.create(
                "obstacle", x=x
            )
            for x in self._scenario.obstacle_positions
        ]

    @property
    def scenario(self) -> Scenario:
        """Returns the configuration of the current round."""
        return self._scenario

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

        # Atualiza e remove partículas antigas durante a partida.
        self._particles.update(dt)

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
            self._particles.emit_jump(self._player.rect.midbottom)

        # Atualiza o personagem
        self._player.update(dt)

        # A câmera acompanha o personagem e controla o parallax do cenário.
        self._camera.follow(self._player.rect.centerx)
        self._background.update(dt, self._camera.x)

        # A margem de captura afeta somente as borboletas, nunca os arbustos.
        # O Rect físico permanece inalterado.
        margin = self._rules.capture_margin
        capture_rect = self._player.rect.inflate(margin * 2, margin * 2)

        # Atualiza as borboletas e verifica a captura.
        for butterfly in self._collectibles:

            butterfly.update(dt)

            if (
                not butterfly.collected
                and capture_rect.colliderect(butterfly.rect)
            ):
                butterfly.collected = True

                # Mantém a compatibilidade com o SQLite
                self.seeds += 1

                self.score += butterfly.value

                # Reproduz uma vez por borboleta capturada
                self._play_sound("collect")
                self._particles.emit_collect(butterfly.rect.center)

        # Só um novo contato pode causar dano. Permanecer sobre um
        # arbusto ou atravessá-lo durante a proteção não remove outra vida.
        contacts = {
            index
            for index, obstacle in enumerate(self._obstacles)
            if self._player.rect.colliderect(obstacle.rect)
        }
        new_contacts = contacts - self._obstacle_contacts
        self._obstacle_contacts = contacts

        if new_contacts and self._damage_cooldown <= 0:
            self.lives -= 1
            self._damage_cooldown = self._rules.damage_cooldown
            self._play_sound("damage")
            self._particles.emit_damage(self._player.rect.center)

        # Verifica a derrota
        if (
            self.lives <= 0
            or self.time_remaining <= 0
        ):
            self.defeat = True

        # Verifica a vitória
        elif self.seeds >= len(self._collectibles):
            self.victory = True

    def draw(self, surface):
        """Renders the gameplay round."""

        # O deslocamento é aplicado apenas no desenho das entidades.
        camera_x = self._camera.x

        # Renderiza o cenário
        self._background.draw(surface)

        # Renderiza as borboletas
        for butterfly in self._collectibles:
            butterfly.draw(surface, camera_x)

        # Renderiza os arbustos
        for obstacle in self._obstacles:
            obstacle.draw(surface, camera_x)

        # Pisca temporariamente após receber dano
        if (
            self._damage_cooldown <= 0
            or int(self._damage_cooldown * 10) % 2 == 0
        ):
            self._player.draw(surface, camera_x)

        # Desenha os efeitos sobre o cenário e abaixo do HUD.
        self._particles.draw(surface, camera_x)

        # Renderiza o HUD personalizado
        self._hud.draw(
            surface,
            self.lives,
            self.score,
            self.seeds,
            self.time_remaining
        )
