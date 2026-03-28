"""大师成相服务（兼容层）

此文件保留用于向后兼容，新的实现位于 services/smart_slice_service.py
"""
from app.services.smart_slice_service import SmartSliceService

# 为了保持兼容性，MasterpieceService 就是 SmartSliceService
MasterpieceService = SmartSliceService

__all__ = ["MasterpieceService", "SmartSliceService"]
