"""
天气预警服务

提供多级预警系统和旅游建议
"""
import logging
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel
from app.config.settings import settings

logger = logging.getLogger(__name__)


class AlertSeverity(str, Enum):
    """预警严重程度"""
    INFO = "info"           # 信息提示
    WARNING = "warning"     # 警告
    SEVERE = "severe"       # 严重
    CRITICAL = "critical"   # 紧急


class AlertCategory(str, Enum):
    """预警类别"""
    WEATHER_SEVERE = "weather_severe"           # 恶劣天气
    TEMPERATURE_EXTREME = "temperature_extreme" # 温度极端
    WIND_CONDITION = "wind_condition"           # 风力状况
    ROAD_CONDITION = "road_condition"           # 道路状况
    TOURISM_SPECIFIC = "tourism_specific"       # 旅游特定
    AIR_QUALITY = "air_quality"                 # 空气质量
    WEATHER_CONDITION = "weather_condition"     # 一般天气


class WeatherAlert(BaseModel):
    """天气预警模型"""
    id: str
    severity: AlertSeverity
    category: AlertCategory
    title: str
    message: str
    affected_cities: List[str]
    tourism_impact: str           # 对旅游的影响
    actionable_advice: List[str]  # 可执行建议
    valid_from: datetime
    valid_until: Optional[datetime]
    source: str
    metadata: Dict[str, Any]


from pydantic import BaseModel


# 预警阈值配置
class AlertThresholds:
    """预警阈值配置"""

    # 温度阈值
    EXTREME_HEAT = 35.0    # 高温预警
    HEAT_WAVE = 38.0       # 热浪预警
    EXTREME_COLD = -10.0   # 低温预警
    COLD_WAVE = -15.0      # 寒潮预警

    # 风力阈值
    STRONG_WIND = 7        # 强风
    GALE = 9               # 烈风

    # 能见度阈值
    FOG = 1000             # 雾
    HEAVY_FOG = 500        # 浓雾

    # AQI阈值
    UNHEALTHY = 150        # 不健康
    VERY_UNHEALTHY = 200   # 非常不健康
    HAZARDOUS = 300        # 危险


# 山西景点地理特征
SCENIC_AREA_FEATURES = {
    "五台山": {"type": "mountain", "elevation": "high", "wind_sensitive": True},
    "北岳恒山": {"type": "mountain", "elevation": "high", "wind_sensitive": True},
    "太行山大峡谷": {"type": "canyon", "elevation": "medium", "wind_sensitive": True},
    "壶口瀑布": {"type": "waterfall", "elevation": "low", "slippery_risk": True},
    "云冈石窟": {"type": "cave", "elevation": "low", "wind_sensitive": False},
    "平遥古城": {"type": "ancient_town", "elevation": "low", "wind_sensitive": False},
    "乔家大院": {"type": "architecture", "elevation": "low", "wind_sensitive": False},
}


