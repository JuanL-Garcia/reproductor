import configparser
import curses
from pathlib import Path

from color_manager import MONO_PALETTE, PALETTE


CONFIG_FILE = Path('config.ini')


class ConfigManager:
    def __init__(self):
        # Music paths can contain literal percent signs.
        self.config = configparser.ConfigParser(interpolation=None, allow_no_value=True)

    def ensure_config(self, stdscr=None):
        """Load the music folder or prompt for it on the first launch."""
        if CONFIG_FILE.exists():
            with CONFIG_FILE.open(encoding='utf-8-sig') as config_file:
                self.config.read_file(config_file)
            path = self.config.get('GENERAL', 'music_dir')
            return self._music_folder(path)

        if stdscr is None:
            raise FileNotFoundError(
                f'{CONFIG_FILE} is missing and the music folder prompt is unavailable.'
            )

        path = self._prompt_for_folder(stdscr)
        folder = self._music_folder(path)
        self.config['GENERAL'] = {'music_dir': path}
        self.config['PALETTE'] = {'mode': 'auto', 'orange_rgb': '#FF8000', **PALETTE}
        self.config['PALETTE_MONO'] = MONO_PALETTE
        with CONFIG_FILE.open('w', encoding='utf-8') as config_file:
            self.config.write(config_file)
        return folder

    @staticmethod
    def _music_folder(path):
        if not path:
            raise ValueError('Enter a music folder path.')
        folder = Path(path).expanduser()
        if not folder.is_dir():
            raise ValueError(f'Music folder is unavailable: {folder}')
        return str(folder)

    @staticmethod
    def _prompt_for_folder(stdscr):
        stdscr.clear()
        stdscr.addstr(0, 0, f"'{CONFIG_FILE}' is missing. Creating it now.")
        stdscr.addstr(2, 0, 'Enter the absolute or relative path to your music folder:')
        stdscr.refresh()
        curses.echo()
        try:
            try:
                curses.curs_set(1)
            except curses.error:
                pass
            return stdscr.getstr(3, 0).decode(stdscr.encoding).strip()
        finally:
            # Restore the normal UI input mode even if reading the path fails.
            curses.noecho()
            try:
                curses.curs_set(0)
            except curses.error:
                pass
