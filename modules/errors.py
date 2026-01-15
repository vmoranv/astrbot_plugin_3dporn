"""
3D-Porn.co API 错误处理
"""


class APIError(Exception):
    """API 基础错误"""
    pass


class InvalidURL(APIError):
    """无效的 URL"""
    pass


class InvalidVideo(APIError):
    """无效的视频"""
    pass


class VideoNotFound(APIError):
    """视频未找到"""
    pass


class VideoDisabled(APIError):
    """视频已被禁用或删除"""
    pass


class NetworkError(APIError):
    """网络错误"""
    pass


class ParseError(APIError):
    """解析错误"""
    pass


class TagNotFound(APIError):
    """标签未找到"""
    pass


class ArtistNotFound(APIError):
    """艺术家未找到"""
    pass


class CharacterNotFound(APIError):
    """角色未找到"""
    pass


class RateLimitError(APIError):
    """请求频率限制"""
    pass


class ConfigError(APIError):
    """配置错误"""
    pass