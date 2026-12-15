"""Integration with discogs
"""
import functools
import logging

import requests
import requests_ratelimiter

from . import base
from collectionmanager import services

logger = logging.getLogger(__name__)


class DiscogsService(base.BaseService):
    """Connector for the discogs service
    """
    API_ROOT = 'https://api.discogs.com'
    USER_AGENT = 'collection-manager/0.0.1 +https://github.com/mavroprovato/collection-manager'

    def __init__(self, secret: str):
        """Create the discogs service.

        :param secret: The secret for the service.
        """
        super().__init__(secret=secret)

    def album_art(self, artist: str, album: str) -> services.fileinfo.AlbumArt | None:
        """Fetch the album art.

        :param artist: The artist name.
        :param album: The album name.
        :return: The album art if found.
        """
        info = self._album_info(artist=artist, album=album)

        return self.fetch_image(info['cover_image']) if 'cover_image' in info else None

    def genres(self, artist: str, album: str) -> list[str]:
        """Fetch the album genres.

        :param artist: The artist name.
        :param album: The album name.
        :return: The album art if found.
        """
        info = self._album_info(artist=artist, album=album)

        return info['style'] if 'style' in info else []

    def _create_session(self) -> requests.Session:
        """Create the requests session for the Discogs API.

        :return: The requests session.
        """
        return requests_ratelimiter.LimiterSession(per_second=1, per_minute=60)

    @functools.cache
    def _album_info(self, artist: str, album: str) -> dict:
        """Fetch the album info from the Discogs API.

        :param artist: The artist name.
        :param album: The album name.
        :return: The album info if found.
        """
        # Get the master release info
        logger.info("Fetching album info from discogs API")
        response = self._make_request(
            f"{self.API_ROOT}/database/search",
            params={'type': 'master', 'per_page': 1, 'artist': artist, 'album': album}
        )
        logger.info("Album info fetched. Rate limit: %s, used %s, remaining %s",
                    response.headers['X-Discogs-Ratelimit'], response.headers['X-Discogs-Ratelimit-Used'],
                    response.headers['X-Discogs-Ratelimit-Remaining'])
        data = response.json()
        if not 'results' in data or not data['results']:
            return {}

        return data['results'][0]

    def _make_request(self, url: str, params: dict | None = None) -> requests.Response:
        """Make a request to the Discogs API.

        :param url: The URL of the request.
        :param params: The request parameters.
        :return: The response from the Discogs API.
        """
        if params is None:
            params = {}
        params['token'] = self.secret
        response = self.session.get(url, params=params, headers={'User-Agent': self.USER_AGENT})
        response.raise_for_status()

        return response
