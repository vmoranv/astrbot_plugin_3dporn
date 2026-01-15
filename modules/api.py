"""
3D-Porn.co API 核心模块
"""

import re
import html
from typing import Optional, List, Dict
from dataclasses import dataclass, field
from urllib.parse import urljoin, quote

try:
    import aiohttp
    from bs4 import BeautifulSoup
except ImportError as e:
    raise ImportError(f"缺少依赖库: {e}. 请安装: pip install aiohttp beautifulsoup4 lxml")

from .consts import ROOT_URL, HEADERS, REGEX_VIDEO_ID, REGEX_VIDEO_VIEWS
from .errors import (
    InvalidURL,
    VideoNotFound,
    NetworkError,
    ConfigError,
)


@dataclass
class VideoInfo:
    """视频信息数据类"""
    id: str
    url: str
    title: str = ""
    thumbnail: str = ""
    duration: str = ""
    views: str = ""
    rating: str = ""
    likes: int = 0
    dislikes: int = 0
    artist: str = ""
    artist_url: str = ""
    characters: List[Dict[str, str]] = field(default_factory=list)
    tags: List[Dict[str, str]] = field(default_factory=list)
    publish_date: str = ""


@dataclass
class TagInfo:
    """标签信息数据类"""
    name: str
    url: str
    thumbnail: str = ""
    video_count: int = 0


@dataclass
class ArtistInfo:
    """艺术家信息数据类"""
    name: str
    url: str
    thumbnail: str = ""
    video_count: int = 0


@dataclass
class CharacterInfo:
    """角色信息数据类"""
    name: str
    url: str
    thumbnail: str = ""
    video_count: int = 0


