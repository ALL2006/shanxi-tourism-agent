"""
应用配置
使用pydantic-settings管理配置
"""
from typing import Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""

    # HuggingFace配置
    HF_ENDPOINT: str = "https://hf-mirror.com"  # 国内镜像站点

    # 数据源配置
    DATA_SOURCE: Literal["mock", "real"] = "mock"

    # API配置
    API_V1_STR: str = "/api/v1"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # 项目信息
    PROJECT_NAME: str = "山西文旅智能体"
    VERSION: str = "1.0.0"

    # 真实API配置（预留，未来接入真实数据时使用）
    WEATHER_API_KEY: str = ""
    WEATHER_API_URL: str = ""

    # 和风天气API配置
    QWEATHER_API_KEY: str = ""  # 从和风天气开发平台获取

    ATTRACTION_API_KEY: str = ""
    ATTRACTION_API_URL: str = ""

    # LLM配置
    LLM_PROVIDER: str = "zhipu"  # 服务提供商: zhipu, openai, dashscope, qianfan
    LLM_API_KEY: str = ""  # 从环境变量读取
    LLM_API_URL: str = ""  # 自定义API地址（可选）
    LLM_MODEL: str = "glm-4-flash"  # 默认模型
    LLM_TEMPERATURE: float = 0.7  # 默认温度
    LLM_MAX_TOKENS: int = 2000  # 默认最大token数
    LLM_TIMEOUT: float = 60.0  # 请求超时时间（秒）

    # 真实数据文件路径
    REAL_DATA_PATH: str = "split_data/sheet1_已知家庭圈标识数据.csv"

    # 数据库配置（预留）
    DATABASE_URL: str = ""

    # 向量数据库配置
    VECTOR_DB_TYPE: str = "chroma"  # chroma, faiss, milvus
    VECTOR_DB_PATH: str = "data/vector_db"  # 向量数据库存储路径
    EMBEDDING_MODEL: str = "sentence-transformers"  # sentence-transformers, openai, zhipu
    EMBEDDING_MODEL_NAME: str = "paraphrase-multilingual-MiniLM-L12-v2"  # 支持中文

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False

    # ========== 阶段二：知识图谱配置 ==========
    KNOWLEDGE_GRAPH_ENABLED: bool = True
    KNOWLEDGE_GRAPH_PATH: str = "data/knowledge_graph"
    KNOWLEDGE_GRAPH_AUTO_LOAD: bool = True

    # ========== 阶段二：Agent系统配置 ==========
    AGENT_ENABLED: bool = True
    AGENT_MAX_STEPS: int = 5  # 最大执行步骤数
    AGENT_TIMEOUT: float = 30.0  # 单个工具执行超时（秒）
    AGENT_FALLBACK_TO_RULES: bool = True  # LLM规划失败时使用规则规划

    # ========== 阶段二：提示词工程配置 ==========
    PROMPT_TEMPLATE_DIR: str = "app/prompts/templates"
    PROMPT_USE_FEW_SHOT: bool = True
    PROMPT_FEW_SHOT_COUNT: int = 3  # Few-Shot示例数量
    PROMPT_CONTEXT_LENGTH: int = 2000  # 提示词最大上下文长度

    # ========== 阶段三：智能推荐引擎配置 ==========
    RECOMMENDATION_ENABLED: bool = True
    RECOMMENDATION_MAX_ITEMS: int = 10  # 最大推荐数量
    RECOMMENDATION_DIVERSITY_FACTOR: float = 0.3  # 多样性系数
    RECOMMENDATION_COLD_START_ITEMS: int = 5  # 冷启动推荐数量

    # ========== 阶段三：预测分析系统配置 ==========
    PREDICTION_ENABLED: bool = True
    PREDICTION_MODEL_TYPE: str = "moving_average"  # moving_average, linear_trend, arima
    PREDICTION_CONFIDENCE_LEVEL: float = 0.95  # 置信水平
    PREDICTION_MAX_DAYS: int = 90  # 最大预测天数
    PREDICTION_ANOMALY_THRESHOLD: float = 2.0  # 异常检测阈值（Z-score）

    # ========== 阶段四：视觉优化配置 ==========
    VISUALIZATION_3D_ENABLED: bool = True  # 3D可视化开关
    VISUALIZATION_TERRAIN_RESOLUTION: int = 128  # 地形网格分辨率
    VISUALIZATION_MAX_PARTICLES: int = 10000  # 最大粒子数
    VISUALIZATION_MAX_INSTANCES: int = 5000  # 最大实例数（城市标记）

    # ========== 阶段四：WebSocket配置 ==========
    WEBSOCKET_ENABLED: bool = True  # WebSocket服务开关
    WEBSOCKET_UPDATE_INTERVAL: int = 5  # 数据更新间隔（秒）
    WEBSOCKET_MAX_CONNECTIONS: int = 100  # 最大连接数
    WEBSOCKET_HEARTBEAT_INTERVAL: int = 30  # 心跳间隔（秒）

    # ========== 阶段四：实时数据配置 ==========
    REALTIME_DATA_HISTORY_SIZE: int = 100  # 历史数据缓存大小
    REALTIME_DATA_BUFFER_SIZE: int = 1000  # 数据缓冲区大小
    REALTIME_DATA_COMPRESSION: bool = False  # 数据压缩开关

    class Config:
        """配置加载选项"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
