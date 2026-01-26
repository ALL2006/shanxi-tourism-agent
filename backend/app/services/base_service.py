"""
数据服务抽象基类
定义所有数据服务的统一接口
"""
from abc import ABC, abstractmethod
from typing import Optional


class DataServiceBase(ABC):
    """数据服务抽象基类"""

    def __init__(self):
        self.source_type: str = "base"  # 数据源类型标识

    # ========== 游客端接口 ==========

    @abstractmethod
    async def get_attractions(
        self,
        city: Optional[str] = None,
        tags: Optional[list[str]] = None,
        limit: int = 20
    ) -> list:
        """获取景点列表"""
        pass

    @abstractmethod
    async def get_attraction_detail(self, attraction_id: str) -> Optional[dict]:
        """获取景点详情"""
        pass

    @abstractmethod
    async def plan_itinerary(
        self,
        days: int,
        city: str,
        preferences: list[str],
        budget: Optional[int] = None
    ) -> dict:
        """生成行程规划"""
        pass

    @abstractmethod
    async def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        context: Optional[dict] = None
    ) -> dict:
        """智能对话"""
        pass

    @abstractmethod
    async def get_realtime_info(self) -> dict:
        """获取实时信息（天气、客流等）"""
        pass

    # ========== 酒店预订接口 ==========

    @abstractmethod
    async def get_hotels(
        self,
        city: Optional[str] = None,
        check_in: Optional[str] = None,
        check_out: Optional[str] = None,
        guests: int = 2,
        price_min: Optional[int] = None,
        price_max: Optional[int] = None,
        hotel_type: Optional[str] = None,
        limit: int = 20
    ) -> list:
        """获取酒店列表"""
        pass

    @abstractmethod
    async def get_hotel_detail(self, hotel_id: str) -> Optional[dict]:
        """获取酒店详情"""
        pass

    @abstractmethod
    async def check_hotel_availability(
        self,
        hotel_id: str,
        check_in: str,
        check_out: str,
        guests: int = 2
    ) -> dict:
        """检查酒店可用性"""
        pass

    @abstractmethod
    async def book_hotel(
        self,
        hotel_id: str,
        check_in: str,
        check_out: str,
        guest_name: str,
        guest_phone: str,
        room_type: str,
        guests: int = 2,
        special_requests: Optional[str] = None
    ) -> dict:
        """预订酒店"""
        pass

    # ========== 企业端接口 ==========

    @abstractmethod
    async def get_dashboard_stats(
        self,
        time_range: str = "7d"
    ) -> dict:
        """获取仪表板统计数据"""
        pass

    @abstractmethod
    async def get_customer_analytics(
        self,
        dimension: str = "all"
    ) -> dict:
        """获取客户分析数据"""
        pass

    @abstractmethod
    async def get_marketing_analysis(self) -> dict:
        """获取营销分析"""
        pass

    @abstractmethod
    async def get_operations_report(
        self,
        days: int = 7,
        format_type: str = "summary"
    ) -> dict:
        """获取运营报告"""
        pass

    @abstractmethod
    async def get_enterprise_alerts(self) -> list:
        """获取企业预警信息"""
        pass

    # ========== 政府端接口 ==========

    @abstractmethod
    async def get_government_dashboard(
        self,
        region: str = "all"
    ) -> dict:
        """获取政府决策指挥舱数据"""
        pass

    @abstractmethod
    async def get_heatmap_data(
        self,
        level: str = "city",
        date: str = "today"
    ) -> dict:
        """获取热力图数据"""
        pass

    @abstractmethod
    async def get_forecasts(
        self,
        days: int = 7,
        region: str = "all"
    ) -> dict:
        """获取客流预测"""
        pass

    @abstractmethod
    async def get_regional_analysis(self) -> dict:
        """获取区域分析"""
        pass

    @abstractmethod
    async def get_government_alerts(self) -> list:
        """获取政府预警信息"""
        pass

    @abstractmethod
    async def get_decision_report(
        self,
        report_type: str = "daily",
        date: Optional[str] = None
    ) -> dict:
        """获取决策报告"""
        pass
