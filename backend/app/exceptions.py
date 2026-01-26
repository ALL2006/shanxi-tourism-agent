"""
统一异常处理模块

定义应用自定义异常类和全局异常处理器
"""
from typing import Any, Dict, Optional
from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging


logger = logging.getLogger(__name__)


# ========== 自定义异常类 ==========

class AppException(Exception):
    """应用基础异常类"""

    def __init__(
        self,
        message: str,
        code: str = "APP_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class ValidationException(AppException):
    """数据验证异常"""

    def __init__(
        self,
        message: str = "数据验证失败",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class NotFoundException(AppException):
    """资源未找到异常"""

    def __init__(
        self,
        message: str = "资源未找到",
        resource: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if resource:
            message = f"{resource}未找到"
        super().__init__(
            message=message,
            code="NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details=details
        )


class BusinessException(AppException):
    """业务逻辑异常"""

    def __init__(
        self,
        message: str = "业务处理失败",
        code: str = "BUSINESS_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class ExternalServiceException(AppException):
    """外部服务异常"""

    def __init__(
        self,
        message: str = "外部服务调用失败",
        service: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        if service:
            message = f"{service}调用失败"
        super().__init__(
            message=message,
            code="EXTERNAL_SERVICE_ERROR",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details
        )


class AuthenticationException(AppException):
    """认证异常"""

    def __init__(
        self,
        message: str = "认证失败",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="AUTHENTICATION_ERROR",
            status_code=status.HTTP_401_UNAUTHORIZED,
            details=details
        )


class RateLimitException(AppException):
    """请求频率限制异常"""

    def __init__(
        self,
        message: str = "请求过于频繁",
        retry_after: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            code="RATE_LIMIT_EXCEEDED",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            details=details
        )
        self.retry_after = retry_after


# ========== 全局异常处理器 ==========

async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """应用异常处理器"""

    # 记录错误日志
    logger.error(
        f"AppException: {exc.code} - {exc.message}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "code": exc.code,
            "details": exc.details,
        }
    )

    # 构造响应
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": exc.code,
            "message": exc.message,
            "data": None,
            "details": exc.details,
            "meta": {
                "path": request.url.path,
                "timestamp": None,
            }
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """HTTP异常处理器"""

    logger.warning(
        f"HTTPException: {exc.status_code} - {exc.detail}",
        extra={
            "path": request.url.path,
            "method": request.method,
        }
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": f"HTTP_{exc.status_code}",
            "message": str(exc.detail),
            "data": None,
            "meta": {
                "path": request.url.path,
            }
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """数据验证异常处理器"""

    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })

    logger.warning(
        f"ValidationException: {len(errors)} errors",
        extra={
            "path": request.url.path,
            "method": request.method,
            "errors": errors,
        }
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "code": "VALIDATION_ERROR",
            "message": "请求数据验证失败",
            "data": None,
            "details": {"errors": errors},
            "meta": {
                "path": request.url.path,
            }
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """通用异常处理器"""

    # 记录完整的异常信息
    logger.exception(
        f"Unhandled exception: {type(exc).__name__} - {str(exc)}",
        extra={
            "path": request.url.path,
            "method": request.method,
        }
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "code": "INTERNAL_SERVER_ERROR",
            "message": "服务器内部错误" if not logger.isEnabledFor(logging.DEBUG) else str(exc),
            "data": None,
            "meta": {
                "path": request.url.path,
            }
        }
    )


# ========== 异常注册辅助函数 ==========

def register_exception_handlers(app):
    """注册所有异常处理器到FastAPI应用"""

    # 应用自定义异常
    app.add_exception_handler(AppException, app_exception_handler)

    # FastAPI HTTP异常
    app.add_exception_handler(HTTPException, http_exception_handler)

    # Starlette HTTP异常
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)

    # 请求验证异常
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    # 通用异常处理器（最后注册，作为兜底）
    app.add_exception_handler(Exception, general_exception_handler)
