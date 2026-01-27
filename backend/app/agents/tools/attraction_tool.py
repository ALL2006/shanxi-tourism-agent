"""
景点搜索工具
搜索山西旅游景点，支持按城市、标签筛选和关键词搜索
"""
import logging
from typing import Optional, List
from pydantic import Field
from .base import BaseTool, ToolInput, ToolOutput
import time

logger = logging.getLogger(__name__)


class AttractionToolInput(ToolInput):
    """景点工具输入"""
    city: Optional[str] = Field(None, description="城市名称筛选")
    tags: Optional[List[str]] = Field(None, description="景点标签筛选，如：['5A景区', '文化遗产']")
    limit: int = Field(10, description="返回结果数量", ge=1, le=50)
    search_query: Optional[str] = Field(None, description="关键词搜索")


class AttractionTool(BaseTool):
    """景点搜索工具"""

    name = "attraction_tool"
    description = "搜索山西旅游景点，支持按城市、标签筛选和关键词搜索"
    category = "attraction"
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

    async def execute(self, input_data: AttractionToolInput) -> ToolOutput:
        """执行景点搜索"""
        start_time = time.time()

        try:
            # 从数据服务获取景点
            data_service = self._get_data_service()
            if data_service:
                attractions = await data_service.get_attractions(
                    city=input_data.city,
                    tags=input_data.tags,
                    limit=input_data.limit
                )
            else:
                attractions = self._get_mock_attractions(
                    city=input_data.city,
                    limit=input_data.limit
                )

            # 关键词搜索过滤
            if input_data.search_query:
                attractions = [
                    a for a in attractions
                    if input_data.search_query.lower() in a.get("name", "").lower()
                ]

            return ToolOutput(
                success=True,
                data={
                    "attractions": attractions[:input_data.limit],
                    "count": len(attractions[:input_data.limit])
                },
                execution_time=time.time() - start_time
            )

        except Exception as e:
            self.logger.error(f"景点搜索失败: {e}")
            return ToolOutput(
                success=False,
                error=str(e),
                execution_time=time.time() - start_time
            )

    def _get_mock_attractions(self, city: Optional[str] = None, limit: int = 10) -> list:
        """获取模拟景点数据"""
        mock_attractions = [
            {
                "id": "jinci",
                "name": "晋祠",
                "city": "太原",
                "rating": 5,
                "type": "5A景区",
                "price": 80,
                "description": "中国现存最早的皇家祭祀园林",
                "tags": ["5A景区", "文化遗产", "历史"]
            },
            {
                "id": "yungang_shiku",
                "name": "云冈石窟",
                "city": "大同",
                "rating": 5,
                "type": "5A景区",
                "price": 125,
                "description": "中国四大石窟之一，世界文化遗产",
                "tags": ["5A景区", "文化遗产", "佛教艺术"]
            },
            {
                "id": "pingyao_gucheng",
                "name": "平遥古城",
                "city": "平遥",
                "rating": 5,
                "type": "5A景区",
                "price": 125,
                "description": "世界文化遗产，完整的明清县城风貌",
                "tags": ["5A景区", "古城", "文化遗产"]
            },
            {
                "id": "wutai_mountain",
                "name": "五台山",
                "city": "忻州",
                "rating": 5,
                "type": "5A景区",
                "price": 135,
                "description": "中国四大佛教名山之首",
                "tags": ["5A景区", "佛教", "自然景观"]
            },
            {
                "id": "qiaojiadayuan",
                "name": "乔家大院",
                "city": "晋中",
                "rating": 5,
                "type": "5A景区",
                "price": 115,
                "description": "北方民居建筑明珠",
                "tags": ["5A景区", "民居", "晋商文化"]
            },
            {
                "id": "hukou_pubu",
                "name": "壶口瀑布",
                "city": "临汾",
                "rating": 5,
                "type": "自然景观",
                "price": 100,
                "description": "中国第二大瀑布",
                "tags": ["自然景观", "瀑布"]
            },
            {
                "id": "shanxi_bowuguan",
                "name": "山西博物院",
                "city": "太原",
                "rating": 5,
                "type": "博物馆",
                "price": 0,
                "description": "了解山西历史文化最佳场所",
                "tags": ["博物馆", "文化"]
            },
            {
                "id": "xuanxiao_si",
                "name": "悬空寺",
                "city": "大同",
                "rating": 5,
                "type": "寺庙",
                "price": 125,
                "description": "中国仅存的佛、道、儒三教合一的独特寺庙",
                "tags": ["寺庙", "建筑"]
            }
        ]

        # 城市过滤
        if city:
            mock_attractions = [a for a in mock_attractions if a.get("city") == city]

        return mock_attractions[:limit]
