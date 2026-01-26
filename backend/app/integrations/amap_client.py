"""
高德地图API客户端

提供交通态势和路径规划功能
注意：高德地图交通态势API已对新用户关闭（2020年12月31日下线）
需要商务咨询获取访问权限
本实现包含完整的Mock数据降级机制
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
from app.config.settings import settings

logger = logging.getLogger(__name__)


# 山西11个城市坐标
SHANXI_CITIES_LOCATION = {
    "太原": {"longitude": 112.548879, "latitude": 37.870590, "adcode": "140100"},
    "大同": {"longitude": 113.295079, "latitude": 40.090315, "adcode": "140200"},
    "阳泉": {"longitude": 113.583285, "latitude": 37.861188, "adcode": "140300"},
    "长治": {"longitude": 113.116255, "latitude": 36.195433, "adcode": "140400"},
    "晋城": {"longitude": 112.851296, "latitude": 35.497173, "adcode": "140500"},
    "朔州": {"longitude": 112.432890, "latitude": 39.331831, "adcode": "140600"},
    "晋中": {"longitude": 112.752684, "latitude": 37.687168, "adcode": "140700"},
    "运城": {"longitude": 111.007039, "latitude": 35.026451, "adcode": "140800"},
    "忻州": {"longitude": 112.734173, "latitude": 38.416669, "adcode": "140900"},
    "临汾": {"longitude": 111.518976, "latitude": 36.088037, "adcode": "141000"},
    "吕梁": {"longitude": 111.143157, "latitude": 37.517639, "adcode": "141100"}
}

# 山西主要景点坐标
SHANXI_ATTRACTIONS_LOCATION = {
    "平遥古城": {"longitude": 112.185544, "latitude": 37.198946},
    "乔家大院": {"longitude": 112.395790, "latitude": 37.376870},
    "五台山": {"longitude": 113.556454, "latitude": 39.027527},
    "云冈石窟": {"longitude": 113.120346, "latitude": 40.076830},
    "壶口瀑布": {"longitude": 110.439168, "latitude": 36.098697},
    "皇城相府": {"longitude": 112.350689, "latitude": 35.298765},
    "雁门关": {"longitude": 112.828690, "latitude": 39.046780}
}


class AmapClient:
    """
    高德地图API客户端

    提供以下功能：
    - 圆形区域交通态势查询
    - 矩形区域交通态势查询
    - 指定道路交通态势查询
    - 驾车路径规划
    - 景点间路径规划
    - 城市交通概览
    """

    # 交通状态码映射
    TRAFFIC_STATUS_MAP = {
        0: "畅通",
        1: "缓行",
        2: "拥堵",
        3: "严重拥堵"
    }

    # 道路等级映射
    ROAD_GRADE_MAP = {
        0: "高速",
        1: "城市快速路",
        2: "主干道",
        3: "次干道",
        4: "支路"
    }

    def __init__(self):
        self.api_key = getattr(settings, 'AMAP_API_KEY', None)
        self.api_url = getattr(settings, 'AMAP_API_URL', 'https://restapi.amap.com')
        self.timeout = 10.0
        self.use_mock = not self.api_key  # 无API Key时使用Mock数据

    async def get_circle_traffic_status(
        self,
        center: Tuple[float, float],
        radius: int = 1000
    ) -> Dict[str, Any]:
        """
        查询圆形区域交通态势

        Args:
            center: 中心点坐标 (经度, 纬度)
            radius: 半径(米)，默认1000米

        Returns:
            交通态势数据
        """
        if self.use_mock:
            return self._mock_circle_traffic_status(center, radius)

        try:
            # 调用高德API（已对新用户关闭）
            # 这里保留API调用结构供参考
            url = f"{self.api_url}/v3/traffic/status/circle"
            params = {
                "key": self.api_key,
                "location": f"{center[0]},{center[1]}",
                "radius": radius
            }
            # API已下线，使用Mock数据
            return self._mock_circle_traffic_status(center, radius)

        except Exception as e:
            logger.warning(f"Failed to get circle traffic status: {e}")
            return self._mock_circle_traffic_status(center, radius)

    async def get_rectangle_traffic_status(
        self,
        bounds: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        查询矩形区域交通态势

        Args:
            bounds: 边界坐标 {minLon, minLat, maxLon, maxLat}

        Returns:
            交通态势数据
        """
        if self.use_mock:
            return self._mock_rectangle_traffic_status(bounds)

        try:
            url = f"{self.api_url}/v3/traffic/status/rectangle"
            params = {
                "key": self.api_key,
                "location": f"{bounds['minLon']},{bounds['minLat']},{bounds['maxLon']},{bounds['maxLat']}"
            }
            # API已下线，使用Mock数据
            return self._mock_rectangle_traffic_status(bounds)

        except Exception as e:
            logger.warning(f"Failed to get rectangle traffic status: {e}")
            return self._mock_rectangle_traffic_status(bounds)

    async def get_road_traffic_status(
        self,
        adcode: str,
        road_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        查询指定道路交通态势

        Args:
            adcode: 城市adcode
            road_name: 道路名称（可选）

        Returns:
            交通态势数据
        """
        if self.use_mock:
            return self._mock_road_traffic_status(adcode)

        try:
            url = f"{self.api_url}/v3/traffic/status/road"
            params = {
                "key": self.api_key,
                "adcode": adcode,
                "name": road_name or ""
            }
            # API已下线，使用Mock数据
            return self._mock_road_traffic_status(adcode)

        except Exception as e:
            logger.warning(f"Failed to get road traffic status: {e}")
            return self._mock_road_traffic_status(adcode)

    async def get_driving_route(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        strategy: int = 0
    ) -> Dict[str, Any]:
        """
        驾车路径规划

        Args:
            origin: 起点坐标 (经度, 纬度)
            destination: 终点坐标 (经度, 纬度)
            strategy: 路径规划策略
                0: 速度优先
                1: 费用优先
                2: 距离优先
                3: 不走高速

        Returns:
            路径规划结果
        """
        if self.use_mock:
            return self._mock_driving_route(origin, destination, strategy)

        try:
            import httpx
            url = f"{self.api_url}/v3/direction/driving"
            params = {
                "key": self.api_key,
                "origin": f"{origin[0]},{origin[1]}",
                "destination": f"{destination[0]},{destination[1]}",
                "strategy": strategy,
                "extensions": "all"  # 返回详细信息
            }

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                data = response.json()

                if data.get("status") == "1" and data.get("route"):
                    return self._parse_driving_route(data["route"])
                else:
                    # API调用失败，使用Mock数据
                    return self._mock_driving_route(origin, destination, strategy)

        except Exception as e:
            logger.warning(f"Failed to get driving route: {e}")
            return self._mock_driving_route(origin, destination, strategy)

    async def get_attractions_route(
        self,
        from_attraction: str,
        to_attraction: str
    ) -> Dict[str, Any]:
        """
        景点间路径规划

        Args:
            from_attraction: 出发景点名称
            to_attraction: 目的地景点名称

        Returns:
            路径规划结果
        """
        from_loc = SHANXI_ATTRACTIONS_LOCATION.get(from_attraction)
        to_loc = SHANXI_ATTRACTIONS_LOCATION.get(to_attraction)

        if not from_loc or not to_loc:
            return {
                "error": "景点不存在",
                "available_attractions": list(SHANXI_ATTRACTIONS_LOCATION.keys())
            }

        return await self.get_driving_route(
            (from_loc["longitude"], from_loc["latitude"]),
            (to_loc["longitude"], to_loc["latitude"])
        )

    async def get_cities_traffic_overview(
        self,
        cities: Optional[List[str]] = None
    ) -> Dict[str, Dict[str, Any]]:
        """
        获取山西城市交通概览

        Args:
            cities: 城市列表（默认所有山西城市）

        Returns:
            城市交通概览数据
        """
        if cities is None:
            cities = list(SHANXI_CITIES_LOCATION.keys())

        result = {}
        for city in cities:
            city_info = SHANXI_CITIES_LOCATION.get(city)
            if city_info:
                traffic_data = await self.get_circle_traffic_status(
                    (city_info["longitude"], city_info["latitude"]),
                    radius=3000  # 3公里范围
                )
                result[city] = traffic_data

        return result

    # ========== Mock数据生成方法 ==========

    def _mock_circle_traffic_status(
        self,
        center: Tuple[float, float],
        radius: int
    ) -> Dict[str, Any]:
        """生成圆形区域Mock交通数据"""
        import random

        # 随机生成交通状态
        status = random.choices([0, 1, 2, 3], weights=[0.6, 0.25, 0.12, 0.03])[0]

        # 生成道路列表
        road_count = random.randint(3, 8)
        roads = []
        for i in range(road_count):
            road_status = random.choices([0, 1, 2, 3], weights=[0.5, 0.3, 0.15, 0.05])[0]
            roads.append({
                "name": f"道路{i + 1}",
                "status": road_status,
                "speed": random.randint(20, 80),
                "direction": random.choice(["东向西", "西向东", "南向北", "北向南"])
            })

        return {
            "status": status,
            "status_text": self.TRAFFIC_STATUS_MAP[status],
            "description": f"以中心点为中心{radius}米范围内交通状况",
            "expedite_percent": random.randint(50, 80),
            "congested_percent": random.randint(10, 30),
            "blocked_percent": random.randint(0, 10),
            "roads": roads
        }

    def _mock_rectangle_traffic_status(
        self,
        bounds: Dict[str, float]
    ) -> Dict[str, Any]:
        """生成矩形区域Mock交通数据"""
        import random

        status = random.choices([0, 1, 2, 3], weights=[0.5, 0.3, 0.15, 0.05])[0]

        return {
            "status": status,
            "status_text": self.TRAFFIC_STATUS_MAP[status],
            "description": f"矩形区域交通状况",
            "bounds": bounds,
            "expedite_percent": random.randint(45, 75),
            "congested_percent": random.randint(15, 35),
            "blocked_percent": random.randint(2, 12)
        }

    def _mock_road_traffic_status(
        self,
        adcode: str
    ) -> Dict[str, Any]:
        """生成道路Mock交通数据"""
        import random

        status = random.choices([0, 1, 2, 3], weights=[0.55, 0.28, 0.14, 0.03])[0]

        return {
            "adcode": adcode,
            "status": status,
            "status_text": self.TRAFFIC_STATUS_MAP[status],
            "description": f"城市{adcode}道路交通状况",
            "expedite_percent": random.randint(48, 78),
            "congested_percent": random.randint(12, 32),
            "blocked_percent": random.randint(1, 11)
        }

    def _mock_driving_route(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        strategy: int
    ) -> Dict[str, Any]:
        """生成Mock路径规划数据"""
        import random
        import math

        # 计算直线距离（粗略）
        lon_diff = abs(destination[0] - origin[0])
        lat_diff = abs(destination[1] - origin[1])
        distance_km = math.sqrt(lon_diff ** 2 + lat_diff ** 2) * 111  # 转换为公里

        # 实际路程约为直线距离的1.2-1.5倍
        actual_distance = round(distance_km * random.uniform(1.2, 1.5), 1)

        # 根据距离和路况估算时间
        base_speed = 60  # km/h
        traffic_factor = random.uniform(0.8, 1.3)
        duration_minutes = round((actual_distance / base_speed) * traffic_factor * 60)

        # 计算过路费
        tolls = round(actual_distance * 0.5) if actual_distance > 50 else 0

        # 红绿灯数量
        traffic_lights = random.randint(3, 15)

        # 交通状况分布
        smooth = random.randint(40, 70)
        slow = random.randint(15, 35)
        congested = random.randint(5, 20)
        total = smooth + slow + congested

        return {
            "distance_km": actual_distance,
            "duration_minutes": duration_minutes,
            "duration_text": f"{duration_minutes // 60}小时{duration_minutes % 60}分钟" if duration_minutes >= 60 else f"{duration_minutes}分钟",
            "tolls": tolls,
            "traffic_lights": traffic_lights,
            "strategy": strategy,
            "strategy_text": ["速度优先", "费用优先", "距离优先", "不走高速"][strategy],
            "traffic_condition": {
                "smooth_percent": round(smooth / total * 100, 1),
                "slow_percent": round(slow / total * 100, 1),
                "congested_percent": round(congested / total * 100, 1)
            },
            "polyline": f"{origin[0]},{origin[1]};{destination[0]},{destination[1]}"  # 简化的路径点
        }

    def _parse_driving_route(self, route_data: Dict) -> Dict[str, Any]:
        """解析高德API路径规划响应"""
        try:
            path = route_data["paths"][0]

            # 距离（米转公里）
            distance_km = round(int(path.get("distance", 0)) / 1000, 1)

            # 时间（秒转分钟）
            duration_minutes = round(int(path.get("duration", 0)) / 60)

            # 过路费
            tolls = int(path.get("tolls", 0))

            # 红绿灯数量
            traffic_lights = int(path.get("traffic_lights", 0))

            # 交通状况
            traffic_condition = self._parse_traffic_condition(path)

            return {
                "distance_km": distance_km,
                "duration_minutes": duration_minutes,
                "duration_text": f"{duration_minutes // 60}小时{duration_minutes % 60}分钟" if duration_minutes >= 60 else f"{duration_minutes}分钟",
                "tolls": tolls,
                "traffic_lights": traffic_lights,
                "strategy": 0,
                "strategy_text": "速度优先",
                "traffic_condition": traffic_condition,
                "polyline": path.get("polyline", "")
            }

        except (KeyError, IndexError, ValueError) as e:
            logger.warning(f"Failed to parse driving route: {e}")
            # 返回Mock数据
            return self._mock_driving_route((0, 0), (0, 0), 0)

    def _parse_traffic_condition(self, path: Dict) -> Dict[str, float]:
        """解析交通状况"""
        try:
            steps = path.get("steps", [])
            smooth = slow = congested = 0
            total = len(steps)

            for step in steps:
                # 根据路段状态统计
                status = int(step.get("traffic_code", 0))
                if status == 1:
                    smooth += 1
                elif status == 2:
                    slow += 1
                elif status == 3:
                    congested += 1
                else:
                    smooth += 1  # 默认畅通

            if total > 0:
                return {
                    "smooth_percent": round(smooth / total * 100, 1),
                    "slow_percent": round(slow / total * 100, 1),
                    "congested_percent": round(congested / total * 100, 1)
                }
        except Exception as e:
            logger.warning(f"Failed to parse traffic condition: {e}")

        # 返回默认值
        return {
            "smooth_percent": 60.0,
            "slow_percent": 25.0,
            "congested_percent": 15.0
        }


# 创建客户端实例
def create_amap_client() -> AmapClient:
    """创建高德地图客户端"""
    return AmapClient()
