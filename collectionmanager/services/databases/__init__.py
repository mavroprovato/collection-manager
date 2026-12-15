"""The service module
"""
import importlib

from .base import BaseService
from .discogs import DiscogsService
from .lastfm import LastFmService
from .musicbrainz import MusicbrainzService


def get_service(service: str, secret: str) -> BaseService:
    """Create and return a service

    :param service: The service name.
    :param secret: The secret.
    :return: The service.
    """
    module = importlib.import_module(f"collectionmanager.services.databases.{service}")
    service_class = getattr(module, f"{service.capitalize()}Service")

    return service_class(secret=secret)
