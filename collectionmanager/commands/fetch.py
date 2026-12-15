"""Command to fetch track information from services.
"""
import argparse
import logging
import os
import sys

from collectionmanager import services

logger = logging.getLogger(__name__)


def fetch_album_art(input_dir: str, service, force: bool = False):
    """Fetch album art for files in a directory.

    :param input_dir: The input directory.
    :param service: The service to use in order to fetch album art.
    :param force: Set to true in order to save the album art even if it exists.
    """
    for track_info in services.directoryscanner.DirectoryScanner(input_dir):
        if not track_info:
            logging.warning("Track information is not available for file %s", track_info.path)
            continue
        if track_info.album_artist is None or track_info.album is None:
            logging.warning("Album artist or file is missing for file %s, cannot fetch album art", track_info.path)
            continue
        if not track_info.album_art or force:
            logging.info("Fetching album art for file %s", track_info.path)
            album_art = service.album_art(track_info.album_artist, track_info.album)
            if not album_art:
                logging.warning("Album art not found for file %s", track_info.path)
                continue
            # TODO: save to the file
            logging.info("Album art: %s", album_art)


def main():
    """Main entry point of the script.
    """
    # Configure logging
    logging.basicConfig(stream=sys.stdout, level=logging.INFO)

    # Parse arguments
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=['fetch'], help="The action to perform")
    parser.add_argument("directory", help="The directory to scan for files")
    parser.add_argument("service", choices=['discogs', 'lastfm', 'musicbrainz'],
                        help="The service from which to fetch album information.")
    parser.add_argument("--secret", help="The secret key for the service.")
    parser.add_argument("--force", action='store_true', help="Force the action")
    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        logging.error("%s is not a directory", args.directory)
        return

    service = services.databases.get_service(service=args.service, secret=args.secret)
    if args.action == 'fetch':
        fetch_album_art(args.directory, service, args.force)


if __name__ == '__main__':
    main()
