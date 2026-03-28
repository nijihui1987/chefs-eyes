"""FastAPI 应用入口"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import AppException

# 导入各域路由
from app.foundation.user import auth_router, users_router
from app.foundation import task_router, billing_router, config_router
from app.infrastructure import feature_router
from app.infrastructure.storage.api import router as storage_router
from app.plugins.smart_slice.api import router as smart_slice_router

# 保留健康检查路由（无前缀）
from app.api.v1.system import health_router, operation_log_router

# 导入 v1 业务路由（masterpiece 等）
from app.api.v1.business import masterpiece_router


# 初始化日志
setup_logging(log_level=settings.LOG_LEVEL, log_file=settings.LOG_FILE)
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("应用启动")

    # 确保静态目录存在
    os.makedirs(settings.STATIC_DIR, exist_ok=True)
    os.makedirs(os.path.join(settings.STATIC_DIR, "images", "avatars"), exist_ok=True)

    # 启动任务队列服务
    from app.services.task_queue_service import task_queue_service
    await task_queue_service.start()

    yield

    # 停止任务队列服务
    await task_queue_service.stop()
    logger.info("应用关闭")


app = FastAPI(
    title="餐饮视觉工作台 API",
    description="餐饮品牌视觉管理和营销素材生成后端 API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 挂载静态文件目录
os.makedirs(settings.STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=settings.STATIC_DIR), name="static")

# 请求体大小限制中间件（10MB）
@app.middleware("http")
async def limit_request_body_size(request: Request, call_next):
    """限制请求体大小为 10MB，超过返回 413"""
    MAX_BODY_SIZE = 10 * 1024 * 1024  # 10MB
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > MAX_BODY_SIZE:
        return JSONResponse(
            status_code=413,
            content={"detail": "请求体过大，最大支持 10MB"}
        )
    response = await call_next(request)
    return response


# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 异常处理器
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """应用异常处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=exc.headers,
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理"""
    logger.error(f"未处理异常: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )


# 注册路由 - 统一使用 /api/core 前缀
app.include_router(health_router)  # /health - 健康检查无前缀

# Foundation 域路由
app.include_router(auth_router, prefix="/api/core")     # /api/core/auth/*
app.include_router(users_router, prefix="/api/core")    # /api/core/users/*
app.include_router(billing_router, prefix="/api/core")  # /api/core/billing/*
app.include_router(task_router, prefix="/api/core")     # /api/core/tasks/*
app.include_router(config_router, prefix="/api/core")   # /api/core/system/config, /api/core/admin/config

# Infrastructure 域路由
app.include_router(feature_router, prefix="/api/core")  # /api/core/features/*
app.include_router(storage_router, prefix="/api/core")  # /api/core/storage/*

# Plugin 路由
app.include_router(smart_slice_router)  # /api/plugins/smart_slice/* (router 自带前缀)

# V1 业务路由（/api/core/masterpiece/*）
app.include_router(masterpiece_router, prefix="/api/core")

# 系统路由
app.include_router(operation_log_router, prefix="/api/core")  # /api/core/system/operation-logs/*


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "餐饮视觉工作台 API",
        "version": "1.0.0",
        "docs": "/docs",
    }
