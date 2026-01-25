"""
山西文旅智能体 - FastAPI后端主入口
"""
import os
import sys
import json

# 禁用 orjson，使用标准 json 模块 (必须在导入 fastapi 之前设置)
os.environ["FASTAPI_IGNORE_ORJSON"] = "1"

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response, JSONResponse
from contextlib import asynccontextmanager
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 导入日志配置
from app.config.logging_config import setup_logging

# 导入API路由
from app.api.v1 import tourist, enterprise, government


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("山西文旅智能体后端启动中...")

    # 初始化日志系统
    setup_logging(level="DEBUG")

    yield
    # 关闭时执行
    print("山西文旅智能体后端已关闭")


# 自定义 JSONResponse 类，确保使用 UTF-8 编码
class UTF8JSONResponse(JSONResponse):
    """支持 UTF-8 编码的 JSON 响应"""
    # 设置媒体类型，明确指定 UTF-8 字符集
    media_type = "application/json; charset=utf-8"

    def render(self, content) -> bytes:
        # 使用 ensure_ascii=False 来正确处理中文字符
        return json.dumps(
            content,
            ensure_ascii=False,
            allow_nan=True,
            indent=None,
            separators=(",", ":"),
        ).encode("utf-8")


# 创建FastAPI应用
app = FastAPI(
    title="山西文旅智能体API",
    description="基于运营商位置信令数据的智慧文旅AI智能体后端服务",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
    default_response_class=UTF8JSONResponse
)

# 配置CORS - 动态允许localhost的任何端口
is_dev = os.getenv("ENV", "dev") == "dev"

if is_dev:
    # 开发环境：允许所有localhost和127.0.0.1的端口
    # 使用["*"]会导致与allow_credentials冲突，所以用中间件动态处理
    allow_origins = ["*"]  # 开发环境宽松策略
else:
    # 生产环境：从环境变量读取
    allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "")
    allow_origins = [origin.strip() for origin in allowed_origins_env.split(",") if origin.strip()]
    if not allow_origins:
        allow_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


# 添加中间件来设置 UTF-8 编码响应头
@app.middleware("http")
async def set_utf8_charset(request: Request, call_next):
    """为所有 JSON 响应添加 UTF-8 字符集声明"""
    response = await call_next(request)
    content_type = response.headers.get("content-type", "")
    if "application/json" in content_type and "charset" not in content_type:
        response.headers["content-type"] = "application/json; charset=utf-8"
    return response

# 注册路由
app.include_router(tourist.router, prefix="/api/v1/tourist", tags=["游客端"])
app.include_router(enterprise.router, prefix="/api/v1/enterprise", tags=["企业端"])
app.include_router(government.router, prefix="/api/v1/government", tags=["政府端"])

# 挂载静态文件目录
data_dir = project_root / "data"
pictures_dir = data_dir / "pictures"
if pictures_dir.exists():
    # 使用absolute路径确保静态文件服务正常工作
    app.mount("/pictures", StaticFiles(directory=str(pictures_dir.resolve())), name="pictures")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "山西文旅智能体API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/api/docs"
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "shanxi-tourism-agent",
        "version": "2.0.0"
    }


@app.get("/api/test-meta")
async def test_meta():
    """测试meta字段"""
    return {
        "success": True,
        "data": {"test": "value"},
        "message": "测试",
        "meta": {"data_source": "mock"}
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
