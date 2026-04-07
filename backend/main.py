"""佛学文章生成智能体 - 后端入口"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger

from api import article, auth, history, setting
from config.settings import settings
from core.exceptions import (
    BusinessException,
    RequestLoggingMiddleware,
    global_exception_handler,
    business_exception_handler,
    http_exception_handler,
    validation_exception_handler,
)
from core.rate_limit import RateLimitMiddleware
from db.mysql_oper import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("应用启动，初始化数据库连接...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info(f"LLM 模式: {'外部模型 ({})'.format(settings.LLM_MODEL) if settings.LLM_API_KEY else '内置佛学知识引擎'}")
    yield
    logger.info("应用关闭，释放资源...")
    await engine.dispose()


app = FastAPI(
    title="佛学文章生成智能体",
    description="基于LLM的佛学文章生成系统，支持风格模仿、内容爬取、冲突校验",
    version="1.0.0",
    lifespan=lifespan,
)

# 中间件（注册顺序：后注册的先执行）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(RateLimitMiddleware)

# 异常处理（统一 JSON 响应格式）
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(article.router, prefix="/api/article", tags=["文章"])
app.include_router(setting.router, prefix="/api/setting", tags=["设置"])
app.include_router(history.router, prefix="/api/history", tags=["历史"])


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "buddha-article-agent"}


# 静态文件服务
os.makedirs("./uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="./uploads"), name="uploads")
