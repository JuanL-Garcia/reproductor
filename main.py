import configparser
import curses
import sys
from config_manager import ConfigManager
from color_manager import ColorManager
from filesystem import FileSystem
from metadata import MetadataExtractor
from player import MusicPlayer
from ui import UI

def program(stdscr):
    try:
        curses.curs_set(0)
    except curses.error:
        pass

    # Load or create the configuration before initializing the palette.
    cfgm = ConfigManager()
    root = cfgm.ensure_config(stdscr)

    cm = ColorManager()
    cm.init_colors(cfgm.config)

    fs = FileSystem(root)
    meta = MetadataExtractor()
    player = MusicPlayer()

    ui = UI(stdscr, cm, fs, player, meta)
    ui.run()

if __name__ == '__main__':
    try:
        curses.wrapper(program)
    except (configparser.Error, curses.error, OSError, ValueError) as error:
        # The wrapper restores the terminal before startup errors are printed.
        print(f'Music Player: {error}', file=sys.stderr)
        sys.exit(1)
