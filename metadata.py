from mutagen.mp3 import MP3
from mutagen.id3 import ID3, ID3NoHeaderError

class MetadataExtractor:
    def extract(self, path):
        """
        Extrae metadatos básicos (Título, Artista, Álbum, Duración).
        Si no hay tags, devuelve valores por defecto.
        """
        result = {
            "Título": None,
            "Artista": None,
            "Álbum": None,
            "Duración": None
        }
        try:
            audio = MP3(path, ID3=ID3)
            # Títulos comunes
            titulo = audio.tags.get('TIT2') if audio.tags is not None else None
            artista = audio.tags.get('TPE1') if audio.tags is not None else None
            album = audio.tags.get('TALB') if audio.tags is not None else None

            result["Título"] = str(titulo) if titulo else os_path_basename(path)
            result["Artista"] = str(artista) if artista else "Desconocido"
            result["Álbum"] = str(album) if album else "Desconocido"
            # Duración en segundos -> mm:ss
            durata = int(audio.info.length) if audio.info and audio.info.length else 0
            result["Duración"] = f"{durata//60:02d}:{durata%60:02d}"
        except Exception:
            # Fallback simple si mutagen falla
            result["Título"] = os_path_basename(path)
            result["Artista"] = "Desconocido"
            result["Álbum"] = "Desconocido"
            result["Duración"] = "00:00"
        return result

def os_path_basename(path):
    import os
    return os.path.basename(path)
