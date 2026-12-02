"""Module containing methods to scan directories.
"""
from collections.abc import Iterator, Generator
import itertools
import pathlib

from collectionmanager import enums, services


class DirectoryScanner:
    """ Class containing methods to scan directories.
    """
    def __init__(self, directory: str | pathlib.Path):
        """Create the scanner.

        :param directory: The directory to scan.
        """
        self.directory = pathlib.Path(directory)
        if not self.directory.exists():
            raise FileNotFoundError(f"Directory {directory} does not exist.")
        if not self.directory.is_dir():
            raise NotADirectoryError(f"Directory {directory} is not a directory.")

    def __iter__(self) -> Iterator[services.fileinfo.FileInfo | None]:
        """Iterate over the supported files in the scanned directory.

        :return: An iterator over the file paths.
        """
        yield from self._file_iterator()

    def _file_iterator(self) -> Generator[services.fileinfo.FileInfo | None]:
        """Return an iterator over the scanned directory files.
        """
        return (
            services.fileinfo.load(file) for file in  itertools.chain.from_iterable(
                self.directory.rglob(f'*.{file_type.value}')
                for file_type in enums.FileType
            )
        )
