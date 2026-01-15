"""
3D-Porn.co AstrBot 插件
提供视频信息查询、标签浏览、艺术家查询等功能
"""

import os
import shutil
import tempfile
from typing import Optional, List
from pathlib import Path

from astrbot.api.event import filter, AstrMessageEvent
from astrbot.api.star import Context, Star, register
from astrbot.api import logger, AstrBotConfig

# 导入本地模块
try:
    from .modules.api import Client, VideoInfo
    from .modules.image_utils import ImageProcessor, list_mosaic_levels, get_mosaic_level_description
    from .modules.errors import (
        VideoNotFound,
        NetworkError,
        TagNotFound,
        ArtistNotFound,
        CharacterNotFound,
    )
    from .modules.consts import ROOT_URL
except ImportError:
    from modules.api import Client, VideoInfo
    from modules.image_utils import ImageProcessor, list_mosaic_levels, get_mosaic_level_description
    from modules.errors import (
        VideoNotFound,
        NetworkError,
        TagNotFound,
        ArtistNotFound,
        CharacterNotFound,
    )
    from modules.consts import ROOT_URL


# 零宽字符，用于防止消息被 strip
ZERO_WIDTH = "\u200E"


@register("astrbot_plugin_3dporn", "vmoranv", "3D-Porn.co 视频信息查询插件", "1.0.0")
class ThreeDPornPlugin(Star):
    """3D-Porn.co 插件主类"""
    
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.context = context
        self.plugin_config = config  # 通过构造函数传入的插件配置
        self.client: Optional[Client] = None
        self.image_processor: Optional[ImageProcessor] = None
        self._cache_dir: Optional[Path] = None
        self._runtime_config: dict = {}  # 运行时配置副本
    
    async def initialize(self):
        """插件初始化"""
        logger.info("3D-Porn 插件正在初始化...")
        
        # 加载配置
        self._load_config()
        
        # 初始化客户端
        proxy = self._runtime_config.get("proxy", "")
        timeout = self._runtime_config.get("timeout", 30)
        self.client = Client(proxy=proxy if proxy else None, timeout=timeout)
        
        # 初始化图片处理器
        mosaic_level = self._runtime_config.get("mosaic_level", "none")
        self.image_processor = ImageProcessor(mosaic_level=mosaic_level, proxy=proxy if proxy else None)
        
        # 创建缓存目录
        self._cache_dir = Path(tempfile.gettempdir()) / "astrbot_3dporn_cache"
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"3D-Porn 插件初始化完成 - 打码级别: {mosaic_level}, 代理: {proxy or '无'}")
    
    def _load_config(self):
        """加载插件配置"""
        try:
            # 从构造函数传入的 config 对象获取配置
            self._runtime_config = {
                "proxy": self.plugin_config.get("proxy", ""),
                "mosaic_level": self.plugin_config.get("mosaic_level", "none"),
                "timeout": self.plugin_config.get("timeout", 30),
            }
            logger.debug(f"配置已加载: {self._runtime_config}")
        except Exception as e:
            logger.warning(f"加载配置失败，使用默认配置: {e}")
            self._runtime_config = {
                "proxy": "",
                "mosaic_level": "none",
                "timeout": 30,
            }
    
    async def terminate(self):
        """插件销毁"""
        logger.info("3D-Porn 插件正在销毁...")
        
        # 关闭客户端
        if self.client:
            await self.client.close()
        
        # 清理缓存
        await self._cleanup_cache()
        
        logger.info("3D-Porn 插件已销毁")
    
    async def _cleanup_cache(self):
        """清理缓存目录"""
        if self._cache_dir and self._cache_dir.exists():
            try:
                shutil.rmtree(self._cache_dir)
                logger.debug("缓存目录已清理")
            except Exception as e:
                logger.warning(f"清理缓存失败: {e}")
    
    async def _cleanup_file(self, file_path: str):
        """清理单个缓存文件"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.debug(f"已清理缓存文件: {file_path}")
        except Exception as e:
            logger.warning(f"清理文件失败: {e}")
    
    async def _download_and_process_image(self, url: str) -> Optional[str]:
        """
        下载并处理图片（应用打码）
        
        Returns:
            处理后的图片本地路径
        """
        if not url:
            return None
        
        try:
            # 确保缓存目录存在
            self._cache_dir.mkdir(parents=True, exist_ok=True)
            
            # 生成临时文件名
            import hashlib
            url_hash = hashlib.md5(url.encode()).hexdigest()[:12]
            temp_path = self._cache_dir / f"img_{url_hash}.jpg"
            
            # 下载并处理图片
            image_data, _ = await self.image_processor.download_and_process(
                url, 
                mode="mosaic"
            )
            
            # 保存到临时文件
            with open(temp_path, 'wb') as f:
                f.write(image_data)
            
            return str(temp_path)
            
        except Exception as e:
            logger.warning(f"处理图片失败: {e}")
            return None
    
    def _format_video_info(self, video: VideoInfo) -> str:
        """格式化视频信息为消息文本"""
        lines = [
            f"🎬 {video.title}",
            "",
            f"🔗 链接: {video.url}",
            f"👁️ 观看: {video.views or '未知'}",
            f"👍 评分: {video.rating or '未知'}",
        ]
        
        if video.artist:
            lines.append(f"🎨 艺术家: {video.artist}")
        
        if video.publish_date:
            lines.append(f"📅 发布: {video.publish_date}")
        
        if video.tags:
            tag_names = [t.get("name", "") for t in video.tags[:10]]
            tag_names = [t for t in tag_names if t]
            if tag_names:
                lines.append(f"🏷️ 标签: {', '.join(tag_names)}")
        
        # 添加零宽字符防止 strip
        return "\n".join(lines) + ZERO_WIDTH
    
    def _format_video_list(self, videos: List[VideoInfo], title: str = "视频列表") -> str:
        """格式化视频列表"""
        if not videos:
            return f"📭 {title}: 暂无视频{ZERO_WIDTH}"
        
        lines = [f"📋 {title} (共 {len(videos)} 个)", ""]
        
        for i, video in enumerate(videos[:10], 1):
            duration = f" [{video.duration}]" if video.duration else ""
            views = f" 👁️{video.views}" if video.views else ""
            lines.append(f"{i}. {video.title}{duration}{views}")
            lines.append(f"   ID: {video.id}")
        
        if len(videos) > 10:
            lines.append(f"\n...还有 {len(videos) - 10} 个视频")
        
        return "\n".join(lines) + ZERO_WIDTH
    
    # ==================== 视频相关命令 ====================
    
    @filter.command("3dp")
    async def cmd_video_info(self, event: AstrMessageEvent, video_id: str = ""):
        """获取视频详细信息
        
        用法: /3dp <视频ID>
        """
        if not video_id:
            yield event.plain_result(f"❌ 请提供视频ID\n用法: /3dp <视频ID>{ZERO_WIDTH}")
            return
        
        try:
            video = await self.client.get_video(video_id)
            info = await video.get_info()
            
            # 获取并处理缩略图
            thumbnail_path = None
            if info.thumbnail:
                thumbnail_path = await self._download_and_process_image(info.thumbnail)
            
            # 发送视频信息
            message_text = self._format_video_info(info)
            yield event.plain_result(message_text)
            
            # 如果有缩略图，发送图片
            if thumbnail_path:
                yield event.image_result(thumbnail_path)
                # 清理缓存文件
                await self._cleanup_file(thumbnail_path)
            
        except VideoNotFound:
            yield event.plain_result(f"❌ 视频未找到: {video_id}{ZERO_WIDTH}")
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取视频信息失败: {e}")
            yield event.plain_result(f"❌ 获取视频信息失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_recent")
    async def cmd_recent_videos(self, event: AstrMessageEvent, page: str = "1"):
        """获取最新视频列表
        
        用法: /3dp_recent [页码]
        """
        try:
            page_num = int(page) if page.isdigit() else 1
            page_num = max(1, page_num)
            
            videos = await self.client.get_recent_videos(page=page_num)
            message_text = self._format_video_list(videos, f"最新视频 (第{page_num}页)")
            yield event.plain_result(message_text)
            
            # 发送第一个视频的缩略图
            if videos and videos[0].thumbnail:
                thumbnail_path = await self._download_and_process_image(videos[0].thumbnail)
                if thumbnail_path:
                    yield event.image_result(thumbnail_path)
                    await self._cleanup_file(thumbnail_path)
            
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取最新视频失败: {e}")
            yield event.plain_result(f"❌ 获取最新视频失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_search")
    async def cmd_search_videos(self, event: AstrMessageEvent, *args):
        """搜索视频
        
        用法: /3dp_search <关键词> [页码]
        """
        if not args:
            yield event.plain_result(f"❌ 请提供搜索关键词\n用法: /3dp_search <关键词> [页码]{ZERO_WIDTH}")
            return
        
        # 解析参数
        query_parts = []
        page_num = 1
        
        for arg in args:
            if arg.isdigit():
                page_num = int(arg)
            else:
                query_parts.append(arg)
        
        query = " ".join(query_parts)
        if not query:
            yield event.plain_result(f"❌ 请提供搜索关键词{ZERO_WIDTH}")
            return
        
        try:
            videos = await self.client.search_videos(query, page=page_num)
            message_text = self._format_video_list(videos, f"搜索: {query} (第{page_num}页)")
            yield event.plain_result(message_text)
            
            if videos and videos[0].thumbnail:
                thumbnail_path = await self._download_and_process_image(videos[0].thumbnail)
                if thumbnail_path:
                    yield event.image_result(thumbnail_path)
                    await self._cleanup_file(thumbnail_path)
            
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"搜索视频失败: {e}")
            yield event.plain_result(f"❌ 搜索视频失败: {e}{ZERO_WIDTH}")
    
    # ==================== 标签相关命令 ====================
    
    @filter.command("3dp_tags")
    async def cmd_list_tags(self, event: AstrMessageEvent):
        """获取所有标签列表
        
        用法: /3dp_tags
        """
        try:
            tags = await self.client.get_all_tags()
            
            if not tags:
                yield event.plain_result(f"📭 暂无标签{ZERO_WIDTH}")
                return
            
            lines = [f"🏷️ 标签列表 (共 {len(tags)} 个)", ""]
            
            # 显示前20个标签
            for tag in tags[:20]:
                count_str = f" ({tag.video_count} 视频)" if tag.video_count else ""
                lines.append(f"• {tag.name}{count_str}")
            
            if len(tags) > 20:
                lines.append(f"\n...还有 {len(tags) - 20} 个标签")
            
            yield event.plain_result("\n".join(lines) + ZERO_WIDTH)
            
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取标签列表失败: {e}")
            yield event.plain_result(f"❌ 获取标签列表失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_tag")
    async def cmd_videos_by_tag(self, event: AstrMessageEvent, tag_slug: str = "", page: str = "1"):
        """获取指定标签下的视频
        
        用法: /3dp_tag <标签slug> [页码]
        """
        if not tag_slug:
            yield event.plain_result(f"❌ 请提供标签slug\n用法: /3dp_tag <标签slug> [页码]{ZERO_WIDTH}")
            return
        
        try:
            page_num = int(page) if page.isdigit() else 1
            page_num = max(1, page_num)
            
            videos = await self.client.get_videos_by_tag(tag_slug, page=page_num)
            message_text = self._format_video_list(videos, f"标签: {tag_slug} (第{page_num}页)")
            yield event.plain_result(message_text)
            
            if videos and videos[0].thumbnail:
                thumbnail_path = await self._download_and_process_image(videos[0].thumbnail)
                if thumbnail_path:
                    yield event.image_result(thumbnail_path)
                    await self._cleanup_file(thumbnail_path)
            
        except TagNotFound:
            yield event.plain_result(f"❌ 标签未找到: {tag_slug}{ZERO_WIDTH}")
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取标签视频失败: {e}")
            yield event.plain_result(f"❌ 获取标签视频失败: {e}{ZERO_WIDTH}")
    
    # ==================== 艺术家相关命令 ====================
    
    @filter.command("3dp_artists")
    async def cmd_list_artists(self, event: AstrMessageEvent):
        """获取所有艺术家列表
        
        用法: /3dp_artists
        """
        try:
            artists = await self.client.get_all_artists()
            
            if not artists:
                yield event.plain_result(f"📭 暂无艺术家{ZERO_WIDTH}")
                return
            
            lines = [f"🎨 艺术家列表 (共 {len(artists)} 个)", ""]
            
            for artist in artists[:20]:
                lines.append(f"• {artist.name}")
            
            if len(artists) > 20:
                lines.append(f"\n...还有 {len(artists) - 20} 个艺术家")
            
            yield event.plain_result("\n".join(lines) + ZERO_WIDTH)
            
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取艺术家列表失败: {e}")
            yield event.plain_result(f"❌ 获取艺术家列表失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_artist")
    async def cmd_videos_by_artist(self, event: AstrMessageEvent, artist_slug: str = "", page: str = "1"):
        """获取指定艺术家的视频
        
        用法: /3dp_artist <艺术家slug> [页码]
        """
        if not artist_slug:
            yield event.plain_result(f"❌ 请提供艺术家slug\n用法: /3dp_artist <艺术家slug> [页码]{ZERO_WIDTH}")
            return
        
        try:
            page_num = int(page) if page.isdigit() else 1
            page_num = max(1, page_num)
            
            videos = await self.client.get_videos_by_artist(artist_slug, page=page_num)
            message_text = self._format_video_list(videos, f"艺术家: {artist_slug} (第{page_num}页)")
            yield event.plain_result(message_text)
            
            if videos and videos[0].thumbnail:
                thumbnail_path = await self._download_and_process_image(videos[0].thumbnail)
                if thumbnail_path:
                    yield event.image_result(thumbnail_path)
                    await self._cleanup_file(thumbnail_path)
            
        except ArtistNotFound:
            yield event.plain_result(f"❌ 艺术家未找到: {artist_slug}{ZERO_WIDTH}")
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取艺术家视频失败: {e}")
            yield event.plain_result(f"❌ 获取艺术家视频失败: {e}{ZERO_WIDTH}")
    
    # ==================== 角色相关命令 ====================
    
    @filter.command("3dp_characters")
    async def cmd_list_characters(self, event: AstrMessageEvent):
        """获取所有角色列表
        
        用法: /3dp_characters
        """
        try:
            characters = await self.client.get_all_characters()
            
            if not characters:
                yield event.plain_result(f"📭 暂无角色{ZERO_WIDTH}")
                return
            
            lines = [f"👤 角色列表 (共 {len(characters)} 个)", ""]
            
            for char in characters[:20]:
                lines.append(f"• {char.name}")
            
            if len(characters) > 20:
                lines.append(f"\n...还有 {len(characters) - 20} 个角色")
            
            yield event.plain_result("\n".join(lines) + ZERO_WIDTH)
            
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取角色列表失败: {e}")
            yield event.plain_result(f"❌ 获取角色列表失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_character")
    async def cmd_videos_by_character(self, event: AstrMessageEvent, character_slug: str = "", page: str = "1"):
        """获取指定角色的视频
        
        用法: /3dp_character <角色slug> [页码]
        """
        if not character_slug:
            yield event.plain_result(f"❌ 请提供角色slug\n用法: /3dp_character <角色slug> [页码]{ZERO_WIDTH}")
            return
        
        try:
            page_num = int(page) if page.isdigit() else 1
            page_num = max(1, page_num)
            
            videos = await self.client.get_videos_by_character(character_slug, page=page_num)
            message_text = self._format_video_list(videos, f"角色: {character_slug} (第{page_num}页)")
            yield event.plain_result(message_text)
            
            if videos and videos[0].thumbnail:
                thumbnail_path = await self._download_and_process_image(videos[0].thumbnail)
                if thumbnail_path:
                    yield event.image_result(thumbnail_path)
                    await self._cleanup_file(thumbnail_path)
            
        except CharacterNotFound:
            yield event.plain_result(f"❌ 角色未找到: {character_slug}{ZERO_WIDTH}")
        except NetworkError as e:
            yield event.plain_result(f"❌ 网络错误: {e}{ZERO_WIDTH}")
        except Exception as e:
            logger.error(f"获取角色视频失败: {e}")
            yield event.plain_result(f"❌ 获取角色视频失败: {e}{ZERO_WIDTH}")
    
    # ==================== 配置相关命令 ====================
    
    @filter.command("3dp_mosaic")
    async def cmd_set_mosaic(self, event: AstrMessageEvent, level: str = ""):
        """设置图片打码级别
        
        用法: /3dp_mosaic <级别>
        级别: none, light, medium, heavy, extreme
        """
        available_levels = list_mosaic_levels()
        
        if not level:
            current = self._runtime_config.get("mosaic_level", "none")
            lines = [
                f"🔒 当前打码级别: {current}",
                "",
                "可用级别:",
            ]
            for lvl in available_levels:
                desc = get_mosaic_level_description(lvl)
                marker = " ✓" if lvl == current else ""
                lines.append(f"  • {lvl}: {desc}{marker}")
            
            lines.append("\n用法: /3dp_mosaic <级别>")
            yield event.plain_result("\n".join(lines) + ZERO_WIDTH)
            return
        
        level = level.lower()
        if level not in available_levels:
            yield event.plain_result(f"❌ 无效的打码级别: {level}\n可用级别: {', '.join(available_levels)}{ZERO_WIDTH}")
            return
        
        try:
            self.image_processor.set_mosaic_level(level)
            self._runtime_config["mosaic_level"] = level
            # 同步保存到配置文件
            self.plugin_config["mosaic_level"] = level
            self.plugin_config.save_config()
            desc = get_mosaic_level_description(level)
            yield event.plain_result(f"✅ 打码级别已设置为: {level}\n{desc}{ZERO_WIDTH}")
        except Exception as e:
            yield event.plain_result(f"❌ 设置失败: {e}{ZERO_WIDTH}")
    
    @filter.command("3dp_proxy")
    async def cmd_set_proxy(self, event: AstrMessageEvent, proxy_url: str = ""):
        """设置代理地址
        
        用法: /3dp_proxy <代理地址>
        示例: /3dp_proxy http://127.0.0.1:7890
        清除代理: /3dp_proxy clear
        """
        current = self._runtime_config.get("proxy", "")
        
        if not proxy_url:
            if current:
                yield event.plain_result(f"🌐 当前代理: {current}\n\n用法:\n• /3dp_proxy <地址> - 设置代理\n• /3dp_proxy clear - 清除代理{ZERO_WIDTH}")
            else:
                yield event.plain_result(f"🌐 当前未设置代理\n\n用法:\n• /3dp_proxy <地址> - 设置代理\n示例: /3dp_proxy http://127.0.0.1:7890{ZERO_WIDTH}")
            return
        
        if proxy_url.lower() == "clear":
            self._runtime_config["proxy"] = ""
            self.client.proxy = None
            self.image_processor.proxy = None
            # 同步保存到配置文件
            self.plugin_config["proxy"] = ""
            self.plugin_config.save_config()
            yield event.plain_result(f"✅ 代理已清除{ZERO_WIDTH}")
            return
        
        # 验证代理格式
        if not proxy_url.startswith(("http://", "https://", "socks5://")):
            yield event.plain_result(f"❌ 代理格式无效\n请使用: http://host:port 或 socks5://host:port{ZERO_WIDTH}")
            return
        
        self._runtime_config["proxy"] = proxy_url
        self.client.proxy = proxy_url
        self.image_processor.proxy = proxy_url
        # 同步保存到配置文件
        self.plugin_config["proxy"] = proxy_url
        self.plugin_config.save_config()
        yield event.plain_result(f"✅ 代理已设置为: {proxy_url}{ZERO_WIDTH}")
    
    @filter.command("3dp_status")
    async def cmd_status(self, event: AstrMessageEvent):
        """查看插件状态
        
        用法: /3dp_status
        """
        proxy = self._runtime_config.get("proxy", "") or "未设置"
        mosaic = self._runtime_config.get("mosaic_level", "none")
        mosaic_desc = get_mosaic_level_description(mosaic)
        timeout = self._runtime_config.get("timeout", 30)
        
        cache_size = 0
        if self._cache_dir and self._cache_dir.exists():
            for f in self._cache_dir.iterdir():
                if f.is_file():
                    cache_size += f.stat().st_size
        
        cache_size_str = f"{cache_size / 1024:.1f} KB" if cache_size < 1024 * 1024 else f"{cache_size / 1024 / 1024:.1f} MB"
        
        lines = [
            "📊 3D-Porn 插件状态",
            "",
            f"🌐 代理: {proxy}",
            f"🔒 打码级别: {mosaic} ({mosaic_desc})",
            f"⏱️ 超时时间: {timeout}秒",
            f"📁 缓存大小: {cache_size_str}",
            f"🔗 目标网站: {ROOT_URL}",
        ]
        
        yield event.plain_result("\n".join(lines) + ZERO_WIDTH)
    
    @filter.command("3dp_clear_cache")
    async def cmd_clear_cache(self, event: AstrMessageEvent):
        """清理缓存
        
        用法: /3dp_clear_cache
        """
        await self._cleanup_cache()
        # 重新创建缓存目录
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        yield event.plain_result(f"✅ 缓存已清理{ZERO_WIDTH}")
