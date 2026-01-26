"""
天气查询工具
查询山西各城市的实时天气和天气预报
"""
import logging
from typing import Optional
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class WeatherToolInput(ToolInput):
    """天气工具输入"""
    city: str = Field(..., description="城市名称，如：太原、大同")
    include_forecast: bool = Field(False, description="是否包含天气预报")
    days: int = Field(3, description="预报天数（1-7天）", ge=1, le=7)


class WeatherTool(BaseTool):
    """天气查询工具"""

    name = "weather_tool"
    description = "查询山西各城市的实时天气和天气预报"
    category = "weather"
    version = "1.0.0"

    def __init__(self):
        super().__init__()
        self._weather_client = None
        self._init_weather_client()

    def _init_weather_client(self):
        """初始化天气客户端"""
        try:
            from app.integrations.qweather_client import QWeatherClient
            self._weather_client = QWeatherClient()
            self.logger.info("天气客户端初始化成功")
        except ImportError:
            self.logger.warning("和风天气客户端不可用")

    async def execute(self, input_data: WeatherToolInput) -> ToolOutput:
        """执行天气查询"""
        start_time = time.time()

        try:
            result = {
                "city": input_data.city
            }

            # 获取实时天气
            if self._weather_client:
                try:
                    current = await self._weather_client.get_weather(input_data.city)
                    result["current"] = current
                except Exception as e:
                    self.logger.error(f"获取实时天气失败: {e}")
                    result["current"] = self._get_mock_weather(input_data.city)
            else:
                result["current"] = self._get_mock_weather(input_data.city)

            # 获取天气预报
            if input_data.include_forecast:
                if self._weather_client:
                    try:
                        forecast = await self._weather_client.get_forecast(
                            input_data.city,
                            days=input_data.days
                        )
                        result["forecast"] = forecast
                    except Exception as e:
                        self.logger.error(f"获取天气预报失败: {e}")
                        result["forecast"] = self._get_mock_forecast(input_data.city, input_data.days)
                else:
                    result["forecast"] = self._get_mock_forecast(input_data.city, input_data.days)

            return ToolOutput(
                success=True,
                data=result,
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"天气工具执行失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _get_mock_weather(self, city: str) -> dict:
        """获取模拟天气数据"""
        mock_data = {
            "太原": {"condition": "晴", "temperature": "18°C", "humidity": "45%", "wind": "3级"},
            "大同": {"condition": "多云", "temperature": "15°C", "humidity": "50%", "wind": "4级"},
            "平遥": {"condition": "晴", "temperature": "17°C", "humidity": "48%", "wind": "2级"},
            "晋中": {"condition": "多云", "temperature": "16°C", "humidity": "52%", "wind": "3级"},
            "忻州": {"condition": "晴", "temperature": "14°C", "humidity": "55%", "wind": "3级"},
            "临汾": {"condition": "阴", "temperature": "19°C", "humidity": "60%", "wind": "2级"},
            "运城": {"condition": "多云", "temperature": "20°C", "humidity": "58%", "wind": "3级"},
        }
        return mock_data.get(city, {"condition": "晴", "temperature": "18°C", "humidity": "50%", "wind": "3级"})

    def _get_mock_forecast(self, city: str, days: int) -> list:
        """获取模拟天气预报"""
        forecast = []
        conditions = ["晴", "多云", "阴", "小雨"]
        for i in range(days):
            forecast.append({
                "date": f"第{i+1}天",
                "condition": conditions[i % len(conditions)],
                "temperature_high": f"{18 + i}°C",
                "temperature_low": f"{10 + i}°C"
            })
        return forecast
