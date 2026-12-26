"""Music and sounds. Without a sound card the game simply stays silent."""

import pygame

from pyquest import settings

UI, NINJA = settings.PACK_DIR / "interface_sounds", settings.PACK_DIR / "ninja" / "sounds"
SOUNDS = {
    "move": UI / "select_001.ogg",
    "ok": UI / "click_001.ogg",
    "back": UI / "close_001.ogg",
    "open": UI / "open_001.ogg",
    "right": UI / "confirmation_001.ogg",
    "wrong": UI / "error_004.ogg",
    "place": UI / "drop_002.ogg",
    "switch": UI / "switch_002.ogg",
    "crack": UI / "glass_002.ogg",
    "type": UI / "tick_001.ogg",
    "win": NINJA / "win.wav",
    "lose": NINJA / "lose.wav",
    "level": NINJA / "level.wav",
    "shot": NINJA / "shot.wav",
    "explosion": NINJA / "explosion.wav",
    "coin": NINJA / "coin.wav",
    "hit": NINJA / "hit.wav",
    "pour": NINJA / "pour.wav",
    "unlock": NINJA / "unlock.wav",
}


class Audio:
    def __init__(self, options: dict):
        self.options, self.sounds, self.track = options, {}, None
        self.ready = pygame.mixer.get_init() is not None

    def play(self, name: str) -> None:
        if not self.ready or not self.options["sound"]:
            return
        if name not in self.sounds:
            self.sounds[name] = pygame.mixer.Sound(SOUNDS[name])
        self.sounds[name].set_volume(self.options["sound"] / 10 * 0.6)
        self.sounds[name].play()

    def music(self, track: str | None) -> None:
        """Play a track in a loop. Asking for the one that is already playing changes nothing."""
        if not self.ready or track is None or track == self.track:
            return
        self.track = track
        pygame.mixer.music.load(settings.PACK_DIR / "ninja" / "music" / f"{track}.ogg")
        self.apply_volume()
        pygame.mixer.music.play(-1, fade_ms=600)

    def apply_volume(self) -> None:
        if self.ready:
            pygame.mixer.music.set_volume(self.options["music"] / 10 * 0.5)
