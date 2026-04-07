"""速率限制中间件"""
import time
from collections import defaultdict
from typing import Dict, List, Optional

from fastapi import Request
from fastapi.responses import JSONResponse
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware

from core.auth_utils import decode_token
from db.models import User
from db.mysql_oper import async_session
from sqlalchemy import select


class RateLimiter:
    """内存速率限制器"""

    def __init__(self, max_requests: int = 5, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.user_requests: Dict[int, List[float]] = defaultdict(list)

    def is_allowed(self, user_id: int) -> bool:
        """检查用户是否可以继续请求"""
        now = time.time()
        window_start = now - self.window_seconds

        requests = self.user_requests[user_id]
        requests = [t for t in requests if t > window_start]
        self.user_requests[user_id] = requests

        if len(requests) >= self.max_requests:
            return False

        requests.append(now)
        return True

    def get_remaining(self, user_id: int) -> int:
        """获取用户剩余请求次数"""
        now = time.time()
        window_start = now - self.window_seconds
        requests = [t for t in self.user_requests.get(user_id, []) if t > window_start]
        return max(0, self.max_requests - len(requests))

    def get_reset_time(self, user_id: int) -> int:
        """获取重置时间（秒）"""
        now = time.time()
        window_start = now - self.window_seconds
        requests = [t for t in self.user_requests.get(user_id, []) if t > window_start]
        if not requests:
            return 0
        oldest_request = min(requests)
        return int(oldest_request + self.window_seconds - now)


rate_limiter = RateLimiter(max_requests=5, window_seconds=60)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """速率限制中间件：限制文章生成接口的请求频率"""

    RATE_LIMITED_PATHS = ["/api/article/generate"]

    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        if path not in self.RATE_LIMITED_PATHS:
            return await call_next(request)

        user = await self._get_current_user(request)
        if not user:
            return await call_next(request)

        if not rate_limiter.is_allowed(user.id):
            remaining = rate_limiter.get_remaining(user.id)
            reset_time = rate_limiter.get_reset_time(user.id)
            logger.warning(f"用户 {user.username} 触发速率限制，路径: {path}")

            return JSONResponse(
                status_code=429,
                content={
                    "code": 429,
                    "message": f"请求过于频繁，请稍后再试。剩余请求次数: {remaining}，重置时间: {reset_time}秒",
                    "data": None,
                },
                headers={
                    "X-RateLimit-Limit": str(rate_limiter.max_requests),
                    "X-RateLimit-Remaining": str(remaining),
                    "X-RateLimit-Reset": str(reset_time),
                    "Retry-After": str(reset_time),
                },
            )

        response = await call_next(request)

        remaining = rate_limiter.get_remaining(user.id)
        reset_time = rate_limiter.get_reset_time(user.id)
        response.headers["X-RateLimit-Limit"] = str(rate_limiter.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(reset_time)

        return response

    async def _get_current_user(self, request: Request) -> Optional[User]:
        """从请求中获取当前用户"""
        authorization = request.headers.get("Authorization")
        if not authorization:
            return None

        if not authorization.startswith("Bearer "):
            return None

        token = authorization[7:]
        try:
            payload = decode_token(token)
            user_id = int(payload.get("sub", 0))

            async with async_session() as session:
                result = await session.execute(select(User).where(User.id == user_id))
                user = result.scalar_one_or_none()
                return user
        except Exception:
            return None
