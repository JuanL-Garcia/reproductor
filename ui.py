import curses
from unicodedata import category, east_asian_width


MIN_WIDTH = 78
MIN_HEIGHT = 21
KEY_GUIDE = (
    '←/→ Panel   ↑/↓ Navigate   Enter Play   p Pause   r Resume',
    's Stop   +/− Volume   Shift+R Refresh   q Quit',
)


def fit_label(label, width):
    """Fit a label into the available terminal cells."""
    result = []
    used = 0
    for char in label:
        kind = category(char)
        if kind.startswith('C'):
            char, kind = ' ', 'Zs'
        if kind in ('Mn', 'Me'):
            cells = 0
        elif east_asian_width(char) in ('W', 'F'):
            cells = 2
        else:
            cells = 1
        if used + cells > width:
            while result and used >= width:
                used -= result.pop()[1]
            return ''.join(char for char, _ in result) + '…' + ' ' * (width - used - 1)
        result.append((char, cells))
        used += cells
    return ''.join(char for char, _ in result) + ' ' * (width - used)


def slider(width, fraction):
    marker = round(max(0, min(1, fraction)) * (width - 1))
    return '─' * marker + '■' + '─' * (width - marker - 1)


def timestamp(seconds):
    minutes, seconds = divmod(seconds, 60)
    return f'{minutes}:{seconds:02d}'


