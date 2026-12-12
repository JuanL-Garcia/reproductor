import os

AUDIO_EXTS = ('.mp3', '.wav', '.ogg', '.flac', '.m4a')

class FileSystem:
    def __init__(self, root):
        self.root = os.path.expanduser(root)

    def list_folders(self):
        """List immediate subfolders of the music library."""
        try:
            items = os.listdir(self.root)
        except (FileNotFoundError, NotADirectoryError):
            return []
        folders = [
            name for name in items if os.path.isdir(os.path.join(self.root, name))
        ]
        return sorted(folders)

    def list_tracks(self, folder):
        """List audio candidates directly inside the selected folder."""
        target = os.path.join(self.root, folder) if folder else self.root
        try:
            items = os.listdir(target)
        except (FileNotFoundError, NotADirectoryError):
            return []
        tracks = [
            name for name in items
            if name.lower().endswith(AUDIO_EXTS)
            and os.path.isfile(os.path.join(target, name))
        ]
        return sorted(tracks)

    def full_path(self, folder, filename):
        if folder:
            return os.path.join(self.root, folder, filename)
        return os.path.join(self.root, filename)
