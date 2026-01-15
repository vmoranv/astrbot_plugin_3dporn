"""
3D-Porn.co API 常量和正则表达式
"""

import re

# 网站根 URL
ROOT_URL = "https://3d-porn.co"

# HTTP Headers
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": ROOT_URL,
}

# 正则表达式 - 视频列表页
REGEX_VIDEO_ITEM = re.compile(
    r'<div class="video-item"[^>]*>.*?<a href="([^"]+)"[^>]*>.*?'
    r'<img[^>]*src="([^"]+)"[^>]*>.*?'
    r'<span class="duration">([^<]+)</span>.*?'
    r'<div class="title">([^<]+)</div>.*?'
    r'<span class="views">([^<]+)</span>.*?'
    r'<span class="rating"[^>]*>([^<]+)</span>',
    re.DOTALL
)

# 简化版视频项匹配
REGEX_VIDEO_CARD = re.compile(
    r'<a[^>]*href="(/video/[^"]+)"[^>]*>.*?'
    r'<img[^>]*(?:src|data-src)="([^"]+)"[^>]*>.*?'
    r'(?:<span[^>]*class="[^"]*duration[^"]*"[^>]*>([^<]+)</span>)?',
    re.DOTALL | re.IGNORECASE
)

# 从首页/列表页提取视频
REGEX_VIDEO_LIST_ITEM = re.compile(
    r'<div[^>]*class="[^"]*thumb[^"]*"[^>]*>.*?'
    r'<a[^>]*href="([^"]+)"[^>]*>.*?'
    r'<img[^>]*(?:src|data-src|data-original)="([^"]+)"[^>]*>.*?'
    r'(?:<span[^>]*>(\d+:\d+)</span>)?.*?'
    r'</a>.*?'
    r'<a[^>]*class="[^"]*title[^"]*"[^>]*[^>]*>([^<]+)</a>.*?'
    r'(?:<span[^>]*class="[^"]*views[^"]*"[^>]*>([^<]+)</span>)?.*?'
    r'(?:<span[^>]*class="[^"]*rating[^"]*"[^>]*>([^<]+)</span>)?',
    re.DOTALL | re.IGNORECASE
)

# 视频详情页正则
REGEX_VIDEO_TITLE = re.compile(
    r'<h1[^>]*>([^<]+)</h1>',
    re.IGNORECASE
)

REGEX_VIDEO_VIEWS = re.compile(
    r'<span[^>]*class="[^"]*views[^"]*"[^>]*>(\d[\d,\.]*)\s*(?:views)?</span>',
    re.IGNORECASE
)

REGEX_VIDEO_RATING = re.compile(
    r'(\d+%)',
    re.IGNORECASE
)

REGEX_VIDEO_LIKES = re.compile(
    r'<span[^>]*class="[^"]*like[^"]*"[^>]*>.*?(\d+)',
    re.DOTALL | re.IGNORECASE
)

REGEX_VIDEO_DISLIKES = re.compile(
    r'<span[^>]*class="[^"]*dislike[^"]*"[^>]*>.*?(\d+)',
    re.DOTALL | re.IGNORECASE
)

# 提取艺术家/作者
REGEX_VIDEO_ARTIST = re.compile(
    r'Artist:\s*<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>',
    re.IGNORECASE
)

# 提取角色
REGEX_VIDEO_CHARACTERS = re.compile(
    r'Characters:\s*(?:<a[^>]*href="[^"]*"[^>]*>([^<]+)</a>)',
    re.IGNORECASE
)

# 提取标签
REGEX_VIDEO_TAGS = re.compile(
    r'Tags:\s*(.*?)</div>',
    re.DOTALL | re.IGNORECASE
)

REGEX_TAG_LINK = re.compile(
    r'<a[^>]*href="([^"]+)"[^>]*>([^<]+)</a>',
    re.IGNORECASE
)

# 提取发布日期
REGEX_VIDEO_DATE = re.compile(
    r'Added on:\s*([^<]+)',
    re.IGNORECASE
)

# 提取视频源
REGEX_VIDEO_SOURCE = re.compile(
    r'<source[^>]*src="([^"]+)"[^>]*type="video/mp4"',
    re.IGNORECASE
)

REGEX_VIDEO_PLAYER = re.compile(
    r'(?:file|src)\s*[:=]\s*["\']([^"\']+\.mp4[^"\']*)["\']',
    re.IGNORECASE
)

# 提取缩略图
REGEX_VIDEO_THUMBNAIL = re.compile(
    r'<meta[^>]*property="og:image"[^>]*content="([^"]+)"',
    re.IGNORECASE
)

REGEX_VIDEO_POSTER = re.compile(
    r'poster="([^"]+)"',
    re.IGNORECASE
)

# 标签页正则
REGEX_TAG_ITEM = re.compile(
    r'<a[^>]*href="(/tag/[^"]+)"[^>]*>.*?'
    r'<img[^>]*(?:src|data-src)="([^"]+)"[^>]*>.*?'
    r'<[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)<.*?'
    r'(?:<[^>]*class="[^"]*count[^"]*"[^>]*>(\d+)[^<]*)?',
    re.DOTALL | re.IGNORECASE
)

# 艺术家页正则
REGEX_ARTIST_ITEM = re.compile(
    r'<a[^>]*href="(/artist/[^"]+)"[^>]*>.*?'
    r'<img[^>]*(?:src|data-src)="([^"]+)"[^>]*>.*?'
    r'<[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)<',
    re.DOTALL | re.IGNORECASE
)

# 角色页正则
REGEX_CHARACTER_ITEM = re.compile(
    r'<a[^>]*href="(/character/[^"]+)"[^>]*>.*?'
    r'<img[^>]*(?:src|data-src)="([^"]+)"[^>]*>.*?'
    r'<[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)<',
    re.DOTALL | re.IGNORECASE
)

# 分页正则
REGEX_PAGINATION = re.compile(
    r'<a[^>]*href="([^"]+)"[^>]*class="[^"]*page[^"]*"[^>]*>(\d+)</a>',
    re.IGNORECASE
)

REGEX_TOTAL_PAGES = re.compile(
    r'<a[^>]*class="[^"]*last[^"]*"[^>]*href="[^"]*[/=](\d+)[^"]*"',
    re.IGNORECASE
)

# 视频ID提取
REGEX_VIDEO_ID = re.compile(
    r'/video/([^/]+)',
    re.IGNORECASE
)

# 从URL提取slug
REGEX_SLUG = re.compile(
    r'/(?:video|tag|artist|character)/([^/]+)/?',
    re.IGNORECASE
)