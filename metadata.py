from os.path import basename

from mutagen import File, MutagenError


class MetadataExtractor:
    def extract(self, path):
        """Read display metadata, with defaults for missing tags or unreadable files."""
        result = {
            'Título': basename(path),
            'Artista': 'Unknown',
            'Álbum': 'Unknown',
            'Duración': '00:00',
        }
        try:
            audio = File(path, easy=True)
            if audio is None:
                return result

            seconds = int(getattr(audio.info, 'length', 0) or 0)
            minutes, seconds = divmod(seconds, 60)
            result['Duración'] = f'{minutes:02d}:{seconds:02d}'

            tags = audio.tags or {}
            fields = (('Título', 'title'), ('Artista', 'artist'), ('Álbum', 'album'))
            # WAV can expose raw ID3 frames even when easy tags were requested.
            if any(tag in tags for tag in ('TIT2', 'TPE1', 'TALB')):
                fields = (('Título', 'TIT2'), ('Artista', 'TPE1'), ('Álbum', 'TALB'))
            for label, key in fields:
                values = tags.get(key)
                if values:
                    result[label] = str(getattr(values, 'text', values)[0])
        except (MutagenError, OSError, ValueError):
            # An unreadable tag should not interrupt playback.
            pass
        return result
