"""
应用配置
"""
from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """应用配置"""

    # 数据源配置
    DATA_SOURCE: Literal["mock", "real"] = "mock"

    # 真实API配置（预留）
    WEATHER_API_KEY: str = ""
    WEATHER_API_URL: str = ""

    ATTRACTION_API_KEY: str = ""
    ATTRACTION_API_URL: str = ""

    # LLM配置（预留）
    LLM_API_KEY: str = ""
    LLM_API_URL: str = ""
    LLM_MODEL: str = "gpt-3.5-turbo"

    # 真实数据文件路径
    REAL_DATA_PATH: str = "split_data/sheet1_已知家庭圈标识数据.csv"

    # API配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # 跨域配置
    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173"
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()
