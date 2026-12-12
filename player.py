import pygame
import threading

class MusicPlayer:
    def __init__(self):
        self._init_done = False
        self._lock = threading.Lock()
        self._volume = 1.0  # 0.0 - 1.0
        self._paused_at = None

    def _ensure_init(self):
        if not self._init_done:
            pygame.mixer.init()
            self._init_done = True

    def play(self, filepath, loop=False):
        """Load and start a track without blocking for its duration."""
        with self._lock:
            try:
                self._ensure_init()
                pygame.mixer.music.load(filepath)
                self._paused_at = None
                pygame.mixer.music.set_volume(self._volume)
                pygame.mixer.music.play(-1 if loop else 0)
            except (pygame.error, OSError) as error:
                raise RuntimeError(f'Could not play {filepath}: {error}') from error

    def pause(self):
        with self._lock:
            if self._init_done and pygame.mixer.music.get_busy():
                # Preserve the position before the mixer reports playback as inactive.
                self._paused_at = max(0, pygame.mixer.music.get_pos())
                pygame.mixer.music.pause()

    def resume(self):
        with self._lock:
            if self._paused_at is not None:
                pygame.mixer.music.unpause()
                self._paused_at = None

    def stop(self):
        with self._lock:
            if self._init_done:
                pygame.mixer.music.stop()
                # Release the audio file handle, which otherwise stays locked on Windows.
                pygame.mixer.music.unload()
            self._paused_at = None

    def playback_status(self):
        """Return playback state and elapsed time in whole seconds."""
        with self._lock:
            if self._paused_at is not None:
                return 'Pause', self._paused_at // 1000
            if self._init_done and pygame.mixer.music.get_busy():
                return 'Playing', max(0, pygame.mixer.music.get_pos()) // 1000
            return 'Stopped', 0

    def is_playing(self):
        with self._lock:
            if not self._init_done:
                return False
            return pygame.mixer.music.get_busy()

    def set_volume(self, v):
        """Set the volume on a scale from 0.0 to 1.0."""
        with self._lock:
            self._volume = max(0.0, min(1.0, v))
            if self._init_done:
                pygame.mixer.music.set_volume(self._volume)

    def get_volume(self):
        return self._volume
