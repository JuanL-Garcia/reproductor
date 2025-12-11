import configparser
import os

CONFIG_FILE = 'config.ini'

class ConfigManager:
    def __init__(self):
        self.config = configparser.ConfigParser()

    def ensure_config(self, stdscr=None):
        """
        Si no existe config.ini solicita la ruta (si stdscr es provisto),
        la guarda y devuelve la ruta. Si ya existe, devuelve la ruta.
        """
        if not os.path.exists(CONFIG_FILE):
            if stdscr is None:
                raise FileNotFoundError(f"{CONFIG_FILE} no existe y no hay stdscr para pedir la ruta.")
            stdscr.clear()
            stdscr.addstr(0, 0, f"No se encontró '{CONFIG_FILE}'. Creando uno nuevo.", )
            stdscr.addstr(2, 0, "Escribe la ruta absoluta (o relativa) de tu carpeta de música: ")
            stdscr.refresh()
            curses_echo = False
            try:
                import curses
                curses.echo()
                curses.curs_set(1)
                curses_echo = True
            except Exception:
                pass
            path_bytes = stdscr.getstr(3, 0)
            try:
                path = path_bytes.decode('utf-8')
            except Exception:
                path = path_bytes if isinstance(path_bytes, str) else '.'
            # restaurar curses
            try:
                if curses_echo:
                    curses.noecho()
                    curses.curs_set(0)
            except Exception:
                pass
            self.config['GENERAL'] = {'directorio_musica': path}
            with open(CONFIG_FILE, 'w') as f:
                self.config.write(f)
            return os.path.expanduser(path)

        # si existe
        self.config.read(CONFIG_FILE)
        return os.path.expanduser(self.config.get('GENERAL', 'directorio_musica'))
