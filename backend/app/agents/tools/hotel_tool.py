"""
酒店预订工具
搜索和预订山西酒店
"""
import logging
from typing import Optional
from datetime import date
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class HotelToolInput(ToolInput):
    """酒店工具输入"""
    city: str = Field(..., description="城市名称")
    check_in: date = Field(..., description="入住日期")
    check_out: date = Field(..., description="退房日期")
    guests: int = Field(2, description="入住人数", ge=1, le=10)
    price_min: Optional[int] = Field(None, description="最低价格")
    price_max: Optional[int] = Field(None, description="最高价格")
    hotel_type: Optional[str] = Field(None, description="酒店类型")


class HotelTool(BaseTool):
    """酒店预订工具"""

    name = "hotel_tool"
    description = "搜索和预订山西酒店，支持按城市、日期、价格筛选"
    category = "hotel"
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

    async def execute(self, input_data: HotelToolInput) -> ToolOutput:
        """执行酒店搜索"""
        start_time = time.time()

        try:
            # 从数据服务获取酒店
            data_service = self._get_data_service()
            if data_service:
                hotels = await data_service.get_hotels(
                    city=input_data.city,
                    check_in=input_data.check_in,
                    check_out=input_data.check_out,
                    guests=input_data.guests,
                    price_min=input_data.price_min,
                    price_max=input_data.price_max,
                    hotel_type=input_data.hotel_type
                )
            else:
                hotels = self._get_mock_hotels(input_data.city)

            return ToolOutput(
                success=True,
                data={
                    "hotels": hotels,
                    "count": len(hotels)
                },
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"酒店搜索失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _get_mock_hotels(self, city: str) -> list:
        """获取模拟酒店数据"""
        mock_hotels = {
            "太原": [
                {"id": "ty_01", "name": "太原湖滨国际大酒店", "rating": 5, "price": 500, "type": "豪华型"},
                {"id": "ty_02", "name": "太原迎泽宾馆", "rating": 4, "price": 350, "type": "舒适型"},
                {"id": "ty_03", "name": "太原并州饭店", "rating": 4, "price": 300, "type": "舒适型"}
            ],
            "大同": [
                {"id": "dt_01", "name": "大同云冈建国宾馆", "rating": 5, "price": 450, "type": "豪华型"},
                {"id": "dt_02", "name": "大同魏都酒店", "rating": 4, "price": 320, "type": "舒适型"}
            ],
            "平遥": [
                {"id": "py_01", "name": "平遥古城客栈", "rating": 4, "price": 280, "type": "民俗客栈"},
                {"id": "py_02", "name": "平遥一得客栈", "rating": 4, "price": 250, "type": "民俗客栈"}
            ],
            "晋中": [
                {"id": "jz_01", "name": "晋中万豪酒店", "rating": 5, "price": 480, "type": "豪华型"},
                {"id": "jz_02", "name": "晋中榆次老城客栈", "rating": 4, "price": 260, "type": "民俗客栈"}
            ],
            "忻州": [
                {"id": "xz_01", "name": "忻州五台山友谊宾馆", "rating": 4, "price": 380, "type": "舒适型"},
                {"id": "xz_02", "name": "忻州顿村温泉酒店", "rating": 4, "price": 320, "type": "舒适型"}
            ]
        }
        return mock_hotels.get(city, [])
