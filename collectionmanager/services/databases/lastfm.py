"""Integration with last.fm
"""
import logging

from . import base
from collectionmanager import services

logger = logging.getLogger(__name__)


class LastFmService(base.BaseService):
    """Connector for the last.fm service
    """
    API_ROOT = 'https://ws.audioscrobbler.com/2.0/'
    USER_AGENT = 'collection-manager/0.0.1 (https://github.com/mavroprovato/collection-manager)'

    def __init__(self, api_key: str):
        """Create the last.fm service.

        :param api_key: The API key for the service.
        """
        super().__init__()
        self._api_key = api_key

    def album_art(self, artist: str, album: str) -> services:
        #TODO implement
        return None

    def genres(self, artist: str, album: str) -> list[str]:
        # TODO implement
        return []