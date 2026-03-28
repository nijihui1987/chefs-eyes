"""缩略图服务"""
import os
import uuid
from io import BytesIO
from typing import Optional, Tuple

from PIL import Image

# 默认缩略图配置
DEFAULT_THUMBNAIL_WIDTH = 1280  # 720P 宽度 (1280x720)
DEFAULT_THUMBNAIL_HEIGHT = 720   # 720P 高度
DEFAULT_QUALITY = 85


class ThumbnailService:
    """缩略图生成服务"""

    def __init__(
        self,
        thumbnail_dir: Optional[str] = None,
        thumbnail_width: int = DEFAULT_THUMBNAIL_WIDTH,
        thumbnail_height: int = DEFAULT_THUMBNAIL_HEIGHT,
        quality: int = DEFAULT_QUALITY,
    ):
        """初始化缩略图服务

        Args:
            thumbnail_dir: 缩略图存储目录
            thumbnail_width: 缩略图最大宽度
            thumbnail_height: 缩略图最大高度
            quality: JPEG 压缩质量
        """
        self.thumbnail_dir = thumbnail_dir
        self.thumbnail_width = thumbnail_width
        self.thumbnail_height = thumbnail_height
        self.quality = quality

    def _ensure_dir(self, dir_path: str) -> None:
        """确保目录存在"""
        os.makedirs(dir_path, exist_ok=True)

    def _get_thumbnail_dir(self) -> str:
        """获取缩略图目录路径"""
        if self.thumbnail_dir:
            return self.thumbnail_dir

        # 默认使用项目根目录下的 data/thumbnails
        from pathlib import Path
        project_root = Path(__file__).parent.parent.parent.parent
        thumb_dir = os.path.join(project_root, "data", "thumbnails")
        self._ensure_dir(thumb_dir)
        return thumb_dir

    def generate_thumbnail(
        self,
        image_content: bytes,
        prefix: str = "thumb",
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
    ) -> Tuple[bytes, str]:
        """生成缩略图

        Args:
            image_content: 原始图片内容
            prefix: 缩略图前缀
            max_width: 最大宽度，None 则使用默认
            max_height: 最大高度，None 则使用默认

        Returns:
            Tuple[bytes, str]: (缩略图内容, 文件名)
        """
        img = Image.open(BytesIO(image_content))

        width, height = img.size
        target_width = max_width or self.thumbnail_width
        target_height = max_height or self.thumbnail_height

        # 计算缩放比例
        scale = min(target_width / width, target_height / height, 1.0)

        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 转换为 RGB（JPEG 不支持透明通道）
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        # 生成缩略图文件名
        filename = f"{prefix}_{uuid.uuid4().hex[:12]}.jpg"
        thumb_dir = self._get_thumbnail_dir()
        thumb_path = os.path.join(thumb_dir, filename)

        # 保存缩略图
        output = BytesIO()
        img.save(output, format="JPEG", quality=self.quality)
        thumbnail_content = output.getvalue()

        # 同时保存到磁盘
        with open(thumb_path, "wb") as f:
            f.write(thumbnail_content)

        return thumbnail_content, filename

    def generate_thumbnail_to_path(
        self,
        image_content: bytes,
        output_path: str,
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
    ) -> str:
        """生成缩略图并保存到指定路径

        Args:
            image_content: 原始图片内容
            output_path: 输出文件路径
            max_width: 最大宽度
            max_height: 最大高度

        Returns:
            str: 输出文件路径
        """
        img = Image.open(BytesIO(image_content))

        width, height = img.size
        target_width = max_width or self.thumbnail_width
        target_height = max_height or self.thumbnail_height

        # 计算缩放比例
        scale = min(target_width / width, target_height / height, 1.0)

        if scale < 1.0:
            new_width = int(width * scale)
            new_height = int(height * scale)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # 转换为 RGB
        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        # 确保目录存在
        self._ensure_dir(os.path.dirname(output_path))

        # 保存
        img.save(output_path, format="JPEG", quality=self.quality)

        return output_path

    def create_thumbnail_url(self, filename: str, base_url: str = "/api/v1/thumbnails") -> str:
        """生成缩略图的访问 URL

        Args:
            filename: 缩略图文件名
            base_url: 基础 URL

        Returns:
            str: 缩略图访问 URL
        """
        return f"{base_url}/{filename}"


# 全局单例
_thumbnail_service: Optional[ThumbnailService] = None


def get_thumbnail_service() -> ThumbnailService:
    """获取缩略图服务单例实例

    Returns:
        ThumbnailService: 缩略图服务实例
    """
    global _thumbnail_service
    if _thumbnail_service is None:
        _thumbnail_service = ThumbnailService()
    return _thumbnail_service
