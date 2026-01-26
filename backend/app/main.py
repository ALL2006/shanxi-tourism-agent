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
from app.api.v1 import tourist, enterprise, government, knowledge, websocket

# 导入中间件
from app.middleware import PerformanceMonitorMiddleware, RequestCounterMiddleware, set_request_counter

# 导入异常处理
from app.exceptions import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("山西文旅智能体后端启动中...")

    # 初始化日志系统
    setup_logging(level="DEBUG")

    # 初始化数据库
    try:
        print("初始化数据库...")
        from app.database.database import init_database
        await init_database()
        print("数据库初始化完成")
    except Exception as e:
        print(f"数据库初始化失败: {str(e)}")

    # 初始化RAG知识库
    try:
        print("初始化RAG知识库...")
        from app.services.rag_service import initialize_knowledge_base
        await initialize_knowledge_base()
        print("RAG知识库初始化完成")
    except Exception as e:
        print(f"RAG知识库初始化失败: {str(e)}")

    # ========== 阶段二：初始化知识图谱 ==========
    try:
        print("初始化知识图谱...")
        from app.config.settings import settings
        if settings.KNOWLEDGE_GRAPH_ENABLED and settings.KNOWLEDGE_GRAPH_AUTO_LOAD:
            from app.services.knowledge_graph_service import get_knowledge_graph_service
            kg_service = get_knowledge_graph_service()
            stats = kg_service.get_statistics()
            print(f"知识图谱初始化完成: {stats['entity_count']} 个实体, {stats['relationship_count']} 个关系")
    except Exception as e:
        print(f"知识图谱初始化失败: {str(e)}")

    # ========== 阶段三：初始化智能推荐引擎 ==========
    try:
        print("初始化智能推荐引擎...")
        from app.config.settings import settings
        if settings.RECOMMENDATION_ENABLED:
            from app.services.recommendation_service import get_recommendation_service
            rec_service = get_recommendation_service()
            rec_stats = rec_service.get_statistics()
            print(f"推荐引擎初始化完成: {rec_stats['total_users']} 用户, {rec_stats['total_items']} 物品")
    except Exception as e:
        print(f"推荐引擎初始化失败: {str(e)}")

    # ========== 阶段三：初始化预测分析系统 ==========
    try:
        print("初始化预测分析系统...")
        from app.config.settings import settings
        if settings.PREDICTION_ENABLED:
            from app.services.prediction_service import get_prediction_service
            pred_service = get_prediction_service()
            pred_stats = pred_service.get_statistics()
            print(f"预测系统初始化完成: {pred_stats['total_models']} 个模型, {pred_stats['data_points']} 个数据点")
    except Exception as e:
        print(f"预测系统初始化失败: {str(e)}")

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

# ========== 阶段五：统一异常处理 ==========
register_exception_handlers(app)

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

# ========== 阶段五：性能监控中间件 ==========
# 请求计数中间件
request_counter = RequestCounterMiddleware(app)
set_request_counter(request_counter)
app.add_middleware(RequestCounterMiddleware)

# 性能监控中间件
app.add_middleware(
    PerformanceMonitorMiddleware,
    enable_logging=True,
    slow_request_threshold=1.0,
    log_level="INFO"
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
app.include_router(knowledge.router, prefix="/api/v1", tags=["知识库管理"])
app.include_router(websocket.router, prefix="/api/v1", tags=["WebSocket实时数据"])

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
