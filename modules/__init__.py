"""
3D-Porn.co API 模块
"""

from .api import Client as Client, Video as Video, VideoInfo as VideoInfo
from .errors import (
    APIError as APIError,
    InvalidURL as InvalidURL,
    VideoNotFound as VideoNotFound,
    NetworkError as NetworkError,
    TagNotFound as TagNotFound,
    ArtistNotFound as ArtistNotFound,
    CharacterNotFound as CharacterNotFound,
    ConfigError as ConfigError,
)

__version__ = "1.0.0"
__author__ = "AstrBot Plugin Developer"

__all__ = [
    "Client",
    "Video",
    "VideoInfo",
    "APIError",
    "InvalidURL",
    "VideoNotFound",
    "NetworkError",
    "TagNotFound",
    "ArtistNotFound",
    "CharacterNotFound",
    "ConfigError",
]