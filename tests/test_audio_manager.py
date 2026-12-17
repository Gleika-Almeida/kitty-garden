import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import call, patch

import pygame

from game.audio_manager import AudioManager


class TestAudioManager(unittest.TestCase):
    """Validates audio behavior without using a real audio device."""

    def setUp(self) -> None:
        # Isola os arquivos de teste dos assets reais do projeto.
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.music_dir = root / "music"
        self.sfx_dir = root / "sfx"
        self.music_dir.mkdir()
        self.sfx_dir.mkdir()

        self.start_patch("game.audio_manager.MUSIC_DIR", self.music_dir)
        self.start_patch("game.audio_manager.SFX_DIR", self.sfx_dir)

        # Substitui o mixer real por um objeto simulado.
        self.mixer = self.start_patch("game.audio_manager.pygame.mixer")
        self.mixer.get_init.return_value = (44100, -16, 2)
        self.mixer.music.get_busy.return_value = False
        self.audio = AudioManager()

    def start_patch(self, target, *args):
        """Starts a patch and registers its automatic cleanup."""
        patcher = patch(target, *args)
        mocked = patcher.start()
        self.addCleanup(patcher.stop)
        return mocked

    def enable_audio(self) -> None:
        # Inicializa apenas o mixer simulado.
        self.assertTrue(self.audio.initialize())

    def create_asset(self, directory: Path, filename: str) -> Path:
        # O arquivo vazio serve apenas para validar o caminho.
        # O mixer simulado não precisa decodificar áudio.
        path = directory / filename
        path.touch()
        return path

    def load_click(self):
        self.create_asset(self.sfx_dir, "click.ogg")
        self.assertTrue(self.audio.load_sound("click", "click.ogg"))
        return self.mixer.Sound.return_value

    def test_initial_state(self) -> None:
        self.assertFalse(self.audio.enabled)
        self.assertFalse(self.audio.muted)
        self.assertAlmostEqual(self.audio.music_volume, 0.30)
        self.assertAlmostEqual(self.audio.sfx_volume, 0.55)

    def test_initialize_new_mixer(self) -> None:
        self.mixer.get_init.side_effect = [None, (44100, -16, 2)]

        self.assertTrue(self.audio.initialize())

        self.mixer.init.assert_called_once_with(
            frequency=44100, size=-16, channels=2, buffer=512
        )
        self.mixer.music.set_volume.assert_called_once_with(0.30)
        self.assertTrue(self.audio.enabled)

    def test_initialize_existing_mixer(self) -> None:
        self.enable_audio()
        self.mixer.init.assert_not_called()

    def test_initialize_failure(self) -> None:
        self.mixer.get_init.return_value = None
        self.mixer.init.side_effect = pygame.error("Audio unavailable")

        self.assertFalse(self.audio.initialize())
        self.assertFalse(self.audio.enabled)

    def test_load_sound_without_audio(self) -> None:
        self.create_asset(self.sfx_dir, "jump.ogg")

        self.assertFalse(self.audio.load_sound("jump", "jump.ogg"))
        self.mixer.Sound.assert_not_called()

    def test_load_sound_and_reuse_cache(self) -> None:
        self.enable_audio()
        path = self.create_asset(self.sfx_dir, "click.ogg")

        self.assertTrue(self.audio.load_sound("click", "click.ogg"))
        self.assertTrue(self.audio.load_sound("click", "click.ogg"))

        self.mixer.Sound.assert_called_once_with(str(path))
        self.mixer.Sound.return_value.set_volume.assert_called_once_with(0.55)

    def test_missing_sound_is_logged_once(self) -> None:
        self.enable_audio()

        with patch("builtins.print") as mock_print:
            self.assertFalse(self.audio.load_sound("missing", "missing.wav"))
            self.assertFalse(self.audio.load_sound("missing", "missing.wav"))

        mock_print.assert_called_once()
        self.mixer.Sound.assert_not_called()

    def test_sound_loading_failure(self) -> None:
        self.enable_audio()
        self.create_asset(self.sfx_dir, "damage.mp3")
        self.mixer.Sound.side_effect = pygame.error("Unsupported audio")

        self.assertFalse(self.audio.load_sound("damage", "damage.mp3"))
        self.assertNotIn("damage", self.audio._sounds)

    def test_preload_standard_sounds(self) -> None:
        self.enable_audio()
        assets = {
            "collect": "collect.wav",
            "jump": "jump.ogg",
            "damage": "damage.mp3",
            "victory": "victory.wav",
            "defeat": "defeat.wav",
            "click": "click.ogg",
        }

        for filename in assets.values():
            self.create_asset(self.sfx_dir, filename)

        self.audio.preload_sounds()

        self.assertEqual(set(self.audio._sounds), set(assets))
        self.mixer.Sound.assert_has_calls(
            [call(str(self.sfx_dir / name)) for name in assets.values()],
            any_order=True,
        )
        self.assertEqual(self.mixer.Sound.call_count, 6)

    def test_play_cached_sound(self) -> None:
        self.enable_audio()
        sound = self.load_click()

        self.audio.play_sound("click")

        sound.play.assert_called_once_with()

    def test_play_unknown_sound(self) -> None:
        self.enable_audio()
        sound = self.load_click()

        self.audio.play_sound("unknown")

        sound.play.assert_not_called()

    def test_playback_failure_is_handled(self) -> None:
        self.enable_audio()
        sound = self.load_click()
        sound.play.side_effect = pygame.error("Playback error")

        self.audio.play_sound("click")  # Não deve propagar a exceção.
        sound.play.assert_called_once_with()

    def test_muted_sound_is_not_played(self) -> None:
        self.enable_audio()
        sound = self.load_click()
        self.audio.toggle_mute()

        self.audio.play_sound("click")

        sound.play.assert_not_called()

    def test_play_music(self) -> None:
        self.enable_audio()
        path = self.create_asset(self.music_dir, "menu.ogg")

        self.assertTrue(self.audio.play_music("menu.ogg"))

        self.mixer.music.load.assert_called_once_with(str(path))
        self.mixer.music.play.assert_called_once_with(loops=-1, fade_ms=500)

    def test_same_music_is_not_restarted(self) -> None:
        self.enable_audio()
        self.create_asset(self.music_dir, "menu.ogg")
        self.assertTrue(self.audio.play_music("menu.ogg"))
        self.mixer.music.get_busy.return_value = True

        self.assertTrue(self.audio.play_music("menu.ogg"))

        self.mixer.music.load.assert_called_once()
        self.mixer.music.play.assert_called_once()

    def test_switch_music(self) -> None:
        self.enable_audio()
        menu = self.create_asset(self.music_dir, "menu.ogg")
        garden = self.create_asset(self.music_dir, "garden.mp3")

        self.assertTrue(self.audio.play_music("menu.ogg"))
        self.assertTrue(self.audio.play_music("garden.mp3"))

        self.assertEqual(
            self.mixer.music.load.call_args_list,
            [call(str(menu)), call(str(garden))],
        )
        self.assertEqual(self.mixer.music.play.call_count, 2)

    def test_pause_and_resume_music(self) -> None:
        self.enable_audio()
        self.create_asset(self.music_dir, "menu.ogg")
        self.assertTrue(self.audio.play_music("menu.ogg"))

        self.audio.pause_music()
        self.audio.pause_music()
        self.assertTrue(self.audio.play_music("menu.ogg"))

        self.mixer.music.pause.assert_called_once_with()
        self.mixer.music.unpause.assert_called_once_with()
        self.mixer.music.load.assert_called_once()
        self.mixer.music.play.assert_called_once()

    def test_missing_music(self) -> None:
        self.enable_audio()

        self.assertFalse(self.audio.play_music("missing.ogg"))

        self.mixer.music.load.assert_not_called()

    def test_music_loading_failure(self) -> None:
        self.enable_audio()
        self.create_asset(self.music_dir, "garden.mp3")
        self.mixer.music.load.side_effect = pygame.error("Invalid music")

        self.assertFalse(self.audio.play_music("garden.mp3"))
        self.assertIsNone(self.audio._current_music)
        self.mixer.music.play.assert_not_called()

    def test_volume_limits(self) -> None:
        self.enable_audio()
        sound = self.load_click()

        self.audio.set_music_volume(1.5)
        self.audio.set_sfx_volume(-0.5)

        self.assertEqual(self.audio.music_volume, 1.0)
        self.assertEqual(self.audio.sfx_volume, 0.0)
        self.mixer.music.set_volume.assert_called_with(1.0)
        sound.set_volume.assert_called_with(0.0)

        self.audio.set_music_volume(-1.0)
        self.audio.set_sfx_volume(2.0)

        self.assertEqual(self.audio.music_volume, 0.0)
        self.assertEqual(self.audio.sfx_volume, 1.0)

    def test_mute_and_restore_volume(self) -> None:
        self.enable_audio()
        sound = self.load_click()
        self.audio.set_music_volume(0.40)
        self.audio.set_sfx_volume(0.70)

        self.assertTrue(self.audio.toggle_mute())
        self.mixer.music.set_volume.assert_called_with(0.0)
        sound.set_volume.assert_called_with(0.0)

        self.assertFalse(self.audio.toggle_mute())
        self.mixer.music.set_volume.assert_called_with(0.40)
        sound.set_volume.assert_called_with(0.70)

    def test_shutdown_releases_resources(self) -> None:
        self.enable_audio()
        self.load_click()
        self.create_asset(self.music_dir, "menu.ogg")
        self.audio.play_music("menu.ogg")
        self.mixer.music.stop.reset_mock()

        self.audio.shutdown()

        self.assertFalse(self.audio.enabled)
        self.assertEqual(self.audio._sounds, {})
        self.assertIsNone(self.audio._current_music)
        self.mixer.music.stop.assert_called_once_with()
        self.mixer.stop.assert_called_once_with()

    def test_shutdown_without_audio(self) -> None:
        self.audio.shutdown()

        self.assertFalse(self.audio.enabled)
        self.mixer.stop.assert_not_called()


if __name__ == "__main__":
    unittest.main()