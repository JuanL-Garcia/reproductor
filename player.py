import pygame
import threading
import time

class MusicPlayer:
    def __init__(self):
        self._init_done = False
        self._lock = threading.Lock()
        self._volume = 1.0  # 0.0 - 1.0

    def _ensure_init(self):
        if not self._init_done:
            pygame.mixer.init()
            self._init_done = True

    def play(self, filepath, loop=False):
        """Carga y reproduce el archivo. No bloqueante."""
        with self._lock:
            self._ensure_init()
            try:
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.set_volume(self._volume)
                pygame.mixer.music.play(-1 if loop else 0)
            except Exception as e:
                raise RuntimeError(f"Error reproduciendo {filepath}: {e}")

    def pause(self):
        with self._lock:
            if self._init_done:
                pygame.mixer.music.pause()

    def resume(self):
        with self._lock:
            if self._init_done:
                pygame.mixer.music.unpause()

    def stop(self):
        with self._lock:
            if self._init_done:
                pygame.mixer.music.stop()

    def is_playing(self):
        with self._lock:
            if not self._init_done:
                return False
            return pygame.mixer.music.get_busy()

    def set_volume(self, v):
        """v: float 0.0-1.0"""
        with self._lock:
            self._volume = max(0.0, min(1.0, v))
            if self._init_done:
                pygame.mixer.music.set_volume(self._volume)

    def get_volume(self):
        return self._volume
