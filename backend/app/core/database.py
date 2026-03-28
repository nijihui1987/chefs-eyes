"""数据库连接管理

此文件提供向后兼容的导入。
实际实现已迁移到 app.core.database 包。
新代码应从 app.core.database 导入。
"""
from app.core.database.base import Base
from app.core.database.engine import engine
from app.core.database.session import SessionDep, get_db

# 保持向后兼容 - SessionLocal 已弃用，请使用 get_db 依赖
SessionLocal = None