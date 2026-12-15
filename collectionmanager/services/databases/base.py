"""The base class for services that fetch information.
"""
import functools
import logging

import requests

from collectionmanager import services

logger = logging.getLogger(__name__)


class BaseService:
    """Abstract base class for services
    """
    def __init__(self, secret: str) -> None:
        """Initialize the service.
        """
        self.secret = secret
        self.session = self._create_session()

    def album_art(self, artist: str, album: str) -> services.fileinfo.AlbumArt | None:
        """Get the album art for a release.

        :param artist: The artist name.
        :param album: The album art.
        :return: The album art.
        """

    def genres(self, artist: str, album: str) -> list[str]:
        """Get the genre a release.

        :param artist: The artist name.
        :param album: The album art.
        :return: The genre.
        """

    def _create_session(self) -> requests.Session:
        """Create the requests session for the discogs service.

        :return: The requests session.
        """
        raise NotImplementedError

    def _make_request(self, url: str, params: dict | None = None) -> requests.Response:
        """Make a request to the Discogs API.

        :param url: The URL of the request.
        :param params: The request parameters.
        :return: The response from the Discogs API.
        """
        raise NotImplementedError

    @functools.cache
    def fetch_image(self, url: str) -> services.fileinfo.AlbumArt:
        """Fetch an image from a URL. The image is transformed to JPEG if needed.

        :param url: The image URL.
        :return: The image.
        """
        # Get the image content from the URL
        response = self._make_request(url)
        data = response.content
        mime_type = response.headers['Content-Type']

        return services.fileinfo.AlbumArt(mime_type=mime_type, data=data)
