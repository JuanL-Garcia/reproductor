import os

AUDIO_EXTS = ('.mp3', '.wav', '.ogg', '.flac', '.m4a')

class FileSystem:
    def __init__(self, root):
        self.root = os.path.expanduser(root)

    def list_folders(self):
        """Lista carpetas dentro de root (no recursivo)."""
        try:
            items = os.listdir(self.root)
        except FileNotFoundError:
            return []
        folders = [f for f in items if os.path.isdir(os.path.join(self.root, f))]
        return sorted(folders)

    def list_tracks(self, folder):
        """Lista pistas con extensión de audio en folder (no recursivo)."""
        target = os.path.join(self.root, folder) if folder else self.root
        try:
            items = os.listdir(target)
        except FileNotFoundError:
            return []
        tracks = [f for f in items if os.path.isfile(os.path.join(target, f)) and f.lower().endswith(AUDIO_EXTS)]
        return sorted(tracks)

    def full_path(self, folder, filename):
        if folder:
            return os.path.join(self.root, folder, filename)
        return os.path.join(self.root, filename)
