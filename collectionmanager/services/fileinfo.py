"""Track information
"""
import dataclasses
import pathlib

import mutagen
import mutagen.mp3
import mutagen.flac

from collectionmanager import enums


@dataclasses.dataclass
class AlbumArt:
    """Class holding album art information
    """
    mime_type: str
    data: bytes


@dataclasses.dataclass
class FileInfo:
    """Class holding the track information
    """
    type: enums.FileType | None = None
    artist: str | None = None
    album_artist: str | None = None
    album: str | None = None
    year: int | None = None
    disk_number: int | None = None
    title: str | None = None
    number: int | None = None
    compilation: bool | None = False
    album_art: AlbumArt | None = None

    @staticmethod
    def from_file(file: str | pathlib.Path) -> FileInfo | None:
        """Read the track information from a file.

        :param file: The file.
        :return: The track information
        """
        data = mutagen.File(file)

        if isinstance(data, mutagen.mp3.MP3):
            return FileInfo.parse_mp3_file(data)
        elif isinstance(data, mutagen.flac.FLAC):
            return FileInfo.parse_flac_file(data)
        else:
            raise ValueError("Unsupported file type")

    @staticmethod
    def parse_mp3_file(data: mutagen.FileType) -> FileInfo:
        info = FileInfo()
        info.type = enums.FileType.MP3
        info.artist = data['TPE1'][0] if 'TPE1' in data else None
        info.album_artist = data['TPE2'][0] if 'TPE2' in data else None
        info.album = data['TALB'][0] if 'TALB' in data else None
        if 'TDRC' in data:
            try:
                info.year = int(str(data['TDRC'][0]))
            except ValueError:
                pass
        if 'TPOS' in data:
            try:
                info.disk_number = int(str(data['TPOS'][0]))
            except ValueError:
                pass
        if 'TRCK' in data:
            try:
                info.number = int(str(data['TRCK'][0]))
            except ValueError:
                pass
        info.title = data['TIT2'][0] if 'TIT2' in data else None
        if 'APIC:' in data:
            info.album_art = AlbumArt(data['APIC:'].mime, data['APIC:'].data)
        info.compilation = data['TCMP'][0] == '1' if 'TCMP' in data else False

        return info

    @staticmethod
    def parse_flac_file(data: mutagen.FileType) -> FileInfo:
        info = FileInfo()
        info.type = enums.FileType.FLAC
        info.artist = data['artist'][0] if 'artist' in data else None
        info.album_artist = data['albumartist'][0] if 'albumartist' in data else None
        info.album = data['album'][0] if 'album' in data else None
        if 'date' in data:
            try:
                info.year = int(str(data['date'][0]))
            except ValueError:
                pass
        if 'discnumber' in data:
            try:
                info.disk_number = int(str(data['discnumber'][0]))
            except ValueError:
                pass
        if 'tracknumber' in data:
            try:
                info.number = int(str(data['tracknumber'][0]))
            except ValueError:
                pass
        info.title = data['title'][0] if 'title' in data else None
        if data.pictures:
            info.album_art = AlbumArt(data.pictures[0].mime, data.pictures[0].data)
        info.compilation = data['compilation'][0] == '1' if 'compilation' in data else False

        return info
