from pathlib import Path

import pygame

from game.settings import MUSIC_DIR, SFX_DIR


class AudioManager:
    """Manages background music and sound effects."""

    def __init__(self) -> None:

        # Estado do sistema de áudio
        self._enabled = False
        self._muted = False

        # Configurações iniciais de volume
        self._music_volume = 0.30
        self._sfx_volume = 0.55

        # Cache dos efeitos sonoros
        self._sounds: dict[str, pygame.mixer.Sound] = {}

        # Controle da música atual
        self._current_music: Path | None = None
        self._music_paused = False

        # Evita repetir avisos de arquivos ausentes
        self._missing_assets: set[Path] = set()

    # ==================================================
    # Properties
    # ==================================================

    @property
    def enabled(self) -> bool:
        return self._enabled

    @property
    def muted(self) -> bool:
        return self._muted

    @property
    def music_volume(self) -> float:
        return self._music_volume

    @property
    def sfx_volume(self) -> float:
        return self._sfx_volume

    # ==================================================
    # Initialization
    # ==================================================

    def initialize(self) -> bool:
        """Initializes the audio mixer."""

        try:

            # Evita inicializar o mixer duas vezes
            if pygame.mixer.get_init() is None:

                pygame.mixer.init(
                    frequency=44100,
                    size=-16,
                    channels=2,
                    buffer=512
                )

            self._enabled = True

            self._apply_volume()

            print("AudioManager initialized successfully.")

            return True

        except pygame.error as error:

            self._enabled = False

            print(f"Audio unavailable: {error}")

            return False

    def _is_available(self) -> bool:
        """Checks whether audio can be played."""

        return (
            self._enabled
            and pygame.mixer.get_init() is not None
        )

    # ==================================================
    # Asset validation
    # ==================================================

    def _validate_asset(self, path: Path) -> bool:
        """Checks if an audio file exists."""

        if path.is_file():
            return True

        if path not in self._missing_assets:

            print(f"Audio asset not found: {path}")

            self._missing_assets.add(path)

        return False

    # ==================================================
    # Sound effects
    # ==================================================

    def load_sound(
        self,
        name: str,
        filename: str
    ) -> bool:
        """Loads and caches a sound effect."""

        if not self._is_available():
            return False

        if name in self._sounds:
            return True

        path = SFX_DIR / filename

        if not self._validate_asset(path):
            return False

        try:

            sound = pygame.mixer.Sound(str(path))

            sound.set_volume(
                0.0 if self._muted
                else self._sfx_volume
            )

            self._sounds[name] = sound

            return True

        except (pygame.error, OSError) as error:

            print(f"Sound loading error: {error}")

            return False

    def preload_sounds(self) -> None:
        """Loads the standard game sound effects."""

        sounds = {
            "collect": "collect.wav",
            "jump": "jump.ogg",
            "damage": "damage.mp3",
            "victory": "victory.wav",
            "defeat": "defeat.wav",
            "click": "click.ogg"
        }

        for name, filename in sounds.items():

            self.load_sound(name, filename)

    def play_sound(self, name: str) -> None:
        """Plays a cached sound effect."""

        if not self._is_available():
            return

        if self._muted:
            return

        sound = self._sounds.get(name)

        if sound is not None:

            try:
                sound.play()

            except pygame.error as error:
                print(f"Sound playback error: {error}")

    # ==================================================
    # Background music
    # ==================================================

    def play_music(
        self,
        filename: str,
        loops: int = -1
    ) -> bool:
        """Plays background music."""

        if not self._is_available():
            return False

        path = MUSIC_DIR / filename

        if not self._validate_asset(path):
            return False

        # Evita reiniciar a música atual
        if self._current_music == path:

            if self._music_paused:
                self.resume_music()
                return True

            if pygame.mixer.music.get_busy():
                return True

        try:

            self.stop_music()

            pygame.mixer.music.load(str(path))

            pygame.mixer.music.set_volume(
                0.0 if self._muted
                else self._music_volume
            )

            pygame.mixer.music.play(
                loops=loops,
                fade_ms=500
            )

            self._current_music = path
            self._music_paused = False

            return True

        except (pygame.error, OSError) as error:

            self._current_music = None
            self._music_paused = False

            print(f"Music playback error: {error}")

            return False

    def pause_music(self) -> None:
        """Pauses the current background music."""

        if (
            self._is_available()
            and self._current_music is not None
            and not self._music_paused
        ):

            pygame.mixer.music.pause()

            self._music_paused = True

    def resume_music(self) -> None:
        """Resumes paused background music."""

        if (
            self._is_available()
            and self._music_paused
        ):

            pygame.mixer.music.unpause()

            self._music_paused = False

    def stop_music(self) -> None:
        """Stops background music."""

        if self._is_available():

            pygame.mixer.music.stop()

        self._current_music = None
        self._music_paused = False

    # ==================================================
    # Volume control
    # ==================================================

    def set_music_volume(self, volume: float) -> None:
        """Updates background music volume."""

        self._music_volume = max(
            0.0, min(1.0, volume)
        )

        self._apply_volume()

    def set_sfx_volume(self, volume: float) -> None:
        """Updates sound effects volume."""

        self._sfx_volume = max(
            0.0, min(1.0, volume)
        )

        self._apply_volume()

    def toggle_mute(self) -> bool:
        """Toggles global audio muting."""

        self._muted = not self._muted

        self._apply_volume()

        return self._muted

    def _apply_volume(self) -> None:
        """Applies the current volume settings."""

        if not self._is_available():
            return

        music_volume = (
            0.0 if self._muted
            else self._music_volume
        )

        sfx_volume = (
            0.0 if self._muted
            else self._sfx_volume
        )

        pygame.mixer.music.set_volume(
            music_volume
        )

        for sound in self._sounds.values():

            sound.set_volume(sfx_volume)

    # ==================================================
    # Resource management
    # ==================================================

    def clear_cache(self) -> None:
        """Clears cached sound effects."""

        self._sounds.clear()

    def shutdown(self) -> None:
        """Releases audio resources."""

        if self._is_available():

            self.stop_music()

            pygame.mixer.stop()

        self.clear_cache()

        self._enabled = False