"""Module containing methods to scan directories.
"""
import itertools
import pathlib
from collections.abc import Iterator

from collectionmanager import enums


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

    def __iter__(self) -> Iterator[pathlib.Path]:
        """Iterate over the supported files in the scanned directory.

        :return: An iterator over the file paths.
        """
        yield from self.file_iterator()

    def file_iterator(self) -> Iterator[pathlib.Path]:
        """Return an iterator over the scanned directory files.
        """
        yield from itertools.chain.from_iterable(
            self.directory.rglob(f'*.{file_type.value}')
            for file_type in enums.FileType
        )
