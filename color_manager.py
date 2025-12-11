import curses

class ColorManager:
    def __init__(self):
        self.colors = {}

    def init_colors(self):
        # Iniciar soporte de color
        if curses.has_colors():
            curses.start_color()
            # Si se puede cambiar colores, definir algunos
            if curses.can_change_color() and curses.COLORS >= 10:
                try:
                    curses.init_color(9, 1000, 500, 0)    # naranja
                    curses.init_color(10, 500, 500, 1000) # azul suave
                except Exception:
                    pass

            # Definir pares de color (fondo/foreground)
            try:
                curses.init_pair(1, curses.COLOR_BLACK, 9)
                curses.init_pair(2, curses.COLOR_BLACK, 10)
                curses.init_pair(3, curses.COLOR_WHITE, 9)
                curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLACK)
            except Exception:
                # en sistemas sin soporte total, puede lanzar
                pass

            # Mapear nombres a pares (si falla, usar atributos por defecto)
            self.colors = {
                "NARANJA": curses.color_pair(1) if curses.has_colors() else curses.A_BOLD,
                "AZUL_SUAVE": curses.color_pair(2) if curses.has_colors() else curses.A_NORMAL,
                "NARANJA_FONDO": curses.color_pair(3) if curses.has_colors() else curses.A_REVERSE,
                "NEGRO": curses.color_pair(4) if curses.has_colors() else curses.A_NORMAL
            }
        else:
            self.colors = {
                "NARANJA": curses.A_BOLD,
                "AZUL_SUAVE": curses.A_NORMAL,
                "NARANJA_FONDO": curses.A_REVERSE,
                "NEGRO": curses.A_NORMAL
            }

    def get(self, name):
        return self.colors.get(name, curses.A_NORMAL)
