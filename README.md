# Music Player

[Español](#español) · [English](#english)

## Español

Reproductor de música local para terminal. Usa una terminal UTF-8 de al menos **78 columnas × 21 filas**.

### Instalación y arranque

Instala [Python 3.13](https://www.python.org/downloads/) y abre una terminal en la raíz del repositorio.

**Windows (PowerShell)**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**Linux**

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

En Linux, Python debe incluir los módulos `venv` y `curses`. Al iniciar por primera vez, escribe la ruta de tu música. La aplicación guarda la ruta y la paleta en `config.ini` en el directorio desde el que la ejecutas. Las rutas relativas se resuelven desde ese mismo directorio.

### Controles y configuración

| Teclas | Acción |
| --- | --- |
| ← / → | Cambiar de panel |
| ↑ / ↓ | Mover la selección y desplazar la lista |
| Enter | Reproducir la pista seleccionada |
| p / r / s | Pausar, reanudar o detener |
| + / - | Ajustar el volumen |
| Shift+R | Recargar el catálogo |
| q / Esc | Salir |

`[GENERAL]` define `music_dir`. En `[PALETTE]` y `[PALETTE_MONO]`, cada par se escribe como **texto, fondo**. El modo `auto` intenta aplicar la paleta principal con el naranja definido en `orange_rgb`. Si la terminal no admite esa paleta, entra la de blanco y negro. Usa `mode = mono` para seleccionarla directamente. Reinicia después de editar el archivo.

### Funcionamiento técnico

- `main.py` abre la sesión de terminal con `curses.wrapper()` y conecta configuración, colores, catálogo, audio e interfaz. El wrapper restaura la terminal al salir.
- `config_manager.py` carga o crea `config.ini`. `color_manager.py` convierte los pares configurados en atributos de terminal y aplica la alternativa monocromática cuando hace falta.
- `filesystem.py` lista las carpetas inmediatas. La entrada `.` muestra las pistas directamente en la raíz. El filtro incluye MP3, WAV, OGG, FLAC y M4A; la reproducción efectiva depende de los decodificadores de la compilación de SDL_mixer.
- `player.py` inicia el mezclador al reproducir la primera pista y conserva la posición al pausar. `metadata.py` extrae las etiquetas y la duración. Si faltan etiquetas, muestra el nombre del archivo y `Unknown` para artista y álbum.
- `ui.py` espera entrada hasta 100 ms por vuelta para consultar el avance aunque nadie pulse una tecla. Redibuja al cambiar el estado, el segundo transcurrido o las dimensiones, y vuelve a dibujar tras la entrada de teclado. Calcula el área visible de los paneles y presenta el cuadro completo con una sola llamada a `refresh()`.

Consulta las [dependencias y documentación oficial](#dependencias--dependencies).

## English

A local music player for the terminal. Use a UTF-8 terminal with at least **78 columns × 21 rows**.

### Installation and launch

Install [Python 3.13](https://www.python.org/downloads/) and open a terminal at the repository root.

**Windows (PowerShell)**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

**Linux**

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

On Linux, Python must include the `venv` and `curses` modules. On first launch, enter the path to your music. The app saves the path and palette to `config.ini` in the working directory. It resolves relative music paths from that directory.

### Controls and configuration

| Keys | Action |
| --- | --- |
| ← / → | Switch panels |
| ↑ / ↓ | Move the selection and scroll the list |
| Enter | Play the selected track |
| p / r / s | Pause, resume, or stop |
| + / - | Adjust volume |
| Shift+R | Refresh the library |
| q / Esc | Quit |

`[GENERAL]` defines `music_dir`. Each pair in `[PALETTE]` and `[PALETTE_MONO]` is written as **foreground, background**. In `auto` mode, the app tries the main palette with the orange defined by `orange_rgb` and falls back to black and white if the terminal cannot apply it. Set `mode = mono` to select black and white directly. Restart the app after editing the file.

### Technical overview

- `main.py` starts the terminal session with `curses.wrapper()` and connects configuration, colors, the library, audio, and the UI. The wrapper restores the terminal at exit.
- `config_manager.py` loads or creates `config.ini`. `color_manager.py` maps configured pairs to terminal attributes and applies the monochrome fallback when needed.
- `filesystem.py` lists immediate subfolders. The `.` entry shows tracks directly in the library root. The filter includes MP3, WAV, OGG, FLAC, and M4A. Playback depends on the decoders in the installed SDL_mixer build.
- `player.py` starts the mixer on the first play request and saves the playback position when paused. `metadata.py` reads tags and duration. Missing tags fall back to the filename and `Unknown` for artist and album.
- `ui.py` waits for input for up to 100 ms per iteration, so it can read progress without a keypress. It redraws when playback state, elapsed seconds, or dimensions change, and redraws after keyboard input. It calculates the visible panel areas and presents the entire frame with one `refresh()` call.

See the [dependencies and official documentation](#dependencias--dependencies).

## Dependencias / Dependencies

| Componente / Component | Uso / Purpose | Documentación oficial / Official documentation |
| --- | --- | --- |
| Python `curses` | Interfaz de terminal / Terminal UI | [Python documentation](https://docs.python.org/3.13/library/curses.html) |
| windows-curses 2.4.1 | Extensión de `curses` para Windows con PDCurses / Windows `curses` extension using PDCurses | [windows-curses](https://pypi.org/project/windows-curses/2.4.1/) · [PDCurses](https://pdcurses.org/) |
| pygame 2.6.1 | Reproducción de audio mediante SDL_mixer / Audio playback through SDL_mixer | [pygame.mixer.music](https://www.pygame.org/docs/ref/music.html) · [SDL_mixer](https://github.com/libsdl-org/SDL_mixer) |
| Mutagen 1.47.0 | Etiquetas y duración / Tags and duration | [Mutagen documentation](https://mutagen.readthedocs.io/en/latest/) |
