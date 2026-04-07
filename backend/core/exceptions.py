"""全局异常处理 + 请求日志中间件"""
import time
import uuid

from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware


class BusinessException(Exception):
    """业务异常，用于主动抛出可预期的错误"""
    def __init__(self, code: int = 400, message: str = "业务异常"):
        self.code = code
        self.message = message


async def global_exception_handler(request: Request, exc: Exception):
    """未捕获异常 → 500"""
    logger.error(f"[500] {request.method} {request.url.path} - {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "服务器内部错误", "data": None},
    )


async def business_exception_handler(request: Request, exc: BusinessException):
    """业务异常 → 自定义状态码"""
    logger.warning(f"[{exc.code}] {request.method} {request.url.path} - {exc.message}")
    return JSONResponse(
        status_code=exc.code,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP 异常 → 统一格式"""
    logger.warning(f"[{exc.status_code}] {request.method} {request.url.path} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail, "data": None},
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """参数校验异常 → 422，返回具体字段错误"""
    errors = exc.errors()
    detail_msgs = []
    for err in errors:
        field = " → ".join(str(loc) for loc in err.get("loc", []) if str(loc) != "body")
        msg = err.get("msg", "校验失败")
        detail_msgs.append(f"{field}: {msg}" if field else msg)
    message = "；".join(detail_msgs) if detail_msgs else "请求参数校验失败"
    logger.warning(f"[422] {request.method} {request.url.path} - {message}")
    return JSONResponse(
        status_code=422,
        content={"code": 422, "message": message, "data": None},
    )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件：记录每个请求的方法、路径、耗时、状态码"""

    async def dispatch(self, request: Request, call_next):
        request_id = uuid.uuid4().hex[:8]
        start_time = time.time()
        # 跳过健康检查和静态文件的日志
        path = request.url.path
        skip_log = path in ("/api/health",) or path.startswith("/uploads/")

        if not skip_log:
            logger.info(f"[{request_id}] → {request.method} {path}")

        response = await call_next(request)

        if not skip_log:
            elapsed = (time.time() - start_time) * 1000
            logger.info(f"[{request_id}] ← {response.status_code} ({elapsed:.1f}ms)")

        response.headers["X-Request-ID"] = request_id
        return response
