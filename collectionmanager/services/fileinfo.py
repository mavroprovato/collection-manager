"""Track information
"""
import dataclasses
import pathlib

import mutagen
import mutagen.mp3
import mutagen.flac

from collectionmanager import enums


def load(path: pathlib.Path | str) -> FileInfo:
    """Loads the file info.

    :param path: Path of the file to load.
    :return: The file info.
    """
    path = pathlib.Path(path) if isinstance(path, str) else path
    info = mutagen.File(path)

    if isinstance(info, mutagen.mp3.MP3):
        return Mp3FileInfo(path, info)
    elif isinstance(info, mutagen.flac.FLAC):
        return FlacFileInfo(path, info)
    else:
        return FileInfo(path, info)


@dataclasses.dataclass
class AlbumArt:
    """Class holding album art information
    """
    mime_type: str
    data: bytes


class FileInfo:
    """Class holding album information
    """
    def __init__(self, path: pathlib.Path, info: mutagen.FileType):
        """Initialize the file info.
        """
        self.path = path
        self._info = info

    @property
    def type(self) -> enums.FileType:
        """Return the file type

        :return: The file type.
        """
        raise NotImplementedError

    @property
    def artist(self) -> str | None:
        """Return the artist for the track.

        :return: The artist for the track.
        """
        raise NotImplementedError

    @property
    def album_artist(self) -> str | None:
        """Return the album artist for the track.

        :return: The album artist for the track.
        """
        raise NotImplementedError

    @property
    def album(self) -> str | None:
        """Return the album for the track.

        :return: The album for the track.
        """
        raise NotImplementedError

    @property
    def title(self) -> str | None:
        """Return the title for the track.

        :return: The title for the track.
        """
        raise NotImplementedError

    @property
    def year(self) -> int | None:
        """Return the year for the track.

        :return: The year for the track.
        """
        raise NotImplementedError

    @property
    def disc_number(self) -> int | None:
        """Return the disc number for the track.

        :return: The disc number for the track.
        """
        raise NotImplementedError

    @property
    def number(self) -> int | None:
        """Return the number for the track.

        :return: The number for the track.
        """
        raise NotImplementedError

    @property
    def compilation(self) -> bool | None:
        """Return true if the track belongs to a compilation album.

        :return: true if the track belongs to a compilation album.
        """
        raise NotImplementedError

    @property
    def album_art(self) -> AlbumArt | None:
        """Return the album art for the track.

        :return: the album art for the track.
        """
        raise NotImplementedError


class Mp3FileInfo(FileInfo):
    """Class managing information about MP3 files
    """
    @property
    def type(self) -> enums.FileType:
        """Return the file type

        :return: The file type.
        """
        return enums.FileType.MP3

    @property
    def artist(self) -> str | None:
        """Return the artist for the track.

        :return: The artist for the track.
        """
        return self._info['TPE1'][0] if 'TPE1' in self._info else None

    @property
    def album_artist(self) -> str | None:
        """Return the album artist for the track.

        :return: The album artist for the track.
        """
        return self._info['TPE2'][0] if 'TPE2' in self._info else None

    @property
    def album(self) -> str | None:
        """Return the album for the track.

        :return: The album for the track.
        """
        return self._info['TALB'][0] if 'TALB' in self._info else None

    @property
    def title(self) -> str | None:
        """Return the title for the track.

        :return: The title for the track.
        """
        return self._info['TIT2'][0] if 'TIT2' in self._info else None

    @property
    def year(self) -> int | None:
        """Return the year for the track.

        :return: The year for the track.
        """
        if 'TDRC' in self._info:
            try:
                return int(str(self._info['TDRC'][0]))
            except ValueError:
                pass

        return None

    @property
    def disc_number(self) -> int | None:
        """Return the disc number for the track.

        :return: The disc number for the track.
        """
        if 'TPOS' in self._info:
            try:
                return int(str(self._info['TPOS'][0]).split('/')[0])
            except ValueError:
                pass

        return None

    @property
    def number(self) -> int | None:
        """Return the number for the track.

        :return: The number for the track.
        """
        if 'TRCK' in self._info:
            try:
                return int(str(self._info['TRCK'][0]).split('/')[0])
            except ValueError:
                pass

        return None

    @property
    def compilation(self) -> bool | None:
        """Return true if the track belongs to a compilation album.

        :return: true if the track belongs to a compilation album.
        """
        if 'TCMP' in self._info:
            return self._info['TCMP'][0] == '1'

        return None

    @property
    def album_art(self) -> AlbumArt | None:
        """Return the album art for the track.

        :return: the album art for the track.
        """
        if 'APIC:' in self._info:
            return AlbumArt(mime_type=self._info['APIC:'].mime, data=self._info['APIC:'].data)

        return None


class FlacFileInfo(FileInfo):
    """Class managing information about FLAC files
    """
    @property
    def type(self) -> enums.FileType:
        """Return the file type

        :return: The file type.
        """
        return enums.FileType.FLAC

    @property
    def artist(self) -> str | None:
        """Return the artist for the track.

        :return: The artist for the track.
        """
        return self._info['artist'][0] if 'artist' in self._info else None

    @property
    def album_artist(self) -> str | None:
        """Return the album artist for the track.

        :return: The album artist for the track.
        """
        return self._info['albumartist'][0] if 'albumartist' in self._info else None

    @property
    def title(self) -> str | None:
        """Return the title for the track.

        :return: The title for the track.
        """
        return self._info['title'][0] if 'title' in self._info else None

    @property
    def album(self) -> str | None:
        """Return the album for the track.

        :return: The album for the track.
        """
        return self._info['album'][0] if 'album' in self._info else None

    @property
    def year(self) -> int | None:
        """Return the year for the track.

        :return: The year for the track.
        """
        if 'date' in self._info:
            try:
                return int(str(self._info['date'][0]))
            except ValueError:
                pass

        return None

    @property
    def disc_number(self) -> int | None:
        """Return the disc number for the track.

        :return: The disc number for the track.
        """
        if 'discnumber' in self._info:
            try:
                return int(str(self._info['discnumber'][0]).split('/')[0])
            except ValueError:
                pass

        return None

    @property
    def number(self) -> int | None:
        """Return the number for the track.

        :return: The number for the track.
        """
        if 'tracknumber' in self._info:
            try:
                return int(str(self._info['tracknumber'][0]).split('/')[0])
            except ValueError:
                pass

        return None

    @property
    def compilation(self) -> bool | None:
        """Return true if the track belongs to a compilation album.

        :return: true if the track belongs to a compilation album.
        """
        if 'compilation' in self._info:
            return self._info['compilation'][0] == '1'

        return None

    @property
    def album_art(self) -> AlbumArt | None:
        """Return the album art for the track.

        :return: the album art for the track.
        """
        if hasattr(self._info, 'pictures') and isinstance(self._info.pictures, list) and len(self._info.pictures) > 0:
            return AlbumArt(mime_type=self._info.pictures[0].mime, data=self._info.pictures[0].data)

        return None
