"""文件工具函数"""
import hashlib
import os
import uuid
from typing import Optional


# 允许的文件 MIME 类型
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/gif",
    "image/webp",
    "image/svg+xml",
    "video/mp4",
    "video/quicktime",
    "video/x-msvideo",
    "application/pdf",
}

# 文件扩展名到 MIME 类型的映射
EXTENSION_TO_CONTENT_TYPE = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".avi": "video/x-msvideo",
    ".pdf": "application/pdf",
}


def generate_unique_filename(original_filename: str, prefix: str = "") -> str:
    """生成唯一文件名

    Args:
        original_filename: 原始文件名
        prefix: 文件名前缀

    Returns:
        str: 唯一文件名（包含扩展名）
    """
    ext = os.path.splitext(original_filename)[1].lower() or ".bin"
    unique_id = uuid.uuid4().hex[:12]
    if prefix:
        return f"{prefix}_{unique_id}{ext}"
    return f"{unique_id}{ext}"


def get_content_type_from_extension(filename: str) -> str:
    """根据文件扩展名获取 MIME 类型

    Args:
        filename: 文件名

    Returns:
        str: MIME 类型，未知则返回 application/octet-stream
    """
    ext = os.path.splitext(filename)[1].lower()
    return EXTENSION_TO_CONTENT_TYPE.get(ext, "application/octet-stream")


def validate_file_type(content_type: str, allowed_types: Optional[set] = None) -> bool:
    """验证文件类型是否允许

    Args:
        content_type: MIME 类型
        allowed_types: 允许的类型集合，None 则使用默认集合

    Returns:
        bool: 是否允许
    """
    if allowed_types is None:
        allowed_types = ALLOWED_CONTENT_TYPES
    return content_type in allowed_types


def calculate_file_md5(file_content: bytes) -> str:
    """计算文件内容的 MD5 哈希值

    Args:
        file_content: 文件内容

    Returns:
        str: MD5 哈希值（十六进制字符串）
    """
    return hashlib.md5(file_content).hexdigest()


def get_file_extension(filename: str) -> str:
    """获取文件扩展名

    Args:
        filename: 文件名

    Returns:
        str: 扩展名（包含点号），如 '.jpg'
    """
    return os.path.splitext(filename)[1].lower()


def sanitize_filename(filename: str) -> str:
    """清理文件名，移除不安全字符

    Args:
        filename: 原始文件名

    Returns:
        str: 清理后的文件名
    """
    # 移除路径分隔符和特殊字符
    filename = os.path.basename(filename)
    # 替换空格为下划线
    filename = filename.replace(" ", "_")
    # 只保留字母、数字、下划线、点和连字符
    import re
    filename = re.sub(r"[^\w.\-]", "", filename)
    return filename
