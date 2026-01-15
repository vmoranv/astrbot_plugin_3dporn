"""
3D-Porn.co API 图片处理工具
支持对图片进行打码处理
"""

import io
from typing import Optional, Tuple
from PIL import Image, ImageFilter

try:
    import aiohttp
except ImportError:
    aiohttp = None


class ImageProcessor:
    """图片处理器，支持打码功能"""
    
    # 打码程度配置
    MOSAIC_LEVELS = {
        "none": 0,        # 不打码
        "light": 10,      # 轻度打码
        "medium": 20,     # 中度打码
        "heavy": 40,      # 重度打码
        "extreme": 80,    # 极度打码
    }
    
    def __init__(self, mosaic_level: str = "none", proxy: Optional[str] = None):
        """
        初始化图片处理器
        
        Args:
            mosaic_level: 打码程度 (none, light, medium, heavy, extreme)
            proxy: 代理地址
        """
        self.mosaic_level = mosaic_level
        self.proxy = proxy
        self._block_size = self.MOSAIC_LEVELS.get(mosaic_level, 0)
    
    def set_mosaic_level(self, level: str):
        """设置打码程度"""
        if level in self.MOSAIC_LEVELS:
            self.mosaic_level = level
            self._block_size = self.MOSAIC_LEVELS[level]
        else:
            raise ValueError(f"无效的打码程度: {level}，可选值: {list(self.MOSAIC_LEVELS.keys())}")
    
    def apply_mosaic(self, image: Image.Image, block_size: Optional[int] = None) -> Image.Image:
        """
        对图片应用马赛克效果
        
        Args:
            image: PIL Image 对象
            block_size: 马赛克块大小，None则使用配置的级别
            
        Returns:
            处理后的 PIL Image 对象
        """
        if block_size is None:
            block_size = self._block_size
        
        if block_size <= 0:
            return image
        
        # 获取原始尺寸
        width, height = image.size
        
        # 计算缩小后的尺寸
        small_width = max(1, width // block_size)
        small_height = max(1, height // block_size)
        
        # 缩小图片
        small = image.resize((small_width, small_height), Image.Resampling.BILINEAR)
        
        # 放大回原尺寸，产生马赛克效果
        mosaic = small.resize((width, height), Image.Resampling.NEAREST)
        
        return mosaic
    
    def apply_blur(self, image: Image.Image, radius: Optional[int] = None) -> Image.Image:
        """
        对图片应用模糊效果
        
        Args:
            image: PIL Image 对象
            radius: 模糊半径，None则根据打码级别自动计算
            
        Returns:
            处理后的 PIL Image 对象
        """
        if radius is None:
            radius = self._block_size * 2
        
        if radius <= 0:
            return image
        
        return image.filter(ImageFilter.GaussianBlur(radius=radius))
    
    def process_image(self, image: Image.Image, mode: str = "mosaic") -> Image.Image:
        """
        处理图片
        
        Args:
            image: PIL Image 对象
            mode: 处理模式 (mosaic, blur, both)
            
        Returns:
            处理后的 PIL Image 对象
        """
        if self._block_size <= 0:
            return image
        
        if mode == "mosaic":
            return self.apply_mosaic(image)
        elif mode == "blur":
            return self.apply_blur(image)
        elif mode == "both":
            img = self.apply_mosaic(image)
            return self.apply_blur(img, radius=self._block_size // 2)
        else:
            return image
    
    async def download_and_process(
        self, 
        url: str, 
        mode: str = "mosaic",
        timeout: int = 30
    ) -> Tuple[bytes, str]:
        """
        下载并处理图片
        
        Args:
            url: 图片 URL
            mode: 处理模式
            timeout: 超时时间
            
        Returns:
            (图片字节数据, 图片格式)
        """
        if aiohttp is None:
            raise ImportError("需要安装 aiohttp 库")
        
        connector = aiohttp.TCPConnector(ssl=False)
        async with aiohttp.ClientSession(connector=connector, trust_env=True) as session:
            async with session.get(
                url, 
                proxy=self.proxy,
                timeout=aiohttp.ClientTimeout(total=timeout)
            ) as response:
                if response.status != 200:
                    raise Exception(f"下载失败: HTTP {response.status}")
                
                data = await response.read()
        
        # 处理图片
        image = Image.open(io.BytesIO(data))
        
        # 转换为 RGB 模式（处理 RGBA 或其他模式）
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        # 应用处理
        processed = self.process_image(image, mode)
        
        # 转换回字节
        output = io.BytesIO()
        img_format = "JPEG"
        processed.save(output, format=img_format, quality=85)
        output.seek(0)
        
        return output.read(), img_format.lower()
    
    def process_local_file(
        self, 
        input_path: str, 
        output_path: Optional[str] = None,
        mode: str = "mosaic"
    ) -> str:
        """
        处理本地图片文件
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径，None则覆盖原文件
            mode: 处理模式
            
        Returns:
            输出文件路径
        """
        if output_path is None:
            output_path = input_path
        
        image = Image.open(input_path)
        
        # 转换为 RGB 模式
        if image.mode in ('RGBA', 'LA', 'P'):
            background = Image.new('RGB', image.size, (255, 255, 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background
        elif image.mode != 'RGB':
            image = image.convert('RGB')
        
        processed = self.process_image(image, mode)
        processed.save(output_path, quality=85)
        
        return output_path


def get_mosaic_level_description(level: str) -> str:
    """获取打码程度的描述"""
    descriptions = {
        "none": "无打码 - 显示原图",
        "light": "轻度打码 - 略微模糊",
        "medium": "中度打码 - 明显模糊",
        "heavy": "重度打码 - 高度模糊",
        "extreme": "极度打码 - 完全模糊",
    }
    return descriptions.get(level, "未知程度")


def list_mosaic_levels() -> list:
    """列出所有可用的打码程度"""
    return list(ImageProcessor.MOSAIC_LEVELS.keys())