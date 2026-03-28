import os
import uuid
from io import BytesIO
from PIL import Image
import httpx

THUMBNAIL_DIR = "data/thumbnails"
THUMBNAIL_WIDTH = 1280  # 720P 宽度 (1280x720)


def get_thumbnail_dir():
    """获取缩略图目录路径"""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), THUMBNAIL_DIR)
    os.makedirs(path, exist_ok=True)
    return path


async def create_thumbnail_from_url(image_url: str, prefix: str = "thumb") -> str:
    """从 OSS URL 下载图片并生成缩略图，返回本地缩略图 URL"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(image_url, timeout=30)
            response.raise_for_status()
            image_content = response.content

        return create_thumbnail_from_content(image_content, prefix)
    except Exception as e:
        print(f"从URL生成缩略图失败: {e}")
        return None


def create_thumbnail_from_content(image_content: bytes, prefix: str = "thumb") -> str:
    """从图片内容生成缩略图，返回本地路径"""
    try:
        img = Image.open(BytesIO(image_content))

        width, height = img.size
        if width > THUMBNAIL_WIDTH:
            new_width = THUMBNAIL_WIDTH
            new_height = int(height * (THUMBNAIL_WIDTH / width))
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        thumb_dir = get_thumbnail_dir()
        filename = f"{prefix}_{uuid.uuid4().hex[:12]}.jpg"
        thumb_path = os.path.join(thumb_dir, filename)

        img.convert('RGB').save(thumb_path, 'JPEG', quality=85)

        return f"/api/v1/thumbnails/{filename}"
    except Exception as e:
        print(f"生成缩略图失败: {e}")
        return None


class ThumbnailService:
    """缩略图服务"""

    def __init__(self):
        self.thumbnail_dir = THUMBNAIL_DIR
        self.thumbnail_width = THUMBNAIL_WIDTH

    async def generate_thumbnail(self, image_url: str, prefix: str = "thumb") -> str:
        """从图片URL生成缩略图

        Args:
            image_url: 图片URL
            prefix: 缩略图前缀

        Returns:
            缩略图URL
        """
        return await create_thumbnail_from_url(image_url, prefix)

    def generate_thumbnail_sync(self, image_content: bytes, prefix: str = "thumb") -> str:
        """同步生成缩略图

        Args:
            image_content: 图片内容
            prefix: 缩略图前缀

        Returns:
            缩略图URL
        """
        return create_thumbnail_from_content(image_content, prefix)


# 全局单例
thumbnail_service = ThumbnailService()