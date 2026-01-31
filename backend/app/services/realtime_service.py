"""
实时数据推送服务

用于通过WebSocket向前端推送实时更新数据
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, AsyncGenerator, Optional
from collections import deque

from app.config.settings import settings


class RealtimeService:
    """实时数据推送服务"""

    def __init__(self):
        self.update_interval = settings.WEBSOCKET_UPDATE_INTERVAL
        self.history_size = settings.REALTIME_DATA_HISTORY_SIZE
        self.data_history: deque = deque(maxlen=self.history_size)

    async def stream_dashboard_data(self) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式推送仪表板数据

        Yields:
            Dict[str, Any]: 包含实时仪表板数据的字典
        """
        try:
            while True:
                # 生成实时数据
                data = await self._generate_dashboard_data()

                # 保存到历史记录
                self.data_history.append(data)

                yield data

                # 等待指定间隔
                await asyncio.sleep(self.update_interval)
        except Exception as e:
            print(f"Error in stream_dashboard_data: {e}")
            raise

    async def _generate_dashboard_data(self) -> Dict[str, Any]:
        """
        生成仪表板数据

        Returns:
            Dict[str, Any]: 仪表板数据
        """
        from app.services.prediction_service import get_prediction_service

        prediction_service = get_prediction_service()

        # 获取最新预测数据
        traffic_prediction = await prediction_service.predict_traffic(city=None, days=1)

        # 提取预测值
        predicted_visitors = 0
        if traffic_prediction and "predictions" in traffic_prediction:
            predictions = traffic_prediction["predictions"]
            if predictions and len(predictions) > 0:
                predicted_visitors = predictions[0].get("predicted", 0)

        # 生成实时数据 (使用驼峰命名以匹配前端)
        data = {
            "timestamp": datetime.now().isoformat(),
            "totalVisitors": int(predicted_visitors * (0.9 + (datetime.now().second % 10) / 100)),
            "predictedVisitors": int(predicted_visitors),
            "revenue": int(predicted_visitors * 150),  # 假设每人消费150元
            "alerts": await self._get_active_alerts(),
            "heatmapData": await self._get_heatmap_snapshot(),
            "cityData": await self._get_city_data_snapshot(),
        }

        return data

    async def _get_active_alerts(self) -> list:
        """
        获取当前激活的预警信息

        Returns:
            list: 预警列表
        """
        # 模拟预警数据
        alerts = []

        # 根据时间生成不同的预警
        current_hour = datetime.now().hour

        if 6 <= current_hour <= 9:
            alerts.append({
                "id": "alert_001",
                "severity": "info",
                "category": "客流",
                "title": "早高峰客流预警",
                "message": "预计未来1小时客流将大幅增加，请做好接待准备",
                "affectedCities": ["太原", "大同"],
            })

        if 12 <= current_hour <= 14:
            alerts.append({
                "id": "alert_002",
                "severity": "warning",
                "category": "景区",
                "title": "景区容量预警",
                "message": "部分热门景区接近最大承载量，建议引导游客分流",
                "affectedCities": ["平遥", "五台山"],
            })

        if current_hour >= 18:
            alerts.append({
                "id": "alert_003",
                "severity": "info",
                "category": "天气",
                "title": "夜间天气提醒",
                "message": "夜间气温下降，请注意防寒保暖",
                "affectedCities": ["全省"],
            })

        return alerts

    async def _get_heatmap_snapshot(self) -> list:
        """
        获取热力图数据快照

        Returns:
            list: 热力图数据点列表
        """
        # 山西主要城市的经纬度和模拟热力值
        cities = [
            {"name": "太原", "lon": 112.55, "lat": 37.87, "value": 5800},
            {"name": "大同", "lon": 113.30, "lat": 40.09, "value": 3200},
            {"name": "阳泉", "lon": 113.58, "lat": 37.86, "value": 1800},
            {"name": "长治", "lon": 113.12, "lat": 36.20, "value": 2500},
            {"name": "晋城", "lon": 112.85, "lat": 35.50, "value": 2200},
            {"name": "朔州", "lon": 112.43, "lat": 39.33, "value": 1500},
            {"name": "晋中", "lon": 112.75, "lat": 37.68, "value": 2800},
            {"name": "运城", "lon": 111.01, "lat": 35.03, "value": 3500},
            {"name": "忻州", "lon": 112.73, "lat": 38.42, "value": 2100},
            {"name": "临汾", "lon": 111.52, "lat": 36.09, "value": 2900},
            {"name": "吕梁", "lon": 111.14, "lat": 37.52, "value": 2000},
        ]

        # 转换为3D坐标
        heatmap_data = []
        for city in cities:
            # 简单的经纬度到3D坐标转换
            x = (city["lon"] - 112.5) * 10
            z = (city["lat"] - 37.5) * -10
            y = 0

            # 添加实时波动
            import random
            value = city["value"] * (0.9 + random.random() * 0.2)

            heatmap_data.append({
                "position": {"x": x, "y": y, "z": z},
                "value": int(value),
                "name": city["name"],
            })

        return heatmap_data

    async def _get_city_data_snapshot(self) -> list:
        """
        获取城市数据快照

        Returns:
            list: 城市数据列表
        """
        cities = [
            {"name": "太原", "lon": 112.55, "lat": 37.87, "visitors": 5800},
            {"name": "大同", "lon": 113.30, "lat": 40.09, "visitors": 3200},
            {"name": "阳泉", "lon": 113.58, "lat": 37.86, "visitors": 1800},
            {"name": "长治", "lon": 113.12, "lat": 36.20, "visitors": 2500},
            {"name": "晋城", "lon": 112.85, "lat": 35.50, "visitors": 2200},
            {"name": "朔州", "lon": 112.43, "lat": 39.33, "visitors": 1500},
            {"name": "晋中", "lon": 112.75, "lat": 37.68, "visitors": 2800},
            {"name": "运城", "lon": 111.01, "lat": 35.03, "visitors": 3500},
            {"name": "忻州", "lon": 112.73, "lat": 38.42, "visitors": 2100},
            {"name": "临汾", "lon": 111.52, "lat": 36.09, "visitors": 2900},
            {"name": "吕梁", "lon": 111.14, "lat": 37.52, "visitors": 2000},
        ]

        # 转换为3D坐标
        city_data = []
        import random

        for city in cities:
            x = (city["lon"] - 112.5) * 10
            z = (city["lat"] - 37.5) * -10
            y = 0

            # 添加实时波动
            visitors = int(city["visitors"] * (0.95 + random.random() * 0.1))

            city_data.append({
                "name": city["name"],
                "lon": city["lon"],
                "lat": city["lat"],
                "position": {"x": x, "y": y, "z": z},
                "visitors": visitors,
                "color": self._get_city_color(visitors),
            })

        return city_data

    def _get_city_color(self, visitors: int) -> str:
        """根据客流量获取颜色"""
        if visitors >= 5000:
            return "#d94e5d"
        elif visitors >= 3000:
            return "#eac736"
        else:
            return "#50a3ba"

    def get_history(self, limit: Optional[int] = None) -> list:
        """
        获取历史数据

        Args:
            limit: 返回数据条数限制

        Returns:
            list: 历史数据列表
        """
        if limit:
            return list(self.data_history)[-limit:]
        return list(self.data_history)


# 全局服务实例
_realtime_service: Optional[RealtimeService] = None


def get_realtime_service() -> RealtimeService:
    """获取实时数据服务单例"""
    global _realtime_service
    if _realtime_service is None:
        _realtime_service = RealtimeService()
    return _realtime_service
