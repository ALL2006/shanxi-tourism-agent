"""
应用配置
使用pydantic-settings管理配置
"""
from typing import Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""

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

    class Config:
        """配置加载选项"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()