class WeatherAlertService:
    """
    天气预警服务

    检测各类天气状况，生成旅游预警和建议
    """

    def __init__(self):
        self.thresholds = AlertThresholds()

    async def generate_alerts(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        生成天气预警

        Args:
            cities_weather: 城市天气数据

        Returns:
            预警列表（按严重程度排序）
        """
        alerts = []

        # 执行各类检测
        alerts.extend(await self._detect_severe_weather(cities_weather))
        alerts.extend(await self._detect_temperature_extremes(cities_weather))
        alerts.extend(await self._detect_wind_conditions(cities_weather))
        alerts.extend(await self._detect_road_conditions(cities_weather))
        alerts.extend(await self._detect_tourism_specific(cities_weather))
        alerts.extend(await self._detect_air_quality_issues(cities_weather))
        alerts.extend(await self._detect_weather_conditions(cities_weather))

        # 去重
        unique_alerts = self._deduplicate_alerts(alerts)

        # 按严重程度排序
        sorted_alerts = sorted(
            unique_alerts,
            key=lambda x: self._severity_rank(x.severity),
            reverse=True
        )

        # 限制返回数量
        return sorted_alerts[:10]

    def _severity_rank(self, severity: AlertSeverity) -> int:
        """返回严重程度排序值"""
        ranks = {
            AlertSeverity.CRITICAL: 4,
            AlertSeverity.SEVERE: 3,
            AlertSeverity.WARNING: 2,
            AlertSeverity.INFO: 1,
        }
        return ranks.get(severity, 0)

    def _deduplicate_alerts(self, alerts: List[WeatherAlert]) -> List[WeatherAlert]:
        """去重预警"""
        seen = set()
        unique = []

        for alert in alerts:
            # 使用类别+受影响城市作为唯一标识
            key = (alert.category, tuple(sorted(alert.affected_cities)))
            if key not in seen:
                seen.add(key)
                unique.append(alert)

        return unique

    async def _detect_severe_weather(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测恶劣天气（暴雨、暴雪、雷暴）
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")
            severity = weather.get("severity", "")

            # 暴雨检测
            if "暴雨" in condition or "大暴雨" in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.CRITICAL if "大暴雨" in condition else AlertSeverity.SEVERE,
                    category=AlertCategory.WEATHER_SEVERE,
                    title=f"{city}暴雨预警",
                    message=f"{city}出现{condition}，请避免户外活动",
                    affected_cities=[city],
                    tourism_impact="严重影响户外游览，山区景点可能关闭，道路可能中断",
                    actionable_advice=[
                        "避免前往山区、河谷等危险区域",
                        "关注景区关闭通知，提前调整行程",
                        "如已在景区，立即转移到安全地带",
                        "避免涉水行走，远离河道",
                        "备好雨具和保暖衣物"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"weather_condition": condition}
                ))

            # 暴雪检测
            elif "暴雪" in condition or "大雪" in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.CRITICAL if "暴雪" in condition else AlertSeverity.SEVERE,
                    category=AlertCategory.WEATHER_SEVERE,
                    title=f"{city}暴雪预警",
                    message=f"{city}出现{condition}，请注意防寒保暖",
                    affected_cities=[city],
                    tourism_impact="道路可能结冰封闭，景区可能暂停开放",
                    actionable_advice=[
                        "非必要不前往山区景区",
                        "准备防滑链、保暖装备",
                        "关注道路封闭信息",
                        "避免自驾出行",
                        "如遇道路封闭，耐心等待或改道"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"weather_condition": condition}
                ))

            # 雷暴检测
            elif "雷暴" in condition or ("雷" in condition and "雨" in condition):
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.WEATHER_SEVERE,
                    title=f"{city}雷暴预警",
                    message=f"{city}出现雷暴天气，注意防雷安全",
                    affected_cities=[city],
                    tourism_impact="户外活动危险，空旷区域、高地风险较高",
                    actionable_advice=[
                        "避免户外活动，留在室内",
                        "远离高地、孤立树木、金属物体",
                        "不要在空旷区域使用手机",
                        "景区景点可能暂停开放",
                        "等待雷暴结束后再继续行程"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"weather_condition": condition}
                ))

        return alerts

    async def _detect_temperature_extremes(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测温度极端（热浪、寒潮）
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            temp_str = weather.get("temperature", "20°C")
            try:
                temp = float(temp_str.replace("°C", ""))
            except (ValueError, AttributeError):
                continue

            # 高温检测
            if temp >= self.thresholds.HEAT_WAVE:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.TEMPERATURE_EXTREME,
                    title=f"{city}热浪预警",
                    message=f"{city}气温达到{temp}°C，注意防暑降温",
                    affected_cities=[city],
                    tourism_impact="高温天气容易中暑，长时间户外活动危险",
                    actionable_advice=[
                        "避免在11:00-16:00高温时段户外游览",
                        "多喝水，准备防暑药品",
                        "选择室内景点或有遮荫的路线",
                        "穿浅色、透气的衣物",
                        "关注自己和同伴的中暑症状"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"temperature": temp}
                ))
            elif temp >= self.thresholds.EXTREME_HEAT:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.TEMPERATURE_EXTREME,
                    title=f"{city}高温预警",
                    message=f"{city}气温{temp}°C，注意防暑",
                    affected_cities=[city],
                    tourism_impact="高温天气，注意防暑降温",
                    actionable_advice=[
                        "适当减少户外活动时间",
                        "多补充水分",
                        "准备防晒用品"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"temperature": temp}
                ))

            # 低温检测
            elif temp <= self.thresholds.COLD_WAVE:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.TEMPERATURE_EXTREME,
                    title=f"{city}寒潮预警",
                    message=f"{city}气温{temp}°C，注意防寒保暖",
                    affected_cities=[city],
                    tourism_impact="严寒天气，山区和室外景点游览体验较差",
                    actionable_advice=[
                        "穿着保暖的冬季装备",
                        "准备暖宝宝等保暖用品",
                        "避免长时间户外停留",
                        "关注道路结冰情况",
                        "山区景区可能关闭"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"temperature": temp}
                ))
            elif temp <= self.thresholds.EXTREME_COLD:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.TEMPERATURE_EXTREME,
                    title=f"{city}低温预警",
                    message=f"{city}气温{temp}°C，注意保暖",
                    affected_cities=[city],
                    tourism_impact="低温天气，注意防寒",
                    actionable_advice=[
                        "多穿衣物注意保暖",
                        "准备热饮"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"temperature": temp}
                ))

        return alerts

    async def _detect_wind_conditions(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测风力状况
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            wind_str = weather.get("wind", "微风")
            # 解析风力等级（格式如："东风3-4级"）
            try:
                if "级" in wind_str:
                    # 提取最大风力等级
                    import re
                    levels = re.findall(r'(\d+)级', wind_str)
                    if levels:
                        max_level = max(int(l) for l in levels)

                        # 烈风检测
                        if max_level >= self.thresholds.GALE:
                            alerts.append(WeatherAlert(
                                id=str(uuid.uuid4()),
                                severity=AlertSeverity.WARNING,
                                category=AlertCategory.WIND_CONDITION,
                                title=f"{city}烈风预警",
                                message=f"{city}出现{max_level}级大风",
                                affected_cities=[city],
                                tourism_impact="强风天气，山区、高处景区游览有风险",
                                actionable_advice=[
                                    "避免前往山区、高地、开阔地带",
                                    "注意高空坠物",
                                    "景区索道、观景台可能关闭",
                                    "五台山等高海拔景区需特别谨慎",
                                    "降低行程强度，选择低海拔景点"
                                ],
                                valid_from=now,
                                valid_until=None,
                                source="weather_service",
                                metadata={"wind_level": max_level, "wind_description": wind_str}
                            ))
                        # 强风检测
                        elif max_level >= self.thresholds.STRONG_WIND:
                            alerts.append(WeatherAlert(
                                id=str(uuid.uuid4()),
                                severity=AlertSeverity.WARNING,
                                category=AlertCategory.WIND_CONDITION,
                                title=f"{city}强风提醒",
                                message=f"{city}风力{max_level}级，注意防风",
                                affected_cities=[city],
                                tourism_impact="风力较大，注意防风安全",
                                actionable_advice=[
                                    "山区景点注意防风",
                                    "避免长时间停留高处",
                                    "注意保暖防风"
                                ],
                                valid_from=now,
                                valid_until=None,
                                source="weather_service",
                                metadata={"wind_level": max_level, "wind_description": wind_str}
                            ))
            except Exception as e:
                logger.warning(f"Failed to parse wind level: {wind_str}, error: {e}")

        return alerts

    async def _detect_road_conditions(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测道路状况（结冰、积水、低能见度）
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")
            visibility = weather.get("visibility", 10000)  # 默认10公里
            temp_str = weather.get("temperature", "20°C")

            try:
                temp = float(temp_str.replace("°C", ""))
            except (ValueError, AttributeError):
                temp = 20

            # 道路结冰检测
            if temp <= 0 and ("雪" in condition or "雨" in condition or "冰" in condition):
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.ROAD_CONDITION,
                    title=f"{city}道路结冰预警",
                    message=f"{city}气温{temp}°C，道路可能结冰",
                    affected_cities=[city],
                    tourism_impact="道路结冰，自驾风险高，景区间交通可能中断",
                    actionable_advice=[
                        "非必要不自驾出行",
                        "准备防滑链，降低车速",
                        "山区道路特别谨慎",
                        "使用公共交通或包车服务",
                        "预留更多行程时间"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"temperature": temp, "condition": condition}
                ))

            # 道路积水检测
            elif "暴雨" in condition or "大暴雨" in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.ROAD_CONDITION,
                    title=f"{city}道路积水提醒",
                    message=f"{city}强降雨可能导致道路积水",
                    affected_cities=[city],
                    tourism_impact="低洼路段可能积水，影响交通",
                    actionable_advice=[
                        "避免涉水行驶",
                        "关注道路封闭信息",
                        "绕行积水路段",
                        "山区谨防山洪、泥石流"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"condition": condition}
                ))

            # 低能见度检测（雾、霾、沙尘）
            elif visibility < self.thresholds.HEAVY_FOG:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.ROAD_CONDITION,
                    title=f"{city}浓雾预警",
                    message=f"{city}能见度不足{visibility}米",
                    affected_cities=[city],
                    tourism_impact="低能见度严重影响行车和观景体验",
                    actionable_advice=[
                        "开启雾灯，降低车速",
                        "保持车距，谨慎驾驶",
                        "景区视野受限，调整预期",
                        "考虑推迟或取消行程",
                        "高速可能封闭，关注交通信息"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"visibility": visibility}
                ))
            elif visibility < self.thresholds.FOG:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.ROAD_CONDITION,
                    title=f"{city}低能见度提醒",
                    message=f"{city}能见度较低，约{visibility}米",
                    affected_cities=[city],
                    tourism_impact="能见度较低，注意行车安全",
                    actionable_advice=[
                        "谨慎驾驶，降低车速",
                        "景区观景效果受限"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"visibility": visibility}
                ))

        return alerts

    async def _detect_tourism_specific(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测旅游特定预警（山区大风、紫外线强等）
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")
            wind_str = weather.get("wind", "微风")

            # 解析风力
            wind_level = 0
            if "级" in wind_str:
                try:
                    import re
                    levels = re.findall(r'(\d+)级', wind_str)
                    if levels:
                        wind_level = max(int(l) for l in levels)
                except Exception:
                    pass

            # 山区大风检测（五台山、恒山等）
            if wind_level >= 6:
                affected_attractions = [
                    name for name, features in SCENIC_AREA_FEATURES.items()
                    if features.get("wind_sensitive") and features.get("elevation") == "high"
                ]
                if affected_attractions:
                    alerts.append(WeatherAlert(
                        id=str(uuid.uuid4()),
                        severity=AlertSeverity.WARNING,
                        category=AlertCategory.TOURISM_SPECIFIC,
                        title=f"山区景区大风提醒",
                        message=f"风力{wind_level}级，山区景区风更大",
                        affected_cities=[city],
                        tourism_impact=f"{', '.join(affected_attractions)}等高海拔山区景区风力较大",
                        actionable_advice=[
                            "山区景区注意防风保暖",
                            "避免在观景台长时间停留",
                            "穿着防风外套",
                            "五台山等高海拔景区需谨慎",
                            "关注景区索道开放情况"
                        ],
                        valid_from=now,
                        valid_until=None,
                        source="weather_service",
                        metadata={
                            "wind_level": wind_level,
                            "affected_attractions": affected_attractions
                        }
                    ))

            # 紫外线强检测
            uv = weather.get("uv_index", 0)
            if uv >= 8:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.INFO,
                    category=AlertCategory.TOURISM_SPECIFIC,
                    title=f"{city}紫外线强提醒",
                    message=f"紫外线指数{uv}，注意防晒",
                    affected_cities=[city],
                    tourism_impact="长时间户外活动易晒伤",
                    actionable_advice=[
                        "涂抹防晒霜（SPF30+）",
                        "佩戴遮阳帽、太阳镜",
                        "穿着长袖衣物",
                        "避免10:00-16:00暴晒时段",
                        "及时补涂防晒"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"uv_index": uv}
                ))

            # 平遥古城等古建筑雨雪提醒
            if ("雨" in condition or "雪" in condition) and city in ["晋中", "太原"]:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.INFO,
                    category=AlertCategory.TOURISM_SPECIFIC,
                    title=f"古建筑景区游览提醒",
                    message=f"平遥古城等古建筑景区{condition.replace('天', '')}",
                    affected_cities=[city],
                    tourism_impact="雨雪天古建筑路面湿滑，需注意安全",
                    actionable_advice=[
                        "穿着防滑鞋",
                        "注意路面湿滑",
                        "部分户外区域可能限制游览",
                        "欣赏雨雪中的古城别有韵味",
                        "保护好相机等电子设备"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"condition": condition}
                ))

        return alerts

    async def _detect_air_quality_issues(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测空气质量问题
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            aqi = weather.get("aqi", 50)

            if aqi >= self.thresholds.HAZARDOUS:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.SEVERE,
                    category=AlertCategory.AIR_QUALITY,
                    title=f"{city}严重污染预警",
                    message=f"AQI指数{aqi}，健康风险高",
                    affected_cities=[city],
                    tourism_impact="严重污染对健康有害，不建议户外活动",
                    actionable_advice=[
                        "避免户外活动，留在室内",
                        "关闭门窗，使用空气净化器",
                        "外出佩戴N95或更高防护口罩",
                        "考虑调整行程或缩短行程",
                        "敏感人群应避免出行"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"aqi": aqi}
                ))
            elif aqi >= self.thresholds.VERY_UNHEALTHY:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.AIR_QUALITY,
                    title=f"{city}重度污染提醒",
                    message=f"AQI指数{aqi}，注意防护",
                    affected_cities=[city],
                    tourism_impact="空气质量差，户外活动体验不佳",
                    actionable_advice=[
                        "减少户外活动时间",
                        "佩戴防护口罩",
                        "敏感人群避免户外活动",
                        "选择室内景点",
                        "关注空气质量变化"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"aqi": aqi}
                ))
            elif aqi >= self.thresholds.UNHEALTHY:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.WARNING,
                    category=AlertCategory.AIR_QUALITY,
                    title=f"{city}空气污染提醒",
                    message=f"AQI指数{aqi}，敏感人群注意",
                    affected_cities=[city],
                    tourism_impact="空气质量一般，敏感人群需注意",
                    actionable_advice=[
                        "敏感人群减少户外活动",
                        "必要时佩戴防护用品",
                        "关注空气质量实时变化"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"aqi": aqi}
                ))

        return alerts

    async def _detect_weather_conditions(
        self,
        cities_weather: Dict[str, Dict[str, Any]]
    ) -> List[WeatherAlert]:
        """
        检测一般天气状况（雨、雪、阴天等）
        """
        alerts = []
        now = datetime.now()

        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")

            # 一般降雨
            if "雨" in condition and "暴雨" not in condition and "大暴雨" not in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.INFO,
                    category=AlertCategory.WEATHER_CONDITION,
                    title=f"{city}降雨提醒",
                    message=f"{city}有{condition}，注意带伞",
                    affected_cities=[city],
                    tourism_impact="降雨天气，户外活动受影响",
                    actionable_advice=[
                        "携带雨具或购买雨衣",
                        "穿着防水鞋",
                        "室内景点游览为主",
                        "雨中漫步别有风情",
                        "注意脚下防滑"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"condition": condition}
                ))

            # 一般降雪
            elif "雪" in condition and "暴雪" not in condition and "大雪" not in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.INFO,
                    category=AlertCategory.WEATHER_CONDITION,
                    title=f"{city}降雪提醒",
                    message=f"{city}有{condition}，注意保暖",
                    affected_cities=[city],
                    tourism_impact="降雪天气，注意防寒保暖",
                    actionable_advice=[
                        "穿着保暖衣物",
                        "注意道路湿滑",
                        "雪景拍照注意安全",
                        "雪后空气清新，适合游览"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"condition": condition}
                ))

            # 阴天/多云
            elif "阴" in condition or "多云" in condition:
                alerts.append(WeatherAlert(
                    id=str(uuid.uuid4()),
                    severity=AlertSeverity.INFO,
                    category=AlertCategory.WEATHER_CONDITION,
                    title=f"{city}天气提醒",
                    message=f"{condition}，适合游览",
                    affected_cities=[city],
                    tourism_impact="天气适宜，可正常游览",
                    actionable_advice=[
                        "适合各类户外活动",
                        "拍照光线柔和",
                        "温度适宜，注意温差"
                    ],
                    valid_from=now,
                    valid_until=None,
                    source="weather_service",
                    metadata={"condition": condition}
                ))

        return alerts


# 创建服务实例
def create_weather_alert_service() -> WeatherAlertService:
    """创建天气预警服务"""
    return WeatherAlertService()