class UI:
    def __init__(self, stdscr, color_mgr, fs, player, meta):
        self.stdscr = stdscr
        self.colors = color_mgr
        self.fs = fs
        self.player = player
        self.meta = meta
        self.folders = []
        self.tracks = []
        self.folder_index = 0
        self.track_index = 0
        self.folder_top = 0
        self.track_top = 0
        self.active_panel = 'Folders'
        self.playing_meta = {}
        self.duration = 0
        self.error = ''

    def refresh_lists(self):
        selected = self.folders[self.folder_index] if self.folders else ''
        self.folders = [''] + self.fs.list_folders()
        self.folder_index = self.folders.index(selected) if selected in self.folders else 0
        self.refresh_tracks()

    def refresh_tracks(self):
        self.tracks = self.fs.list_tracks(self.folders[self.folder_index])
        self.track_index = 0
        self.track_top = 0

    def write(self, y, x, text, attr=0):
        # A resize can invalidate coordinates between measuring and drawing.
        try:
            self.stdscr.addstr(y, x, text, attr)
        except curses.error:
            pass

    def draw_panel(self, title, x, width, rows, entries, index, top):
        focused = self.active_panel == title
        panel = title.lower()

        panel_attr = self.colors.get(f'{panel}_panel')
        selected_attr = self.colors.get(f'{panel}_selected')
        border = panel_attr | (curses.A_BOLD if focused else curses.A_NORMAL)

        # Clamp the viewport after a resize and keep the selected row visible.
        top = max(0, min(top, len(entries) - rows))
        top = min(top, index)
        top = max(top, index - rows + 1)
        heading = f'─ {title} '
        self.write(1, x, '┌' + heading.ljust(width - 2, '─') + '┐', border)

        for row in range(rows):
            entry_index = top + row
            name = entries[entry_index] if entry_index < len(entries) else ''
            selected = entry_index == index and entry_index < len(entries)
            if title == 'Tracks' and name:
                prefix = f'{entry_index + 1:>3}  '
            else:
                prefix = ''
            prefix = prefix if len(prefix) <= width - 43 else ''
            marker = '▸' if selected else ' '
            label = marker + ' ' + prefix + fit_label(name, width - 4 - len(prefix))
            attr = selected_attr if selected else panel_attr
            self.write(2 + row, x, '│', border)
            self.write(2 + row, x + 1, label, attr)
            self.write(2 + row, x + width - 1, '│', border)

        up = '↑' if top else '─'
        down = '↓' if top + rows < len(entries) else '─'
        self.write(2 + rows, x, '└' + up + '─' * (width - 4) + down + '┘', border)
        return top

    def draw(self, status, elapsed):
        screen = self.stdscr
        # Build the frame in curses' window buffer and refresh once at the end.
        screen.erase()
        height, width = screen.getmaxyx()
        usable_width = width - 2
        if height < MIN_HEIGHT or width < MIN_WIDTH:
            message = f'Resize terminal to {MIN_WIDTH} × {MIN_HEIGHT} or larger. Press q to quit.'
            self.write(0, 0, fit_label(message, max(1, width - 1)))
            screen.refresh()
            return

        title = 'Music Player'
        self.write(0, 1, title.center(usable_width), self.colors.get('title') | curses.A_BOLD)
        rows = height - 11
        folder_width = max(24, (usable_width - 1) // 3)
        track_width = usable_width - folder_width - 1
        self.folder_top = self.draw_panel(
            'Folders', 1, folder_width, rows,
            [folder or '.' for folder in self.folders], self.folder_index, self.folder_top,
        )
        self.track_top = self.draw_panel(
            'Tracks', folder_width + 2, track_width, rows,
            self.tracks, self.track_index, self.track_top,
        )

        labels = (('Song', 'Título'), ('Artist', 'Artista'), ('Album', 'Álbum'))
        for row, (label, key) in enumerate(labels, start=3 + rows):
            value = self.playing_meta.get(key) or '—'
            self.write(
                row, 1, fit_label(f'{label:<8} {value}', usable_width),
                self.colors.get('song_info'),
            )

        volume = self.player.get_volume()
        percent = round(volume * 100)
        if self.duration:
            elapsed = min(elapsed, self.duration)
        current, total = timestamp(elapsed), timestamp(self.duration)
        volume_control = f'vol {slider(12, volume)} {percent:>3}%'
        available = usable_width - len(volume_control) - len(current) - len(total) - 6
        progress = slider(max(1, available), elapsed / self.duration if self.duration else 0)
        controls_y = 6 + rows
        self.write(controls_y, 1, volume_control, self.colors.get('volume'))
        self.write(
            controls_y, 1 + len(volume_control) + 4,
            f'{current} {progress} {total}', self.colors.get('progress'),
        )
        self.write(
            7 + rows, 1, status.center(usable_width),
            self.colors.get('status') | curses.A_BOLD,
        )
        if self.error:
            self.write(8 + rows, 1, fit_label(self.error, usable_width))
        guide_attr = self.colors.get('key_guide')
        self.write(9 + rows, 1, KEY_GUIDE[0], guide_attr)
        self.write(10 + rows, 1, KEY_GUIDE[1], guide_attr)
        screen.refresh()

    def move(self, direction):
        if self.active_panel == 'Folders':
            new_index = max(0, min(self.folder_index + direction, len(self.folders) - 1))
            if new_index != self.folder_index:
                self.folder_index = new_index
                self.refresh_tracks()
        elif self.tracks:
            self.track_index = max(0, min(self.track_index + direction, len(self.tracks) - 1))

    def play_selected(self):
        if not self.tracks:
            return
        path = self.fs.full_path(self.folders[self.folder_index], self.tracks[self.track_index])
        try:
            self.player.play(path)
        except Exception as error:
            self.error = str(error)
            return
        self.playing_meta = self.meta.extract(path)
        minutes, seconds = self.playing_meta['Duración'].split(':')
        self.duration = int(minutes) * 60 + int(seconds)

    def run(self):
        # Poll even without input so playback progress can advance on screen.
        self.stdscr.timeout(100)
        self.refresh_lists()
        last_frame = None
        try:
            while True:
                status = self.player.playback_status()
                # Time is reported in whole seconds. Idle polls leave the frame intact.
                frame = (status, self.stdscr.getmaxyx())
                if frame != last_frame:
                    self.draw(*status)
                    last_frame = frame
                key = self.stdscr.getch()
                if key == -1:
                    continue
                if key in (ord('q'), 27):
                    break

                self.error = ''
                if key in (curses.KEY_LEFT, ord('h')):
                    self.active_panel = 'Folders'
                elif key in (curses.KEY_RIGHT, ord('l')):
                    self.active_panel = 'Tracks'
                elif key in (curses.KEY_UP, ord('k')):
                    self.move(-1)
                elif key in (curses.KEY_DOWN, ord('j')):
                    self.move(1)
                elif key in (10, 13, curses.KEY_ENTER):
                    self.play_selected()
                elif key == ord('p'):
                    self.player.pause()
                elif key == ord('r'):
                    self.player.resume()
                elif key == ord('s'):
                    self.player.stop()
                    self.playing_meta = {}
                    self.duration = 0
                elif key in (ord('+'), ord('=')):
                    self.player.set_volume(self.player.get_volume() + 0.1)
                elif key == ord('-'):
                    self.player.set_volume(self.player.get_volume() - 0.1)
                elif key == ord('R'):
                    self.refresh_lists()

                # Input may change the selection or metadata without changing playback time.
                last_frame = None
        finally:
            self.player.stop()
