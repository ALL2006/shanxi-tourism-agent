"""
和风天气API客户端
获取实时天气和天气预报数据
"""
import asyncio
import httpx
import logging
from typing import Optional, Dict, Any
from app.config.settings import settings

logger = logging.getLogger(__name__)


class QWeatherClient:
    """和风天气API客户端"""

    def __init__(self, api_key: str = ""):
        self.api_key = api_key or settings.QWEATHER_API_KEY
        # 使用自定义域名（企业版/全球版）
        self.base_url = "https://ky6apx77g5.re.qweatherapi.com"
        self.timeout = 10.0

    async def get_city_weather(self, location: str) -> Dict[str, Any]:
        """
        获取城市实时天气（包含最高/最低温）

        Args:
            location: 城市ID或经纬度，如 "101010100"(北京) 或 "116.41,39.92"

        Returns:
            天气数据字典，包含最高温、最低温和体感温度
        """
        if not self.api_key:
            logger.warning(f"API key not configured, using mock data for location {location}")
            return self._get_mock_weather(location)

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # 同时获取实时天气和3天预报
                now_url = f"{self.base_url}/v7/weather/now"
                forecast_url = f"{self.base_url}/v7/weather/3d"

                params = {
                    "location": location,
                    "key": self.api_key
                }

                logger.info(f"Fetching weather for location: {location}")

                # 并发请求实时天气和预报
                now_response, forecast_response = await asyncio.gather(
                    client.get(now_url, params=params),
                    client.get(forecast_url, params=params)
                )

                now_response.raise_for_status()
                forecast_response.raise_for_status()

                now_data = now_response.json()
                forecast_data = forecast_response.json()

                if now_data.get("code") == "200" and forecast_data.get("code") == "200":
                    weather = self._parse_weather(now_data["now"], forecast_data.get("daily", []))
                    logger.info(f"Successfully fetched weather for {location}: {weather.get('condition')} {weather.get('temperature')}")
                    return weather
                else:
                    logger.warning(f"QWeather API error for {location}: code={now_data.get('code')}")
                    return self._get_mock_weather(location)

        except Exception as e:
            logger.error(f"Failed to fetch weather from QWeather for location {location}: {e}")
            return self._get_mock_weather(location)

    def _parse_weather(self, now: Dict, daily: list = None) -> Dict[str, Any]:
        """解析天气数据，包含最高/最低温"""
        # 获取今天的最高温和最低温（来自预报数据）
        temp_max = now.get('temp', '20')
        temp_min = now.get('temp', '20')

        if daily and len(daily) > 0:
            today = daily[0]
            temp_max = today.get('tempMax', now.get('temp', '20'))
            temp_min = today.get('tempMin', now.get('temp', '20'))

        return {
            "condition": now.get("text", "晴"),
            "temperature": f"{now.get('temp', '20')}°C",
            "temp_min": f"{temp_min}°C",
            "temp_max": f"{temp_max}°C",
            "feels_like": f"{now.get('feelsLike', now.get('temp', '20'))}°C",
            "humidity": f"{now.get('humidity', '45')}%",
            "wind_dir": now.get("windDir", "东风"),
            "wind_scale": now.get("windScale", "3级"),
            "pressure": f"{now.get('pressure', '1013')} hPa",
            "visibility": f"{now.get('vis', '10')} km",
            "tips": self._get_weather_tips(now.get("text", "晴"))
        }

    def _get_weather_tips(self, condition: str) -> str:
        """根据天气状况给出建议"""
        tips_map = {
            "晴": "天气晴朗，适合户外游览，注意防晒",
            "多云": "天气舒适，适合旅游，建议携带薄外套",
            "阴": "光线柔和，适合拍照，注意添衣保暖",
            "雨": "有降雨，请携带雨具，注意路面湿滑",
            "雪": "有降雪，路面湿滑，注意保暖和防滑",
            "雾": "有雾霾，能见度低，注意行车安全",
            "霾": "空气质量较差，建议佩戴口罩",
            "风": "风力较大，注意高空项目安全",
        }

        for key, tip in tips_map.items():
            if key in condition:
                return tip
        return "适宜游览，注意关注天气变化"

    def _get_mock_weather(self, location: str) -> Dict[str, Any]:
        """模拟天气数据（当API未配置时）"""
        # 根据城市名称返回不同的模拟天气
        mock_weathers = {
            "太原": {"condition": "晴", "temp": "18", "temp_min": "12", "temp_max": "24"},
            "大同": {"condition": "多云", "temp": "15", "temp_min": "10", "temp_max": "20"},
            "晋中": {"condition": "晴", "temp": "19", "temp_min": "13", "temp_max": "25"},
            "忻州": {"condition": "阴", "temp": "16", "temp_min": "11", "temp_max": "21"},
            "运城": {"condition": "晴", "temp": "22", "temp_min": "16", "temp_max": "28"},
            "临汾": {"condition": "多云", "temp": "20", "temp_min": "14", "temp_max": "26"},
            "晋城": {"condition": "晴", "temp": "21", "temp_min": "15", "temp_max": "27"},
            "长治": {"condition": "阴", "temp": "17", "temp_min": "12", "temp_max": "22"},
            "朔州": {"condition": "多云", "temp": "14", "temp_min": "8", "temp_max": "19"},
            "阳泉": {"condition": "晴", "temp": "18", "temp_min": "12", "temp_max": "24"},
            "吕梁": {"condition": "多云", "temp": "17", "temp_min": "11", "temp_max": "23"},
        }

        city_weather = mock_weathers.get(location, {"condition": "晴", "temp": "18", "temp_min": "12", "temp_max": "24"})

        return {
            "condition": city_weather["condition"],
            "temperature": f"{city_weather['temp']}°C",
            "temp_min": f"{city_weather['temp_min']}°C",
            "temp_max": f"{city_weather['temp_max']}°C",
            "feels_like": f"{city_weather['temp']}°C",
            "humidity": "45%",
            "wind_dir": "东南风",
            "wind_scale": "3级",
            "pressure": "1013 hPa",
            "visibility": "10 km",
            "tips": self._get_weather_tips(city_weather["condition"])
        }

    async def get_cities_weather(self, cities: Dict[str, str]) -> Dict[str, Dict[str, Any]]:
        """
        获取多个城市的天气

        Args:
            cities: 城市名称到location ID的映射字典

        Returns:
            各城市天气数据的字典
        """
        result = {}
        for city_name, location_id in cities.items():
            weather = await self.get_city_weather(location_id)
            result[city_name] = weather
        return result


# 山西主要城市的location ID (和风天气API使用)
SHANXI_CITIES = {
    "太原": "101010100",
    "大同": "101100201",
    "晋中": "101100901",
    "忻州": "101100701",
    "运城": "101101001",
    "临汾": "101100501",
    "晋城": "101111001",
    "长治": "101100501",
    "朔州": "101100801",
    "阳泉": "101100301",
    "吕梁": "101101101"
}
