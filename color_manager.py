import curses


PALETTE = {
    'title': 'black, orange',
    'folders_panel': 'orange, black',
    'folders_selected': 'black, white',
    'tracks_panel': 'white, black',
    'tracks_selected': 'black, orange',
    'song_info': 'orange, black',
    'volume': 'orange, black',
    'progress': 'orange, black',
    'status': 'white, black',
    'key_guide': 'white, black',
}
MONO_PALETTE = dict.fromkeys(PALETTE, 'white, black')
MONO_PALETTE.update(dict.fromkeys(
    ('title', 'folders_selected', 'tracks_selected'), 'black, white'
))

BASIC_COLORS = {
    'black': curses.COLOR_BLACK,
    'red': curses.COLOR_RED,
    'green': curses.COLOR_GREEN,
    'yellow': curses.COLOR_YELLOW,
    'blue': curses.COLOR_BLUE,
    'magenta': curses.COLOR_MAGENTA,
    'cyan': curses.COLOR_CYAN,
    'white': curses.COLOR_WHITE,
}

LEGACY_ROLES = {
    'NARANJA': 'title',
    'AZUL_SUAVE': 'folders_panel',
    'NARANJA_FONDO': 'tracks_selected',
    'NEGRO': 'status',
}


class ColorManager:
    def __init__(self):
        self.colors = {}

    def init_colors(self, config=None):
        palette = self._read_section(config, 'PALETTE', 'PALLETE')
        mono = self._read_section(config, 'PALETTE_MONO', 'PALLETE_MONO')
        mono_pairs = {
            role: mono.get(role) or default for role, default in MONO_PALETTE.items()
        }
        # Keep a usable set of attributes even when curses cannot create color pairs.
        self.colors = {
            role: curses.A_REVERSE if pair.replace(' ', '').lower() == 'black,white'
            else curses.A_NORMAL
            for role, pair in mono_pairs.items()
        }

        try:
            if not curses.has_colors():
                return
            curses.start_color()
        except curses.error:
            return

        mode = (palette.get('mode') or 'auto').strip().lower()
        if mode == 'auto':
            pairs = {role: palette.get(role) or default for role, default in PALETTE.items()}
            try:
                colors = BASIC_COLORS.copy()
                if any('orange' in self._color_names(pair) for pair in pairs.values()):
                    colors['orange'] = self._init_orange(palette.get('orange_rgb') or '#FF8000')
                self.colors = self._init_pairs(pairs, colors)
                return
            except (curses.error, KeyError, ValueError):
                pass

        try:
            self.colors = self._init_pairs(
                mono_pairs, {name: BASIC_COLORS[name] for name in ('black', 'white')}
            )
        except (curses.error, KeyError, ValueError):
            pass

    @staticmethod
    def _read_section(config, name, alternate):
        # Accept the section spelling written by older versions of the app.
        if config is not None:
            if name in config:
                return config[name]
            if alternate in config:
                return config[alternate]
        return {}

    @staticmethod
    def _color_names(pair):
        foreground, background = pair.split(',')
        return foreground.strip().lower(), background.strip().lower()

    @staticmethod
    def _init_orange(value):
        orange_index = 9
        if curses.COLORS <= orange_index or not curses.can_change_color():
            raise ValueError('Custom orange is unavailable.')
        hex_value = value.strip().removeprefix('#')
        if len(hex_value) != 6 or any(char not in '0123456789abcdefABCDEF' for char in hex_value):
            raise ValueError('Expected a six-digit RGB color.')
        rgb = [round(int(hex_value[i:i + 2], 16) * 1000 / 255) for i in (0, 2, 4)]
        curses.init_color(orange_index, *rgb)
        return orange_index

    def _init_pairs(self, palette, colors):
        pairs = {}
        attributes = {}
        for role, value in palette.items():
            foreground, background = self._color_names(value)
            pair = colors[foreground], colors[background]
            if pair not in pairs:
                index = len(pairs) + 1
                if index >= curses.COLOR_PAIRS:
                    raise ValueError('Too few color pairs.')
                curses.init_pair(index, *pair)
                pairs[pair] = curses.color_pair(index)
            attributes[role] = pairs[pair]
        return attributes

    def get(self, name):
        return self.colors.get(LEGACY_ROLES.get(name, name), curses.A_NORMAL)
