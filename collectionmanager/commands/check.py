import argparse
import logging
import pathlib
import re
import sys

from collectionmanager import enums, services

# Logger for this module
logger = logging.getLogger(__name__)

# Unsafe characters for file naming
UNSAFE_CHARACTERS = re.compile(r'[<>:"/\\|?*]')

# The character to replace for unsafe charters
UNSAFE_CHARACTERS_REPLACE = '_'

# Brackets to remove before checking capitalisation
BRACKETS = str.maketrans('', '', '()[]')

# The album artist for compilations
VARIOUS_ARTISTS = 'Various Artists'

# The supported file extensions, as a regular expression alternation
FILE_TYPES = '|'.join(re.escape(file_type.value) for file_type in enums.FileType)

# The file name pattern. It is anchored to the end of the path, so only the artist directory, the album directory
# and the file name are matched
FILE_NAME_PATTERN = re.compile(
    r'(?:^|/)(?P<artist>[^/]+)/'
    r'\[(?P<year>[0-9]{4})] (?P<album>[^/]+)/'
    r'(?P<disk_number>[0-9]?)-?(?P<track_number>[0-9]{2})\. (?P<title>[^/]+)\.'
    r'(?P<type>' + FILE_TYPES + r')$')

# The compilation file name pattern. It is anchored to the end of the path, so only the album artist directory, the
# album directory and the file name are matched
COMPILATION_FILE_NAME_PATTERN = re.compile(
    r'(?:^|/)(?P<album_artist>[^/]+)/'
    r'\[(?P<year>[0-9]{4})] (?P<album>[^/]+?)/'
    r'(?P<disk_number>[0-9]?)-?(?P<track_number>[0-9]{2})\. (?P<artist>[^/]+?) - (?P<title>[^/]+)\.'
    r'(?P<type>' + FILE_TYPES + r')$')


def check_capitalisation(name: str | None) -> bool:
    """Check if the first letter of every word is a capital letter. Brackets are ignored, so '(live)' is flagged.

    :param name: The name to check.
    :return: true if every first letter is a capital letter, false otherwise.
    """
    if name:
        for part in name.translate(BRACKETS).split():
            if part[0].isalpha() and not part[0].isupper():
                return False

    return True


def replace_unsafe_chars(string: str | None) -> str | None:
    """Replace unsafe characters in a string.

    :param string: The string.
    :return: The string after replacements.
    """
    if string:
        return UNSAFE_CHARACTERS.sub(UNSAFE_CHARACTERS_REPLACE, string)

    return None


def check_file(scan_dir: pathlib.Path, info: services.fileinfo.FileInfo | None):
    """Check if the file contains usafe characters.

    :param scan_dir: The scan directory.
    :param info: The file to check.
    """
    # Parse track information
    if info is None:
        logger.warning("Track info is missing for file %s", info)
        return

    logger.info("Checking file '%s", info.path)
    for part in info.path.relative_to(scan_dir).parts:
        if UNSAFE_CHARACTERS.findall(part):
            logger.warning(f"'%s' contains unsafe file name characters", info.path)

    # Check track artist
    if not info.artist:
        logger.warning("Artist info is missing for file '%s", info.path)
    elif not check_capitalisation(info.artist):
        logger.warning("Artist info capitalization is wrong for file '%s': %s", info.path, info.artist)

    # Check track album artist
    if not info.album_artist:
        logger.warning("Album artist info is missing for file '%s", info.path)
    elif not check_capitalisation(info.album_artist):
        logger.warning("Artist artist info capitalization is wrong for file '%s': %s", info.path, info.album_artist)

    # Check track album
    if not info.album:
        logger.warning("Album info is missing for file '%s", info.path)
    elif not check_capitalisation(info.album):
        logger.warning("Album info capitalization is wrong for file '%s': %s", info.path, info.album)

    # Check track title
    if not info.title:
        logger.warning("Title info is missing for file '%s", info.path)
    elif not check_capitalisation(info.title):
        logger.warning("Title info capitalization is wrong for file '%s': %s", info.path, info.title)

    # Check track year
    if not info.year:
        logger.warning("Year info is missing for file '%s", info.path)

    # Check disc number
    if not info.disc_number:
        logger.warning("Disc number info is missing for file '%s", info.path)

    # Check track number
    if not info.number:
        logger.warning("Track number info is missing for file '%s", info.path)

    # Check album art
    if not info.album_art:
        logger.warning("Album art is missing for file '%s", info.path)

    # Check naming conventions
    file_name = info.path.as_posix()
    match = COMPILATION_FILE_NAME_PATTERN.search(file_name) if info.compilation \
        else FILE_NAME_PATTERN.search(file_name)
    if match:
        # Check track year
        if info.year and int(match.group('year')) != info.year:
            logger.warning("File name year does not match file info for file '%s', should be '%s', is '%s'",
                           info.path, info.year, match.group('year'))
        # Check track album
        if info.album and match.group('album') != replace_unsafe_chars(info.album):
            logger.warning("File name album does not match file info for file '%s', should be '%s', is '%s'",
                           info.path, replace_unsafe_chars(info.album), match.group('album'))
        # Check track artist
        if info.artist and match.group('artist') != replace_unsafe_chars(info.artist):
            logger.warning("File name artist does not match file info for file '%s', should be '%s', is '%s'",
                           info.path, replace_unsafe_chars(info.artist), match.group('artist'))
        # Check disk number
        if match.group('disk_number'):
            if not info.disc_number or int(match.group('disk_number')) != info.disc_number:
                logger.warning("File name disk number does not match file info for file '%s', should be '%s', is '%s'",
                               info.path, info.disc_number, match.group('disk_number'))
        # Check track number
        if info.number and int(match.group('track_number')) != info.number:
            logger.warning("File name track number does not match file info for file '%s', should be '%s', is '%s'",
                           info.path, info.number, match.group('track_number'))
        # Check track title
        if info.title and match.group('title') != replace_unsafe_chars(info.title):
            logger.warning("File name title does not match file info for file '%s', should be '%s', is '%s'",
                           info.path, replace_unsafe_chars(info.title), match.group('title'))

        if info.compilation:
            # Compilations must be tagged with "Various Artists" as album artist
            if info.album_artist and info.album_artist != VARIOUS_ARTISTS:
                logger.warning("Album artist info for compilation should be '%s' for file '%s', is '%s'",
                               VARIOUS_ARTISTS, info.path, info.album_artist)
            # Compilations must be stored under the "Various Artists" directory
            if match.group('album_artist') != VARIOUS_ARTISTS:
                logger.warning("Compilation file '%s' should be under '%s' directory, is under '%s'",
                               info.path, VARIOUS_ARTISTS, match.group('album_artist'))
    else:
        logger.warning("File name '%s' does not match naming conventions", info.path)


def main():
    """Main entry point of the script.
    """
    # Configure logging
    logging.basicConfig(stream=sys.stdout, level=logging.WARN)

    # Parse arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("scan_dir", help="The directory to scan for files")
    args = parser.parse_args()

    scan_dir = pathlib.Path(args.scan_dir)
    for info in services.directoryscanner.DirectoryScanner(scan_dir):
        check_file(scan_dir=scan_dir, info=info)


if __name__ == '__main__':
    main()
