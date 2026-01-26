"""
性能监控中间件

记录API请求的性能指标，包括响应时间、内存使用等
"""
import time
import logging
import traceback
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import psutil
import os


logger = logging.getLogger(__name__)


class PerformanceMonitorMiddleware(BaseHTTPMiddleware):
    """性能监控中间件"""

    def __init__(
        self,
        app: ASGIApp,
        enable_logging: bool = True,
        slow_request_threshold: float = 1.0,  # 慢请求阈值（秒）
        log_level: str = "INFO"
    ):
        super().__init__(app)
        self.enable_logging = enable_logging
        self.slow_request_threshold = slow_request_threshold
        self.log_level = log_level
        self.process = psutil.Process(os.getpid())

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理请求并记录性能指标"""

        # 记录请求开始时间
        start_time = time.time()
        start_memory = self.process.memory_info().rss / 1024 / 1024  # MB

        # 获取请求信息
        method = request.method
        url = str(request.url)
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"

        try:
            # 调用下一个中间件/路由
            response = await call_next(request)

            # 记录响应结束时间
            end_time = time.time()
            end_memory = self.process.memory_info().rss / 1024 / 1024  # MB

            # 计算性能指标
            duration = end_time - start_time
            memory_delta = end_memory - start_memory
            status_code = response.status_code

            # 记录性能日志
            if self.enable_logging:
                self._log_performance(
                    method=method,
                    path=path,
                    status_code=status_code,
                    duration=duration,
                    memory_delta=memory_delta,
                    client_ip=client_ip,
                )

            # 添加性能响应头
            response.headers["X-Process-Time"] = f"{duration:.3f}"
            response.headers["X-Memory-Delta"] = f"{memory_delta:.2f}MB"

            # 慢请求警告
            if duration > self.slow_request_threshold:
                logger.warning(
                    f"Slow request detected: {method} {path} "
                    f"took {duration:.3f}s (threshold: {self.slow_request_threshold}s)"
                )

            return response

        except Exception as e:
            # 记录错误
            end_time = time.time()
            duration = end_time - start_time

            logger.error(
                f"Request failed: {method} {url} "
                f"after {duration:.3f}s - {str(e)}\n"
                f"Traceback: {traceback.format_exc()}"
            )
            raise

    def _log_performance(
        self,
        method: str,
        path: str,
        status_code: int,
        duration: float,
        memory_delta: float,
        client_ip: str
    ):
        """记录性能日志"""

        log_data = {
            "method": method,
            "path": path,
            "status": status_code,
            "duration_ms": round(duration * 1000, 2),
            "memory_delta_mb": round(memory_delta, 2),
            "client_ip": client_ip,
        }

        # 根据响应状态选择日志级别
        if status_code >= 500:
            log_func = logger.error
        elif status_code >= 400:
            log_func = logger.warning
        else:
            log_func = getattr(logger, self.log_level.lower(), logger.info)

        log_func(
            f"{method} {path} - Status: {status_code} - "
            f"{duration*1000:.2f}ms - Memory: {memory_delta:+.2f}MB - IP: {client_ip}",
            extra={"performance": log_data}
        )


class RequestCounterMiddleware(BaseHTTPMiddleware):
    """请求计数中间件"""

    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.request_count = 0
        self.request_counts_by_path = {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """统计请求数量"""

        self.request_count += 1
        path = request.url.path

        if path not in self.request_counts_by_path:
            self.request_counts_by_path[path] = 0
        self.request_counts_by_path[path] += 1

        # 添加统计信息到响应头
        response = await call_next(request)
        response.headers["X-Request-Count"] = str(self.request_count)
        response.headers["X-Path-Request-Count"] = str(self.request_counts_by_path.get(path, 0))

        return response

    def get_stats(self) -> dict:
        """获取统计信息"""
        return {
            "total_requests": self.request_count,
            "requests_by_path": self.request_counts_by_path.copy(),
        }


# 全局计数器实例
_request_counter_middleware: RequestCounterMiddleware | None = None


def get_request_counter() -> RequestCounterMiddleware | None:
    """获取请求计数器中间件实例"""
    return _request_counter_middleware


def set_request_counter(middleware: RequestCounterMiddleware):
    """设置请求计数器中间件实例"""
    global _request_counter_middleware
    _request_counter_middleware = middleware
