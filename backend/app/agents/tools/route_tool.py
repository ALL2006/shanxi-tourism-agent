"""
行程规划工具
根据用户需求生成山西旅游行程规划
"""
import logging
from typing import List, Optional
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class RouteToolInput(ToolInput):
    """行程规划工具输入"""
    days: int = Field(..., description="游玩天数", ge=1, le=14)
    city: str = Field(..., description="出发城市")
    preferences: List[str] = Field(..., description="兴趣偏好列表，如：['文化', '美食', '自然景观']")
    budget: Optional[int] = Field(None, description="预算金额（元）")


class RouteTool(BaseTool):
    """行程规划工具"""

    name = "route_tool"
    description = "根据用户需求生成山西旅游行程规划，包含每日景点、餐饮、住宿建议"
    category = "route"
    version = "1.0.0"

    def __init__(self):
        super().__init__()
        self._data_service = None  # 延迟初始化，避免循环依赖

    def _get_data_service(self):
        """延迟获取数据服务"""
        if self._data_service is None:
            try:
                from app.services.factory import get_data_service
                # 使用mock数据源避免循环依赖
                self._data_service = get_data_service("mock")
                self.logger.info("数据服务初始化成功（使用mock）")
            except ImportError:
                self.logger.warning("数据服务不可用")
        return self._data_service

    async def execute(self, input_data: RouteToolInput) -> ToolOutput:
        """执行行程规划"""
        start_time = time.time()

        try:
            # 从数据服务获取行程
            data_service = self._get_data_service()
            if data_service:
                itinerary = await data_service.plan_itinerary(
                    days=input_data.days,
                    city=input_data.city,
                    preferences=input_data.preferences,
                    budget=input_data.budget
                )
            else:
                itinerary = self._get_mock_itinerary(
                    days=input_data.days,
                    city=input_data.city,
                    preferences=input_data.preferences
                )

            return ToolOutput(
                success=True,
                data=itinerary,
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"行程规划失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _get_mock_itinerary(self, days: int, city: str, preferences: list) -> dict:
        """获取模拟行程数据"""
        itinerary = {
            "days": days,
            "overview": f"从{city}出发的{days}天山西文化之旅",
            "itinerary": []
        }

        # 模拟每日行程
        city_attractions = {
            "太原": ["晋祠", "山西博物院"],
            "大同": ["云冈石窟", "悬空寺"],
            "平遥": ["平遥古城", "日升昌票号"],
            "晋中": ["乔家大院", "王家大院"],
            "忻州": ["五台山", "佛光寺"]
        }

        for day in range(1, days + 1):
            day_city = city if day == 1 else ["太原", "大同", "平遥", "晋中"][day % 4]
            attractions = city_attractions.get(day_city, ["景点1", "景点2"])

            daily_plan = {
                "day": day,
                "city": day_city,
                "route": f"{city}→{day_city}" if day > 1 else f"{day_city}市区游览",
                "morning": {
                    "attraction": attractions[0] if len(attractions) > 0 else "景点",
                    "description": "著名景点",
                    "duration": "2-3小时",
                    "tips": "建议早出发"
                },
                "lunch": {
                    "restaurant": f"{day_city}特色餐厅",
                    "specialty": "刀削面" if day_city == "太原" else "当地特色菜"
                },
                "afternoon": {
                    "attraction": attractions[1] if len(attractions) > 1 else "景点2",
                    "description": "继续游览",
                    "duration": "2小时",
                    "tips": "注意休息"
                },
                "dinner": {
                    "restaurant": f"{day_city}市区餐厅",
                    "specialty": "山西菜"
                },
                "accommodation": {
                    "area": f"{day_city}市区",
                    "type": "舒适型酒店",
                    "price_range": "200-400元/晚"
                }
            }
            itinerary["itinerary"].append(daily_plan)

        # 添加提示
        itinerary["tips"] = [
            "建议提前预订门票",
            "山西气候干燥，注意补水",
            "春秋季注意保暖"
        ]

        return itinerary
