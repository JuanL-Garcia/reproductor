import curses
import time

class UI:
    """
    Controla la interface con curses: navegación por carpetas/tracks,
    reproducción y controles (p pausa, r resume, s stop, q quit, +/- volumen).
    """

    def __init__(self, stdscr, color_mgr, fs: 'FileSystem', player: 'MusicPlayer', meta: 'MetadataExtractor'):
        self.stdscr = stdscr
        self.colors = color_mgr
        self.fs = fs
        self.player = player
        self.meta = meta

        self.folders = []
        self.tracks = []
        self.selected_folder_idx = 0
        self.selected_track_idx = 0
        self.current_playing = None  # path completo
        self.playing_meta = {}

    def refresh_lists(self):
        self.folders = [""] + self.fs.list_folders()  # "" representa root (sin carpeta)
        if self.selected_folder_idx >= len(self.folders):
            self.selected_folder_idx = 0
        sel_folder = self.folders[self.selected_folder_idx]
        self.tracks = self.fs.list_tracks(sel_folder)
        if self.selected_track_idx >= len(self.tracks):
            self.selected_track_idx = 0

    def draw(self):
        self.stdscr.clear()
        h, w = self.stdscr.getmaxyx()

        # Para pintar toda la linea de un color de fondo se crea una cadena de espacios del ancho de la terminal
        # posteriormente se pinta la cadena vacia en la posicion deseada con el color de fondo y luego se pinta el texto por encima
        bgrnstrTitle = " " * w
        title = "Reproductor de Música - Beta v0.1"
        self.stdscr.addstr(0, 0, bgrnstrTitle, self.colors.get("NARANJA"))
        self.stdscr.addstr(0, max(0, (w - len(title)) // 2), title, curses.A_BOLD | self.colors.get("NARANJA"))
        # columnas
        col_width = max(20, int(w * 0.4))
        #calcula division de columnas
        weigthFolderList = (40 * w) // 100
        weigthSongsList = (w - weigthFolderList) + 1
        # Folders
        strFolderList = "+----Folders" + "-" * (weigthFolderList - 15) + "+ "
        strSongsList = "+----Tracks" + "-" * (weigthSongsList - 15) + "+ "    
        self.stdscr.addstr(1, 1, strFolderList + strSongsList, curses.A_BOLD | self.colors.get("AZUL_SUAVE"))
        #self.stdscr.addstr(2, 1, "Carpetas:", curses.A_BOLD | self.colors.get("AZUL_SUAVE"))
        for i, f in enumerate(self.folders[: h - 8]):
            marker = "|->" if i == self.selected_folder_idx else "|  "
            display = f"{marker}{f or '.'}"
            attr = curses.A_REVERSE if i == self.selected_folder_idx else self.colors.get("AZUL_SUAVE")
            strFolderName = display + " " * (weigthFolderList - len(display) - 3) + "|"
            #self.stdscr.addstr(3 + i, 1, display[:col_width - 2], attr)
            self.stdscr.addstr(2 + i, 1, strFolderName, attr)

        # Tracks
        #self.stdscr.addstr(2, col_width + 2, "Pistas:", curses.A_BOLD | self.colors.get("AZUL_SUAVE"))
        for j, t in enumerate(self.tracks[: h - 8]):
            marker = "|▶" if j == self.selected_track_idx else "|  "
            display = f"{marker}{t}"
            attr = curses.A_REVERSE if j == self.selected_track_idx else curses.A_NORMAL
            strTrackName = display + " " * (weigthSongsList - len(display) - 4) + "|"
            #self.stdscr.addstr(3 + j, col_width + 2, display[: w - col_width - 4], attr)
            self.stdscr.addstr(2 + j, col_width, strTrackName, attr)

        # Estado de reproducción
        status_y = h - 4
        vol_percent = int(self.player.get_volume() * 100)
        status = f"Vol: {vol_percent}% | Reproduciendo: {self.playing_meta.get('Título', '-')}"
        self.stdscr.addstr(status_y, 1, status, self.colors.get("NARANJA"))
        # metadatos si hay
        meta_lines = [
            f"Artista: {self.playing_meta.get('Artista', '-')}",
            f"Álbum: {self.playing_meta.get('Álbum', '-')}",
            f"Duración: {self.playing_meta.get('Duración', '-')}"
        ]
        for i, ml in enumerate(meta_lines):
            self.stdscr.addstr(status_y + 1 + i, 1, ml)

        self.stdscr.refresh()

    def run(self):
        curses.curs_set(0)
        self.refresh_lists()
        self.draw()

        while True:
            key = self.stdscr.getch()
            if key in (curses.KEY_UP, ord('k')):
                # Mover arriba en tracks o folders segun foco: usaremos pestaña simple: si hay focus en tracks (columna derecha) detectamos por posición del cursor?
                # Para simplicidad: si tracks no vacios y selected_track_idx > 0 mueva track, si no mueva folder
                if self.tracks and self.selected_track_idx > 0:
                    self.selected_track_idx -= 1
                else:
                    if self.selected_folder_idx > 0:
                        self.selected_folder_idx -= 1
                        self.selected_track_idx = 0
                        self.refresh_lists()
                self.draw()
            elif key in (curses.KEY_DOWN, ord('j')):
                if self.tracks and self.selected_track_idx < len(self.tracks) - 1:
                    self.selected_track_idx += 1
                else:
                    if self.selected_folder_idx < len(self.folders) - 1:
                        self.selected_folder_idx += 1
                        self.selected_track_idx = 0
                        self.refresh_lists()
                self.draw()
            elif key in (curses.KEY_RIGHT, ord('l')):
                # mover foco a tracks: si hay tracks, poner selected_track_idx=0
                if self.tracks:
                    self.selected_track_idx = min(self.selected_track_idx, len(self.tracks) - 1)
                self.draw()
            elif key in (curses.KEY_LEFT, ord('h')):
                # mover foco a folders (ya es implícito)
                self.draw()
            elif key in (10, 13):  # Enter: reproducir
                if not self.tracks:
                    continue
                folder = self.folders[self.selected_folder_idx]
                filename = self.tracks[self.selected_track_idx]
                full = self.fs.full_path(folder, filename)
                try:
                    self.player.play(full)
                    self.current_playing = full
                    self.playing_meta = self.meta.extract(full)
                except Exception as e:
                    self.stdscr.addstr(1, 1, f"Error al reproducir: {e}")
                self.draw()
            elif key in (ord('p'),):
                self.player.pause()
                self.draw()
            elif key in (ord('r'),):
                self.player.resume()
                self.draw()
            elif key in (ord('s'),):
                self.player.stop()
                self.current_playing = None
                self.playing_meta = {}
                self.draw()
            elif key in (ord('+'), ord('=')):
                v = min(1.0, self.player.get_volume() + 0.1)
                self.player.set_volume(v)
                self.draw()
            elif key in (ord('-'),):
                v = max(0.0, self.player.get_volume() - 0.1)
                self.player.set_volume(v)
                self.draw()
            elif key in (ord('q'), 27):  # q o ESC
                try:
                    self.player.stop()
                except Exception:
                    pass
                break
            elif key in (ord('R'),):
                # refrescar lista
                self.refresh_lists()
                self.draw()
            else:
                # otras teclas no usadas
                pass
