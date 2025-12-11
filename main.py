import curses
from config_manager import ConfigManager
from color_manager import ColorManager
from filesystem import FileSystem
from metadata import MetadataExtractor
from player import MusicPlayer
from ui import UI

def program(stdscr):
    # Inicializaciones curses y colores
    curses.curs_set(0)
    cm = ColorManager()
    cm.init_colors()

    # Cargar/crear config (pedirá ruta si no hay config.ini)
    cfgm = ConfigManager()
    root = cfgm.ensure_config(stdscr)

    # Inicializar subsistemas
    fs = FileSystem(root)
    meta = MetadataExtractor()
    player = MusicPlayer()

    # UI principal
    ui = UI(stdscr, cm, fs, player, meta)
    ui.run()

if __name__ == '__main__':
    curses.wrapper(program)