class Client:
    """3D-Porn.co API 客户端"""
    
    def __init__(self, proxy: Optional[str] = None, timeout: int = 30):
        """
        初始化客户端
        
        Args:
            proxy: 代理地址，例如 "http://127.0.0.1:7890"
            timeout: 请求超时时间（秒）
        """
        self.proxy = proxy
        self.timeout = timeout
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """获取或创建 HTTP 会话"""
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(ssl=False)
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self._session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers=HEADERS,
                trust_env=True
            )
        return self._session
    
    async def close(self):
        """关闭会话"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def fetch(self, url: str) -> str:
        """
        获取页面内容
        
        Args:
            url: 请求 URL
            
        Returns:
            页面 HTML 内容
        """
        session = await self._get_session()
        try:
            async with session.get(url, proxy=self.proxy) as response:
                if response.status == 404:
                    raise VideoNotFound(f"页面未找到: {url}")
                if response.status != 200:
                    raise NetworkError(f"HTTP 错误: {response.status}")
                return await response.text()
        except aiohttp.ClientError as e:
            raise NetworkError(f"网络请求失败: {e}")
    
    async def get_video(self, video_id: str) -> "Video":
        """
        获取视频对象
        
        Args:
            video_id: 视频 ID 或完整 URL
            
        Returns:
            Video 对象
        """
        return Video(video_id, client=self)
    
    async def get_recent_videos(self, page: int = 1) -> List[VideoInfo]:
        """
        获取最新视频列表
        
        Args:
            page: 页码
            
        Returns:
            视频信息列表
        """
        if page == 1:
            url = ROOT_URL
        else:
            url = f"{ROOT_URL}/page/{page}/"
        
        content = await self.fetch(url)
        return self._parse_video_list(content)
    
    async def search_videos(self, query: str, page: int = 1) -> List[VideoInfo]:
        """
        搜索视频
        
        Args:
            query: 搜索关键词
            page: 页码
            
        Returns:
            视频信息列表
        """
        encoded_query = quote(query)
        if page == 1:
            url = f"{ROOT_URL}/?s={encoded_query}"
        else:
            url = f"{ROOT_URL}/page/{page}/?s={encoded_query}"
        
        content = await self.fetch(url)
        return self._parse_video_list(content)
    
    async def get_videos_by_tag(self, tag_slug: str, page: int = 1) -> List[VideoInfo]:
        """
        获取标签下的视频
        
        Args:
            tag_slug: 标签 slug
            page: 页码
            
        Returns:
            视频信息列表
        """
        if page == 1:
            url = f"{ROOT_URL}/tag/{tag_slug}/"
        else:
            url = f"{ROOT_URL}/tag/{tag_slug}/page/{page}/"
        
        content = await self.fetch(url)
        return self._parse_video_list(content)
    
    async def get_videos_by_artist(self, artist_slug: str, page: int = 1) -> List[VideoInfo]:
        """
        获取艺术家的视频
        
        Args:
            artist_slug: 艺术家 slug
            page: 页码
            
        Returns:
            视频信息列表
        """
        if page == 1:
            url = f"{ROOT_URL}/artist/{artist_slug}/"
        else:
            url = f"{ROOT_URL}/artist/{artist_slug}/page/{page}/"
        
        content = await self.fetch(url)
        return self._parse_video_list(content)
    
    async def get_videos_by_character(self, character_slug: str, page: int = 1) -> List[VideoInfo]:
        """
        获取角色的视频
        
        Args:
            character_slug: 角色 slug
            page: 页码
            
        Returns:
            视频信息列表
        """
        if page == 1:
            url = f"{ROOT_URL}/character/{character_slug}/"
        else:
            url = f"{ROOT_URL}/character/{character_slug}/page/{page}/"
        
        content = await self.fetch(url)
        return self._parse_video_list(content)
    
    async def get_all_tags(self) -> List[TagInfo]:
        """
        获取所有标签
        
        Returns:
            标签信息列表
        """
        url = f"{ROOT_URL}/tags/"
        content = await self.fetch(url)
        return self._parse_tags_page(content)
    
    async def get_all_artists(self) -> List[ArtistInfo]:
        """
        获取所有艺术家
        
        Returns:
            艺术家信息列表
        """
        url = f"{ROOT_URL}/artists/"
        content = await self.fetch(url)
        return self._parse_artists_page(content)
    
    async def get_all_characters(self) -> List[CharacterInfo]:
        """
        获取所有角色
        
        Returns:
            角色信息列表
        """
        url = f"{ROOT_URL}/characters/"
        content = await self.fetch(url)
        return self._parse_characters_page(content)
    
    def _parse_video_list(self, html_content: str) -> List[VideoInfo]:
        """解析视频列表页"""
        soup = BeautifulSoup(html_content, 'lxml')
        videos = []
        
        # 查找视频项目
        video_items = soup.select('.video-item, .thumb, article.post, .video-block, .item')
        
        for item in video_items:
            try:
                # 提取链接
                link = item.select_one('a[href*="/video/"]')
                if not link:
                    link = item.select_one('a')
                if not link:
                    continue
                
                href = link.get('href', '')
                if not href or '/video/' not in href:
                    # 尝试其他方式
                    all_links = item.select('a[href]')
                    for a in all_links:
                        h = a.get('href', '')
                        if '/video/' in h:
                            href = h
                            break
                
                if not href:
                    continue
                
                # 提取视频 ID
                video_id_match = REGEX_VIDEO_ID.search(href)
                if not video_id_match:
                    continue
                video_id = video_id_match.group(1)
                
                # 提取缩略图
                img = item.select_one('img')
                thumbnail = ""
                if img:
                    thumbnail = img.get('data-src') or img.get('src') or img.get('data-original') or ""
                
                # 提取时长
                duration_elem = item.select_one('.duration, .time, span.length')
                duration = duration_elem.get_text(strip=True) if duration_elem else ""
                
                # 提取标题
                title_elem = item.select_one('.title, h2, h3, .video-title, a.title')
                if not title_elem:
                    title_elem = link
                title = title_elem.get_text(strip=True) if title_elem else ""
                title = html.unescape(title)
                
                # 提取观看次数
                views_elem = item.select_one('.views, .view-count, span.views')
                views = views_elem.get_text(strip=True) if views_elem else ""
                
                # 提取评分
                rating_elem = item.select_one('.rating, .rate, span.rating')
                rating = rating_elem.get_text(strip=True) if rating_elem else ""
                
                # 确保 URL 完整
                if not href.startswith('http'):
                    href = urljoin(ROOT_URL, href)
                
                videos.append(VideoInfo(
                    id=video_id,
                    url=href,
                    title=title,
                    thumbnail=thumbnail,
                    duration=duration,
                    views=views,
                    rating=rating
                ))
                
            except Exception:
                continue
        
        return videos
    
    def _parse_tags_page(self, html_content: str) -> List[TagInfo]:
        """解析标签页"""
        soup = BeautifulSoup(html_content, 'lxml')
        tags = []
        
        # 查找标签项目
        tag_items = soup.select('a[href*="/tag/"]')
        
        for item in tag_items:
            try:
                href = item.get('href', '')
                if not href:
                    continue
                
                name = item.get_text(strip=True)
                if not name:
                    continue
                
                # 提取缩略图
                img = item.select_one('img')
                thumbnail = ""
                if img:
                    thumbnail = img.get('data-src') or img.get('src') or ""
                
                # 提取视频数量
                count_match = re.search(r'(\d+)\s*video', str(item), re.IGNORECASE)
                video_count = int(count_match.group(1)) if count_match else 0
                
                if not href.startswith('http'):
                    href = urljoin(ROOT_URL, href)
                
                tags.append(TagInfo(
                    name=html.unescape(name),
                    url=href,
                    thumbnail=thumbnail,
                    video_count=video_count
                ))
                
            except Exception:
                continue
        
        return tags
    
    def _parse_artists_page(self, html_content: str) -> List[ArtistInfo]:
        """解析艺术家页"""
        soup = BeautifulSoup(html_content, 'lxml')
        artists = []
        
        artist_items = soup.select('a[href*="/artist/"]')
        
        for item in artist_items:
            try:
                href = item.get('href', '')
                if not href:
                    continue
                
                name = item.get_text(strip=True)
                if not name:
                    continue
                
                img = item.select_one('img')
                thumbnail = ""
                if img:
                    thumbnail = img.get('data-src') or img.get('src') or ""
                
                if not href.startswith('http'):
                    href = urljoin(ROOT_URL, href)
                
                artists.append(ArtistInfo(
                    name=html.unescape(name),
                    url=href,
                    thumbnail=thumbnail
                ))
                
            except Exception:
                continue
        
        return artists
    
    def _parse_characters_page(self, html_content: str) -> List[CharacterInfo]:
        """解析角色页"""
        soup = BeautifulSoup(html_content, 'lxml')
        characters = []
        
        char_items = soup.select('a[href*="/character/"]')
        
        for item in char_items:
            try:
                href = item.get('href', '')
                if not href:
                    continue
                
                name = item.get_text(strip=True)
                if not name:
                    continue
                
                img = item.select_one('img')
                thumbnail = ""
                if img:
                    thumbnail = img.get('data-src') or img.get('src') or ""
                
                if not href.startswith('http'):
                    href = urljoin(ROOT_URL, href)
                
                characters.append(CharacterInfo(
                    name=html.unescape(name),
                    url=href,
                    thumbnail=thumbnail
                ))
                
            except Exception:
                continue
        
        return characters


class Video:
    """视频对象，用于获取视频详细信息"""
    
    def __init__(self, video_id: str, client: Optional[Client] = None):
        """
        初始化视频对象
        
        Args:
            video_id: 视频 ID 或完整 URL
            client: Client 实例
        """
        self.client = client
        self._html_content: Optional[str] = None
        self._soup: Optional[BeautifulSoup] = None
        
        # 解析视频 ID
        if video_id.startswith('http'):
            match = REGEX_VIDEO_ID.search(video_id)
            if match:
                self.video_id = match.group(1)
                self.url = video_id
            else:
                raise InvalidURL(f"无法从 URL 解析视频 ID: {video_id}")
        else:
            self.video_id = video_id
            self.url = f"{ROOT_URL}/video/{video_id}/"
    
    async def load(self):
        """加载视频页面内容"""
        if self._html_content is None:
            if self.client is None:
                raise ConfigError("未提供 Client 实例")
            self._html_content = await self.client.fetch(self.url)
            self._soup = BeautifulSoup(self._html_content, 'lxml')
    
    async def _ensure_loaded(self):
        """确保页面已加载"""
        if self._html_content is None:
            await self.load()
    
    @property
    async def title(self) -> str:
        """获取视频标题"""
        await self._ensure_loaded()
        
        # 尝试多种方式获取标题
        title_elem = self._soup.select_one('h1.title, h1, .video-title, .entry-title')
        if title_elem:
            return html.unescape(title_elem.get_text(strip=True))
        
        # 从 meta 标签获取
        og_title = self._soup.select_one('meta[property="og:title"]')
        if og_title:
            return html.unescape(og_title.get('content', ''))
        
        return ""
    
    @property
    async def thumbnail(self) -> str:
        """获取视频缩略图"""
        await self._ensure_loaded()
        
        # 从 meta 标签获取
        og_image = self._soup.select_one('meta[property="og:image"]')
        if og_image:
            return og_image.get('content', '')
        
        # 从视频 poster 获取
        video = self._soup.select_one('video[poster]')
        if video:
            return video.get('poster', '')
        
        return ""
    
    @property
    async def views(self) -> str:
        """获取观看次数"""
        await self._ensure_loaded()
        
        views_elem = self._soup.select_one('.views, .view-count, span:contains("views")')
        if views_elem:
            text = views_elem.get_text(strip=True)
            match = re.search(r'([\d,\.]+)', text)
            if match:
                return match.group(1)
        
        # 尝试正则匹配
        match = REGEX_VIDEO_VIEWS.search(self._html_content)
        if match:
            return match.group(1)
        
        return ""
    
    @property
    async def rating(self) -> str:
        """获取评分"""
        await self._ensure_loaded()
        
        rating_elem = self._soup.select_one('.rating, .rate, span:contains("%")')
        if rating_elem:
            text = rating_elem.get_text(strip=True)
            match = re.search(r'(\d+%)', text)
            if match:
                return match.group(1)
        
        return ""
    
    @property
    async def likes(self) -> int:
        """获取点赞数"""
        await self._ensure_loaded()
        
        like_elem = self._soup.select_one('.like-count, .likes, span.like')
        if like_elem:
            text = like_elem.get_text(strip=True)
            match = re.search(r'(\d+)', text)
            if match:
                return int(match.group(1))
        
        return 0
    
    @property
    async def dislikes(self) -> int:
        """获取踩数"""
        await self._ensure_loaded()
        
        dislike_elem = self._soup.select_one('.dislike-count, .dislikes, span.dislike')
        if dislike_elem:
            text = dislike_elem.get_text(strip=True)
            match = re.search(r'(\d+)', text)
            if match:
                return int(match.group(1))
        
        return 0
    
    @property
    async def artist(self) -> Dict[str, str]:
        """获取艺术家信息"""
        await self._ensure_loaded()
        
        # 查找 Artist 链接
        artist_section = self._soup.find(string=re.compile(r'Artist', re.IGNORECASE))
        if artist_section:
            parent = artist_section.parent
            if parent:
                link = parent.find_next('a')
                if link:
                    return {
                        "name": html.unescape(link.get_text(strip=True)),
                        "url": urljoin(ROOT_URL, link.get('href', ''))
                    }
        
        # 直接查找
        artist_link = self._soup.select_one('a[href*="/artist/"]')
        if artist_link:
            return {
                "name": html.unescape(artist_link.get_text(strip=True)),
                "url": urljoin(ROOT_URL, artist_link.get('href', ''))
            }
        
        return {"name": "", "url": ""}
    
    @property
    async def characters(self) -> List[Dict[str, str]]:
        """获取角色列表"""
        await self._ensure_loaded()
        
        characters = []
        char_section = self._soup.find(string=re.compile(r'Characters?', re.IGNORECASE))
        if char_section:
            parent = char_section.parent
            if parent:
                links = parent.find_all_next('a', href=re.compile(r'/character/'))
                for link in links[:10]:  # 限制数量
                    characters.append({
                        "name": html.unescape(link.get_text(strip=True)),
                        "url": urljoin(ROOT_URL, link.get('href', ''))
                    })
        
        return characters
    
    @property
    async def tags(self) -> List[Dict[str, str]]:
        """获取标签列表"""
        await self._ensure_loaded()
        
        tags = []
        
        # 查找 Tags 部分
        tag_section = self._soup.find(string=re.compile(r'Tags?:', re.IGNORECASE))
        if tag_section:
            parent = tag_section.parent
            if parent:
                # 查找同一容器内的所有标签链接
                container = parent.parent if parent.parent else parent
                tag_links = container.select('a[href*="/tag/"]')
                for link in tag_links:
                    tag_name = link.get_text(strip=True)
                    if tag_name:
                        tags.append({
                            "name": html.unescape(tag_name),
                            "url": urljoin(ROOT_URL, link.get('href', ''))
                        })
        
        # 如果没找到，尝试直接查找所有标签链接
        if not tags:
            all_tag_links = self._soup.select('a[href*="/tag/"]')
            for link in all_tag_links:
                tag_name = link.get_text(strip=True)
                if tag_name and len(tag_name) < 50:  # 过滤掉过长的文本
                    tags.append({
                        "name": html.unescape(tag_name),
                        "url": urljoin(ROOT_URL, link.get('href', ''))
                    })
        
        return tags
    
    @property
    async def publish_date(self) -> str:
        """获取发布日期"""
        await self._ensure_loaded()
        
        date_section = self._soup.find(string=re.compile(r'Added on', re.IGNORECASE))
        if date_section:
            parent = date_section.parent
            if parent:
                text = parent.get_text(strip=True)
                match = re.search(r'Added on[:\s]*(.+)', text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()
        
        return ""
    
    async def get_info(self) -> VideoInfo:
        """获取完整视频信息"""
        await self._ensure_loaded()
        
        artist_info = await self.artist
        
        return VideoInfo(
            id=self.video_id,
            url=self.url,
            title=await self.title,
            thumbnail=await self.thumbnail,
            views=await self.views,
            rating=await self.rating,
            likes=await self.likes,
            dislikes=await self.dislikes,
            artist=artist_info.get("name", ""),
            artist_url=artist_info.get("url", ""),
            characters=await self.characters,
            tags=await self.tags,
            publish_date=await self.publish_date
        )