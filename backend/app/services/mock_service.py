"""
模拟数据服务
基于真实数据统计生成的模拟数据
"""
import random
import logging
import pandas as pd
from datetime import datetime, date, timedelta
from typing import Optional
from pathlib import Path

from .base_service import DataServiceBase

logger = logging.getLogger(__name__)


# ========== 时间感知系数生成器 ==========

class TimeAwareGenerator:
    """时间感知数据生成器 - 让数据随时间动态变化"""

    def __init__(self):
        self.now = datetime.now()

    def get_hour_factor(self) -> float:
        """
        计算小时系数 - 模拟一天中的客流变化
        高峰期(10-16点): 1.3-1.5倍
        次高峰(8-10点, 16-18点): 1.1-1.2倍
        平峰期(其他时间): 0.6-0.9倍
        """
        hour = self.now.hour

        if 10 <= hour <= 16:
            # 白天高峰期
            return 1.3 + (hour - 10) * 0.05
        elif 8 <= hour <= 9:
            # 上午次高峰
            return 1.1 + (hour - 8) * 0.05
        elif 17 <= hour <= 18:
            # 傍晚次高峰
            return 1.2 - (hour - 17) * 0.1
        elif 6 <= hour <= 7:
            # 早晨起床时间
            return 0.7
        elif 19 <= hour <= 21:
            # 晚间活动时间
            return 0.9 - (hour - 19) * 0.1
        else:
            # 深夜/凌晨
            return 0.5

    def get_weekend_factor(self) -> float:
        """
        计算周末系数
        周六: 1.35倍
        周日: 1.25倍
        工作日: 1.0倍
        """
        weekday = self.now.weekday()

        if weekday == 5:  # 周六
            return 1.35
        elif weekday == 6:  # 周日
            return 1.25
        else:  # 工作日
            return 1.0

    def get_season_factor(self) -> float:
        """
        计算季节系数
        暑期(7-8月): 1.25倍
        春秋季(4-5月, 9-10月): 1.15倍
        冬季(12-2月): 0.8倍
        其他月份: 1.0倍
        """
        month = self.now.month

        if month in [7, 8]:
            # 暑期高峰
            return 1.25
        elif month in [4, 5, 9, 10]:
            # 春秋季最佳旅游季节
            return 1.15
        elif month in [12, 1, 2]:
            # 冬季淡季
            return 0.8
        else:
            # 其他月份
            return 1.0

    def get_weather_factor(self, condition: str = "晴") -> float:
        """
        计算天气系数
        晴/多云: 1.0-1.1倍
        阴: 0.9倍
        小雨: 0.7倍
        中雨及以上: 0.5倍
        """
        if condition in ["晴", "多云"]:
            return 1.0
        elif condition == "阴":
            return 0.9
        elif condition == "小雨":
            return 0.7
        elif condition in ["中雨", "大雨", "暴雨", "雪"]:
            return 0.5
        else:
            return 1.0

    def get_combined_factor(self, weather: str = "晴") -> float:
        """
        计算综合时间系数
        组合所有时间维度的影响
        """
        hour_factor = self.get_hour_factor()
        weekend_factor = self.get_weekend_factor()
        season_factor = self.get_season_factor()
        weather_factor = self.get_weather_factor(weather)

        # 综合系数 = 各系数相乘
        combined = hour_factor * weekend_factor * season_factor * weather_factor

        # 添加少量随机波动(±5%)
        random_variation = 1.0 + random.uniform(-0.05, 0.05)

        return round(combined * random_variation, 3)

    def get_current_weather(self) -> dict:
        """
        获取当前模拟天气
        根据季节和随机因素生成合理天气
        """
        month = self.now.month
        conditions = ["晴", "多云", "阴", "小雨"]

        # 夏季更多雨
        if month in [6, 7, 8]:
            conditions.extend(["小雨", "中雨"])

        # 冬季可能下雪
        if month in [12, 1, 2]:
            conditions.append("雪")

        condition = random.choice(conditions)

        # 根据季节生成合理温度
        if month in [12, 1, 2]:
            temp = random.randint(-5, 8)
        elif month in [3, 11]:
            temp = random.randint(5, 15)
        elif month in [4, 5, 9, 10]:
            temp = random.randint(15, 25)
        else:
            temp = random.randint(22, 35)

        return {
            "temperature": temp,
            "condition": condition,
            "humidity": random.randint(30, 80),
            "wind": f"{random.randint(1, 6)}级"
        }

    def get_peak_hours(self) -> list:
        """获取高峰时段"""
        return ["10:00-12:00", "14:00-16:00"]

    def is_peak_hour(self) -> bool:
        """判断当前是否为高峰时段"""
        hour = self.now.hour
        return (10 <= hour <= 12) or (14 <= hour <= 16)

    def is_weekend(self) -> bool:
        """判断今天是否为周末"""
        return self.now.weekday() >= 5

    def is_holiday_season(self) -> bool:
        """判断是否为节假日旺季"""
        month = self.now.month
        # 暑期、国庆、春节
        return month in [1, 2, 7, 8, 10]


# ========== 基础静态数据 ==========

ATTRACTIONS_DATA = [
    {
        "id": "pingyao",
        "name": "平遥古城",
        "city": "晋中",
        "description": "世界文化遗产，保存完整的明清古县城，距今已有2800多年的历史",
        "rating": 4.8,
        "tags": ["古建筑", "世界遗产", "历史", "民俗"],
        "lat": 37.20,
        "lon": 112.18,
        "ticket_price": 125,
        "open_hours": "8:00-18:00",
        "image": "/images/平遥古城.jpg",
        "images": [
            "/images/平遥古城.jpg"
        ]
    },
    {
        "id": "wutaishan",
        "name": "五台山",
        "city": "忻州",
        "description": "中国四大佛教名山之首，世界文化遗产。既是徒步，也是祈福",
        "rating": 4.9,
        "tags": ["佛教", "自然风光", "世界遗产", "历史"],
        "lat": 39.02,
        "lon": 113.56,
        "ticket_price": 145,
        "open_hours": "6:30-18:00",
        "image": "/images/五台山.jpg",
        "images": [
            "/images/五台山.jpg"
        ]
    },
    {
        "id": "yungang",
        "name": "云冈石窟",
        "city": "大同",
        "description": "世界文化遗产，中国四大石窟之一。北魏时期开凿的佛教石窟艺术宝库，拥有精美的佛像雕刻",
        "rating": 4.9,
        "tags": ["石窟", "世界遗产", "佛教", "历史", "艺术"],
        "lat": 40.08,
        "lon": 113.12,
        "ticket_price": 120,
        "open_hours": "8:30-17:30",
        "image": "/images/云冈石窟.jpg",
        "images": [
            "/images/云冈石窟.jpg"
        ]
    },
    {
        "id": "jin_memorial",
        "name": "晋祠",
        "city": "太原",
        "description": "中国现存最早的皇家祭祀园林，始建于北魏，有晋水之源的美誉",
        "rating": 4.6,
        "tags": ["古建筑", "历史", "园林", "世界遗产"],
        "lat": 37.72,
        "lon": 112.43,
        "ticket_price": 80,
        "open_hours": "8:00-18:00",
        "image": "/images/晋祠.jpg",
        "images": [
            "/images/晋祠.jpg",
            "https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=800&q=80"
        ]
    },
    {
        "id": "qiao_family",
        "name": "乔家大院",
        "city": "晋中",
        "description": "清代民居建筑群，《大红灯笼高高挂》拍摄地。展现了晋商建筑的精湛工艺",
        "rating": 4.5,
        "tags": ["古建筑", "民俗", "历史", "晋商"],
        "lat": 37.41,
        "lon": 112.43,
        "ticket_price": 115,
        "open_hours": "8:00-19:00",
        "image": "/images/乔家大院.jpg",
        "images": [
            "/images/乔家大院.jpg",
            "https://images.unsplash.com/photo-1547981609-4b6bfe67ca0b?w=800&q=80"
        ]
    },
    {
        "id": "hengshan",
        "name": "北岳恒山",
        "city": "大同",
        "description": "五岳之一，道教名山。悬空寺位于恒山脚下，是北岳最著名的景点",
        "rating": 4.7,
        "tags": ["自然风光", "古建筑", "道教", "世界遗产"],
        "lat": 39.67,
        "lon": 113.73,
        "ticket_price": 45,
        "open_hours": "8:00-18:00",
        "image": "/images/北岳恒山.jpg",
        "images": [
            "/images/北岳恒山.jpg",
            "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800&q=80"
        ]
    },
    {
        "id": "xuankong_temple",
        "name": "悬空寺",
        "city": "大同",
        "description": "建于恒山峭壁上的寺庙，以'悬、奇、巧'著称，是世界著名的奇险建筑",
        "rating": 4.8,
        "tags": ["古建筑", "道教", "世界遗产", "奇观"],
        "lat": 39.67,
        "lon": 113.73,
        "ticket_price": 125,
        "open_hours": "8:00-18:00",
        "image": "/images/悬空寺.jpg",
        "images": [
            "/images/悬空寺.jpg"
        ]
    },
    {
        "id": "hukou_waterfall",
        "name": "壶口瀑布",
        "city": "临汾",
        "description": "中国第二大瀑布，黄河上著名的瀑布景观。汛期时瀑布声震数里，气势磅礴",
        "rating": 4.7,
        "tags": ["自然风光", "世界遗产", "奇观"],
        "lat": 36.10,
        "lon": 110.45,
        "ticket_price": 100,
        "open_hours": "8:00-18:00",
        "image": "/images/壶口瀑布.jpg",
        "images": [
            "/images/壶口瀑布.jpg"
        ]
    },
    {
        "id": "wang_family",
        "name": "王家大院",
        "city": "晋中",
        "description": "清代民居建筑群，规模宏大，有'三晋第一宅'之称。建筑面积比乔家大院大十倍",
        "rating": 4.6,
        "tags": ["古建筑", "民俗", "历史", "晋商"],
        "lat": 37.40,
        "lon": 111.30,
        "ticket_price": 55,
        "open_hours": "8:00-18:00",
        "image": "/images/王家大院.jpg",
        "images": [
            "/images/王家大院.jpg"
        ]
    },
    {
        "id": "yingxian_pagoda",
        "name": "应县木塔",
        "city": "朔州",
        "description": "世界上现存最古老、最高的木结构塔式建筑，与意大利比萨斜塔、巴黎埃菲尔铁塔并称'世界三大奇塔'",
        "rating": 4.8,
        "tags": ["古建筑", "世界遗产", "奇观"],
        "lat": 39.55,
        "lon": 113.18,
        "ticket_price": 50,
        "open_hours": "8:00-18:00",
        "image": "/images/应县木塔.jpg",
        "images": [
            "/images/应县木塔.jpg"
        ]
    },
    {
        "id": "guanque_tower",
        "name": "鹳雀楼",
        "city": "运城",
        "description": "中国四大名楼之一，因王之涣《登鹳雀楼》而闻名。'白日依山尽，黄河入海流'",
        "rating": 4.6,
        "tags": ["古建筑", "历史", "文学"],
        "lat": 35.15,
        "lon": 110.52,
        "ticket_price": 55,
        "open_hours": "8:00-18:00",
        "image": "/images/鹳雀楼.jpg",
        "images": [
            "/images/鹳雀楼.jpg",
            "https://images.unsplash.com/photo-1539650116574-75c0c6d73f6e?w=800&q=80"
        ]
    },
    {
        "id": "guandi_temple",
        "name": "解州关帝庙",
        "city": "运城",
        "description": "中国最大的关帝庙，祭祀关羽的祖庙。始建于隋代，建筑宏伟壮观",
        "rating": 4.7,
        "tags": ["古建筑", "历史", "佛教"],
        "lat": 35.20,
        "lon": 111.10,
        "ticket_price": 60,
        "open_hours": "8:00-18:00",
        "image": "/images/解州关帝庙.jpg",
        "images": [
            "/images/解州关帝庙.jpg",
            "https://images.unsplash.com/photo-1545569341-9eb8b30979d9?w=800&q=80"
        ]
    },
    {
        "id": "yongle_palace",
        "name": "永乐宫",
        "city": "运城",
        "description": "元代道教宫殿，以壁画艺术著称。永乐宫壁画是中国古代壁画的杰作",
        "rating": 4.6,
        "tags": ["古建筑", "道教", "艺术", "历史"],
        "lat": 34.80,
        "lon": 110.60,
        "ticket_price": 60,
        "open_hours": "8:00-18:00",
        "image": "/images/永乐宫.jpg",
        "images": [
            "/images/永乐宫.jpg",
            "https://images.unsplash.com/photo-1545569341-9eb8b30979d9?w=800&q=80"
        ]
    },
    {
        "id": "huangcheng",
        "name": "皇城相府",
        "city": "晋城",
        "description": "清代文渊阁大学士陈廷敬的故居，是一处罕见的明清两代城堡式官宦家居建筑群",
        "rating": 4.7,
        "tags": ["古建筑", "历史", "晋商", "世界遗产"],
        "lat": 35.50,
        "lon": 112.53,
        "ticket_price": 120,
        "open_hours": "8:00-18:00",
        "image": "/images/皇城相府.jpg",
        "images": [
            "/images/皇城相府.jpg",
            "https://images.unsplash.com/photo-1508804185872-d7badad00f7d?w=800&q=80"
        ]
    },
    {
        "id": "mianshan",
        "name": "绵山",
        "city": "晋中",
        "description": "清明节发源地，寒食节起源于此。山势陡峭，景色秀丽，有众多历史文化遗迹",
        "rating": 4.5,
        "tags": ["自然风光", "历史", "民俗"],
        "lat": 37.00,
        "lon": 112.00,
        "ticket_price": 110,
        "open_hours": "8:00-18:00",
        "image": "/images/绵山.jpg",
        "images": [
            "/images/绵山.jpg",
            "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800&q=80"
        ]
    },
    {
        "id": "taihang_canyon",
        "name": "太行山大峡谷",
        "city": "长治",
        "description": "中国最美的十大峡谷之一，集雄、奇、险、幽、美于一体",
        "rating": 4.6,
        "tags": ["自然风光", "世界遗产", "奇观"],
        "lat": 36.20,
        "lon": 113.50,
        "ticket_price": 100,
        "open_hours": "8:00-18:00",
        "image": "/images/太行山大峡谷.jpg",
        "images": [
            "/images/太行山大峡谷.jpg",
            "https://images.unsplash.com/photo-1469474968028-56623f02e42e?w=800&q=80"
        ]
    },
    {
        "id": "datong_museum",
        "name": "大同博物馆",
        "city": "大同",
        "description": "展示大同地区历史文化的综合性博物馆，馆藏文物丰富",
        "rating": 4.4,
        "tags": ["历史", "文化", "博物馆"],
        "lat": 40.08,
        "lon": 113.30,
        "ticket_price": 0,
        "open_hours": "9:00-17:00",
        "image": "/images/大同博物馆.jpg",
        "images": [
            "/images/大同博物馆.jpg",
            "https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80"
        ]
    },
    {
        "id": "tongtian_canyon",
        "name": "通天峡",
        "city": "长治",
        "description": "太行山大峡谷的精华景区，十里冰挂，千里冰封。集雄、奇、险、幽、美于一体",
        "rating": 4.7,
        "tags": ["自然风光", "奇观"],
        "lat": 36.20,
        "lon": 113.50,
        "ticket_price": 100,
        "open_hours": "8:00-18:00",
        "image": "/images/通天峡.jpg",
        "images": [
            "/images/通天峡.jpg"
        ]
    },
    {
        "id": "baquan_canyon",
        "name": "八泉峡",
        "city": "长治",
        "description": "千里太行数壶关，北国江南八泉峡。太行山大峡谷的核心景区，被誉为太行第一峡",
        "rating": 4.8,
        "tags": ["自然风光", "奇观"],
        "lat": 36.20,
        "lon": 113.50,
        "ticket_price": 120,
        "open_hours": "8:00-18:00",
        "image": "/images/八泉峡.jpg",
        "images": [
            "/images/八泉峡.jpg"
        ]
    },
    {
        "id": "huayan_temple",
        "name": "华严寺",
        "city": "大同",
        "description": "辽金时期佛教寺庙，以慈悲之华，结庄严之果。寺内华严宝塔是古城大同的标志性建筑",
        "rating": 4.6,
        "tags": ["古建筑", "佛教", "历史"],
        "lat": 40.08,
        "lon": 113.30,
        "ticket_price": 60,
        "open_hours": "8:30-17:30",
        "image": "/images/华严寺.jpg",
        "images": [
            "/images/华严寺.jpg"
        ]
    }
]

CITIES_DATA = [
    {"name": "太原", "lat": 37.87, "lon": 112.55, "level": "省会"},
    {"name": "大同", "lat": 40.09, "lon": 113.30, "level": "地级市"},
    {"name": "晋中", "lat": 37.69, "lon": 112.75, "level": "地级市"},
    {"name": "忻州", "lat": 38.42, "lon": 112.73, "level": "地级市"},
    {"name": "运城", "lat": 35.02, "lon": 111.01, "level": "地级市"},
    {"name": "临汾", "lat": 36.09, "lon": 111.52, "level": "地级市"},
    {"name": "长治", "lat": 36.20, "lon": 113.12, "level": "地级市"},
    {"name": "晋城", "lat": 35.49, "lon": 112.85, "level": "地级市"},
    {"name": "朔州", "lat": 39.33, "lon": 112.43, "level": "地级市"},
    {"name": "阳泉", "lat": 37.86, "lon": 113.58, "level": "地级市"},
    {"name": "吕梁", "lat": 37.52, "lon": 111.14, "level": "地级市"}
]

# 基于真实数据的统计基准（来自sheet1的67,487条记录）
REAL_DATA_STATS = {
    "total_records": 67487,
    "total_users": 5003,
    "gender_male_ratio": 0.491,  # 49.1%
    "gender_female_ratio": 0.462,  # 46.2%
    "area_city_ratio": 0.482,  # 48.2%
    "area_non_business_ratio": 0.342,  # 34.2%
    "area_rural_ratio": 0.077,  # 7.7%
    "car_owner_ratio": 0.628,  # 62.8%
    "base_daily_records": 2175,  # 日均记录数
    "unique_base_stations": 22115,  # 唯一基站数
    "unique_communities": 2313,  # 唯一小区数
    "date_range_days": 29  # 覆盖天数
}


class MockDataGenerator:
    """模拟数据生成器"""

    def __init__(self):
        # 使用日期作为随机种子，保证同一天的数据一致
        self._set_seed()

    def _set_seed(self):
        """设置随机种子（按日期固定）"""
        today_seed = int(datetime.now().strftime("%Y%m%d"))
        random.seed(today_seed)

    def _random_int(self, min_val: int, max_val: int) -> int:
        """生成随机整数"""
        return random.randint(min_val, max_val)

    def _random_float(self, min_val: float, max_val: float) -> float:
        """生成随机浮点数"""
        return round(random.uniform(min_val, max_val), 1)

    def _random_choice(self, items: list):
        """随机选择"""
        return random.choice(items)


# ========== 动态数据生成器（带时间感知） ==========

class DynamicDataGenerator:
    """动态数据生成器 - 应用时间系数"""

    def __init__(self, time_generator: TimeAwareGenerator):
        self.time_gen = time_generator
        self.base_gen = MockDataGenerator()

    def get_visitor_count(self, base: int, weather: str = "晴") -> int:
        """获取时间感知的客流量"""
        factor = self.time_gen.get_combined_factor(weather)
        return int(base * factor)

    def get_attraction_visitors(self, base_min: int, base_max: int) -> dict:
        """获取景点的实时客流数据（带时间感知）"""
        weather = self.time_gen.get_current_weather()
        base = self.base_gen._random_int(base_min, base_max)
        current = self.get_visitor_count(base, weather["condition"])

        return {
            "current": current,
            "base": base,
            "factor": round(current / base, 2),
            "weather": weather,
            "is_peak": self.time_gen.is_peak_hour(),
            "is_weekend": self.time_gen.is_weekend(),
            "trend": f"{'+' if current >= base else ''}{int((current / base - 1) * 100)}%"
        }


class MockDataService(DataServiceBase):
    """模拟数据服务实现"""

    def __init__(self):
        super().__init__()
        self.source_type = "mock"
        self.generator = MockDataGenerator()
        self.time_gen = TimeAwareGenerator()  # 时间感知生成器
        self.dynamic_gen = DynamicDataGenerator(self.time_gen)  # 动态数据生成器
        self._load_real_stats()
        self._load_geographic_baseline()  # 加载地理映射基准数据

    def _load_real_stats(self):
        """加载真实数据统计"""
        self.stats = REAL_DATA_STATS

    def _load_geographic_baseline(self):
        """
        从地理映射算法处理结果中加载基准数据

        从 data/processed/geographic_enhanced_data_mapping.json 加载：
        - 城市坐标（基于22,115+个真实基站映射的统计结果）
        - 城市基站数量分布
        - 景区位置信息
        """
        import json
        from pathlib import Path

        # 默认使用硬编码数据作为fallback
        self.geo_baseline = {
            'cities': CITIES_DATA.copy(),
            'attractions': ATTRACTIONS_DATA.copy(),
            'source': 'hardcoded_fallback',
            'total_base_stations': 0
        }

        try:
            # 尝试加载地理映射数据
            mapping_path = Path('data/processed/geographic_enhanced_data_mapping.json')

            if not mapping_path.exists():
                # 尝试相对于backend目录的路径
                import sys
                if hasattr(sys, '_MEIPASS'):
                    # PyInstaller 打包后的路径
                    mapping_path = Path(sys._MEIPASS) / 'data' / 'processed' / 'geographic_enhanced_data_mapping.json'
                else:
                    # 开发环境，尝试从项目根目录
                    mapping_path = Path(__file__).parent.parent.parent.parent / 'data' / 'processed' / 'geographic_enhanced_data_mapping.json'

            if mapping_path.exists():
                with open(mapping_path, 'r', encoding='utf-8') as f:
                    mapping_data = json.load(f)

                # 从基站映射中统计城市坐标和基站分布
                base_station_mapping = mapping_data.get('base_station_mapping', {})

                if base_station_mapping:
                    cities_stats = {}
                    for bs_id, info in base_station_mapping.items():
                        city = info.get('city', '未知')
                        if city == '未知':
                            continue

                        lat = info.get('lat')
                        lon = info.get('lon')
                        confidence = info.get('confidence', 0)
                        source = info.get('source', '')

                        # 只使用置信度较高的数据
                        if confidence >= 0.3 and pd.notna(lat) and pd.notna(lon):
                            if city not in cities_stats:
                                cities_stats[city] = {
                                    'lats': [],
                                    'lons': [],
                                    'count': 0,
                                    'high_confidence_count': 0
                                }
                            cities_stats[city]['lats'].append(float(lat))
                            cities_stats[city]['lons'].append(float(lon))
                            cities_stats[city]['count'] += 1
                            if confidence >= 0.5:
                                cities_stats[city]['high_confidence_count'] += 1

                    # 生成城市基准数据（基于真实基站分布的中心点）
                    cities_baseline = []
                    city_level_map = {'太原': '省会', '大同': '地级市', '阳泉': '地级市',
                                     '长治': '地级市', '晋城': '地级市', '朔州': '地级市',
                                     '晋中': '地级市', '运城': '地级市', '忻州': '地级市',
                                     '临汾': '地级市', '吕梁': '地级市'}

                    for city, stats in sorted(cities_stats.items(),
                                            key=lambda x: x[1]['count'],
                                            reverse=True):
                        avg_lat = sum(stats['lats']) / len(stats['lats'])
                        avg_lon = sum(stats['lons']) / len(stats['lons'])

                        cities_baseline.append({
                            'name': city,
                            'lat': round(avg_lat, 6),
                            'lon': round(avg_lon, 6),
                            'level': city_level_map.get(city, '地级市'),
                            'base_station_count': stats['count'],
                            'high_confidence_count': stats['high_confidence_count']
                        })

                    # 生成景区基准数据（从景区配置中获取）
                    attractions_baseline = []
                    scenic_areas = mapping_data.get('scenic_areas', {})
                    for name, info in scenic_areas.items():
                        attractions_baseline.append({
                            'id': name.lower().replace(' ', '_'),
                            'name': name,
                            'city': info.get('city', '未知'),
                            'lat': info.get('lat'),
                            'lon': info.get('lon'),
                            'level': info.get('level', '4A'),
                            'description': f'{name}，国家{info.get("level", "4A")}级旅游景区',
                            'rating': 4.7,
                            'tags': ['自然风光', '历史', '文化'],
                            'ticket_price': 100,
                            'open_hours': '8:00-18:00'
                        })

                    # 更新基准数据
                    self.geo_baseline = {
                        'cities': cities_baseline if cities_baseline else CITIES_DATA.copy(),
                        'attractions': attractions_baseline if attractions_baseline else ATTRACTIONS_DATA.copy(),
                        'source': 'geographic_mapping_algorithm',
                        'total_base_stations': len(base_station_mapping),
                        'mapped_cities': len(cities_stats),
                        'high_confidence_ratio': sum(s['high_confidence_count'] for s in cities_stats.values()) / sum(s['count'] for s in cities_stats.values()) if cities_stats else 0
                    }

                    logger.info(f"✅ 成功从地理映射算法加载基准数据:")
                    logger.info(f"   - 总基站数: {self.geo_baseline['total_base_stations']:,}")
                    logger.info(f"   - 映射城市数: {self.geo_baseline['mapped_cities']}")
                    logger.info(f"   - 高置信度比例: {self.geo_baseline['high_confidence_ratio']:.1%}")
                    logger.info(f"   - 数据来源: geographic_enhanced_data_mapping.json")
                else:
                    logger.warning("⚠️ 地理映射数据为空，使用硬编码fallback数据")
            else:
                logger.warning(f"⚠️ 未找到地理映射数据文件: {mapping_path}")
                logger.info("   使用硬编码fallback数据（建议运行数据处理管道生成真实基准）")

        except Exception as e:
            logger.error(f"❌ 加载地理映射基准数据失败: {e}")
            logger.info("   使用硬编码fallback数据")

    # ========== 游客端实现 ==========

    async def get_attractions(
        self,
        city: Optional[str] = None,
        tags: Optional[list[str]] = None,
        limit: int = 20
    ) -> list:
        """获取景点列表（带时间感知）"""

        attractions = ATTRACTIONS_DATA.copy()

        # 城市筛选
        if city:
            attractions = [a for a in attractions if a["city"] == city]

        # 标签筛选
        if tags:
            attractions = [
                a for a in attractions
                if any(tag in a["tags"] for tag in tags)
            ]

        # 限制数量
        attractions = attractions[:limit]

        # 添加实时客流信息（时间感知）并映射字段
        for attraction in attractions:
            visitor_data = self.dynamic_gen.get_attraction_visitors(2000, 6000)
            attraction["visitor_today"] = visitor_data["current"]
            attraction["visitor_base"] = visitor_data["base"]
            attraction["forecast_trend"] = visitor_data["trend"]
            attraction["is_peak_hour"] = visitor_data["is_peak"]
            attraction["weather"] = visitor_data["weather"]
            # 映射 image 字段到 image_url 以匹配前端类型
            if "image" in attraction and "image_url" not in attraction:
                attraction["image_url"] = attraction["image"]

        return attractions

    async def get_attraction_detail(self, attraction_id: str) -> Optional[dict]:
        """获取景点详情（带时间感知）"""
        for attraction in ATTRACTIONS_DATA:
            if attraction["id"] == attraction_id:
                detail = attraction.copy()
                visitor_data = self.dynamic_gen.get_attraction_visitors(2000, 6000)
                detail["visitor_today"] = visitor_data["current"]
                detail["visitor_base"] = visitor_data["base"]
                detail["visitor_factor"] = visitor_data["factor"]
                detail["reviews_count"] = self.generator._random_int(500, 2000)
                detail["images"] = [
                    f"/images/attractions/{attraction_id}_1.jpg",
                    f"/images/attractions/{attraction_id}_2.jpg"
                ]
                detail["current_weather"] = visitor_data["weather"]
                detail["is_peak_hour"] = visitor_data["is_peak"]
                detail["visit_suggestion"] = self._get_visit_suggestion(visitor_data)
                return detail
        return None

    def _get_visit_suggestion(self, visitor_data: dict) -> str:
        """根据当前状态生成游览建议"""
        if visitor_data["is_peak"]:
            return "当前为客流高峰时段，建议您：1）错峰游览次要景点；2）提前预订门票；3）避开主入口进入"
        elif visitor_data["weather"]["condition"] in ["中雨", "大雨", "雪"]:
            return f"当前天气{visitor_data['weather']['condition']}，建议：1）携带雨具；2）注意防滑；3）优先选择室内景点"
        elif visitor_data["weather"]["temperature"] > 30:
            return "当前气温较高，建议：1）避开中午时段；2）多补充水分；3）选择有遮荫的路线"
        elif visitor_data["weather"]["temperature"] < 5:
            return "当前气温较低，建议：1）注意保暖；2）景区内外温差大，备好外套；3）热饮补给"
        else:
            return "当前为适宜游览时段，建议您：1）提前查看景区地图；2）合理安排游览路线"

    async def plan_itinerary(
        self,
        days: int,
        city: str,
        preferences: list[str],
        budget: Optional[int] = None
    ) -> dict:
        """生成行程规划（返回新格式）"""

        plans = []

        # 获取匹配偏好的景点
        attractions = ATTRACTIONS_DATA.copy()
        if preferences:
            attractions = [
                a for a in attractions
                if any(tag in a["tags"] for tag in preferences)
            ]

        # 如果没有匹配的景点，使用所有景点
        if not attractions:
            attractions = ATTRACTIONS_DATA.copy()

        for day in range(1, days + 1):
            # 每天选择1-2个景点
            num_attractions = min(2, len(attractions))
            day_attractions = []

            for i in range(num_attractions):
                idx = (day + i - 1) % len(attractions)
                attraction = attractions[idx]
                day_attractions.append(attraction)

            # 上午景点
            morning_attraction = day_attractions[0] if len(day_attractions) > 0 else attractions[0]
            # 下午景点
            afternoon_attraction = day_attractions[1] if len(day_attractions) > 1 else attractions[1] if len(attractions) > 1 else attractions[0]

            # 当前城市
            current_city = morning_attraction.get("city", city)

            # 生成路线描述
            if day == 1:
                route = f"{city} → {current_city}，约{self.generator._random_int(50, 150)}公里，{self.generator._random_int(1, 2)}小时车程"
            else:
                route = f"{current_city}周边游览"

            plans.append({
                "day": day,
                "city": current_city,
                "route": route,
                "morning": {
                    "attraction": morning_attraction.get("name", "景点"),
                    "description": morning_attraction.get("description", "山西著名景点")[:50],
                    "duration": f"{self.generator._random_int(2, 3)}小时",
                    "tips": f"建议早8点出发，游览{morning_attraction.get('name', '景区')}"
                },
                "lunch": {
                    "restaurant": f"{current_city}市区餐厅",
                    "specialty": "刀削面、过油肉、平遥牛肉等山西特色"
                },
                "afternoon": {
                    "attraction": afternoon_attraction.get("name", "景点"),
                    "description": afternoon_attraction.get("description", "山西著名景点")[:50],
                    "duration": f"{self.generator._random_int(2, 3)}小时",
                    "tips": "建议请导游讲解，了解历史文化"
                },
                "dinner": {
                    "restaurant": f"{current_city}特色餐厅",
                    "specialty": "山西面食、当地特色菜"
                },
                "accommodation": {
                    "area": f"{current_city}市区",
                    "type": "星级酒店/民俗客栈",
                    "price_range": f"{self.generator._random_int(200, 400)}-{self.generator._random_int(400, 600)}元/晚"
                },
                "transportation": {
                    "method": "自驾/包车/高铁",
                    "distance": f"约{self.generator._random_int(50, 150)}公里",
                    "time": f"约{self.generator._random_int(1, 3)}小时"
                }
            })

        return {
            "days": days,
            "overview": f"从{city}出发的{days}天山西文化之旅，体验{', '.join(preferences[:3])}等特色。",
            "itinerary": plans,  # 修复：统一为 itinerary 字段
            "tips": [
                "建议提前预订门票和住宿",
                "山西气候干燥，注意补水",
                "景区间距离较远，建议自驾或包车",
                "春秋季注意保暖，山区温差大"
            ],
            "budget": {
                "tickets": f"{days * 150}元",
                "accommodation": f"{days * 200}元",
                "dining": f"{days * 150}元",
                "transportation": f"{days * 100}元"
            }
        }

    async def chat(
        self,
        message: str,
        session_id: Optional[str] = None,
        context: Optional[dict] = None
    ) -> dict:
        """智能对话（基于规则匹配）"""

        message_lower = message.lower()

        # 关键词匹配规则（按优先级排序）

        # 1. 行程规划
        if "规划" in message or "行程" in message or "几日游" in message or "天游" in message:
            return {
                "reply": "我可以帮您规划山西旅游行程。请告诉我：1）您想游玩几天；2）从哪个城市出发；3）有什么特殊偏好（古建筑、自然风光、美食等）？",
                "suggestions": [
                    "我想玩3天，从太原出发",
                    "推荐五台山两日游",
                    "晋北5日深度游路线"
                ]
            }

        # 2. 景点推荐
        elif "推荐" in message or "哪里好玩" in message or "景点" in message or "去哪玩" in message or "必去" in message:
            spots = "、".join([a["name"] for a in ATTRACTIONS_DATA[:4]])
            return {
                "reply": f"山西最值得去的景点包括：{spots}等。世界文化遗产有平遥古城、云冈石窟、五台山。您对哪类景点更感兴趣？",
                "suggestions": [
                    "古建筑类景点",
                    "自然风光",
                    "世界文化遗产",
                    "佛教圣地"
                ]
            }

        # 3. 美食相关
        elif "美食" in message or "吃" in message or "小吃" in message or "餐厅" in message or "菜系" in message:
            return {
                "reply": "山西是面食之乡！特色美食有：刀削面、剔尖、擦尖、莜面栲栳栳、平遥牛肉、太谷饼、头脑（太原特色）、浑源凉粉等。强烈推荐在平遥古城品尝当地小吃！",
                "suggestions": [
                    "平遥必吃美食",
                    "太原特色餐厅",
                    "五台山素食推荐",
                    "山西面食推荐"
                ]
            }

        # 4. 住宿相关
        elif "住宿" in message or "酒店" in message or "住" in message or "民宿" in message or "住宿" in message:
            return {
                "reply": "山西住宿选择丰富：平遥古城内有特色传统民宿（体验古城夜景首选），太原、大同等城市有各类星级酒店。五台山景区内住宿需提前预订。建议节假日期间提前1-2周预订。",
                "suggestions": [
                    "平遥古城民宿推荐",
                    "太原市区酒店推荐",
                    "五台山住宿建议",
                    "大同住宿推荐"
                ]
            }

        # 5. 交通/路线
        elif "怎么去" in message or "交通" in message or "路线" in message or "怎么走" in message or "车" in message:
            return {
                "reply": "山西交通很便利！太原武宿国际机场是主要空港。高铁：京原线、大西线贯穿全省。自驾：各地市间高速相连。建议：太原-晋中-平遥可一天游览；大同-朔州-忻州可安排2-3天。",
                "suggestions": [
                    "太原到平遥怎么走",
                    "五台山交通攻略",
                    "山西自驾路线推荐",
                    "机场到市区交通"
                ]
            }

        # 6. 门票/价格
        elif "门票" in message or "价格" in message or "多少钱" in message or "票价" in message or "收费" in message:
            prices = [f"{a['name']}({a['ticket_price']}元)" for a in ATTRACTIONS_DATA[:5]]
            price_info = "、".join(prices)
            return {
                "reply": f"主要景点门票价格：{price_info}。部分景点对学生、老人、军人有优惠。建议提前网上购票可享折扣。五台山进山门票+景区内部分寺庙需分开购票。",
                "suggestions": [
                    "平遥古城套票",
                    "学生优惠政策",
                    "年票信息",
                    "免费景点推荐"
                ]
            }

        # 7. 天气相关
        elif "天气" in message or "温度" in message or "下雨" in message or "冷" in message or "热" in message:
            return {
                "reply": "山西属于温带大陆性气候，四季分明。春秋最佳旅游季节（4-5月、9-10月），夏季凉爽适合避暑（五台山、恒山），冬季寒冷但可赏雪景。建议出行前查看当地天气预报，山区温差较大注意保暖。",
                "suggestions": [
                    "五台山天气特点",
                    "最佳旅游季节",
                    "冬天去山西合适吗",
                    "雨天游玩建议"
                ]
            }

        # 8. 开放时间
        elif "开放时间" in message or "几点" in message or "营业" in message or "时间" in message:
            return {
                "reply": "主要景点开放时间：平遥古城（全天）、云冈石窟（8:30-17:30）、五台山景区（全天，寺庙6:30-18:00）、晋祠（8:00-18:00）。建议早上8点左右到达景区，避开10-15点的客流高峰，体验更佳。",
                "suggestions": [
                    "平遥古城夜景时间",
                    "五台山早晚活动",
                    "景区闭馆时间",
                    "最佳游览时间"
                ]
            }

        # 9. 游玩攻略/注意事项
        elif "攻略" in message or "注意事项" in message or "贴士" in message or "准备" in message or "需要带" in message:
            return {
                "reply": "山西旅游小贴士：1）穿舒适的鞋（古建筑多需步行）；2）带防晒和外套（山区温差大）；3）五台山尊重佛教习俗，着装得体；4）平遥古城可租古城墙自行车游览；5）准备少量现金（部分小店不支持电子支付）。",
                "suggestions": [
                    "五台山朝圣攻略",
                    "平遥古城游玩路线",
                    "摄影技巧分享",
                    "避坑指南"
                ]
            }

        # 10. 购物/特产
        elif "购物" in message or "特产" in message or "纪念品" in message or "买" in message or "礼物" in message:
            return {
                "reply": "山西特产推荐：平遥牛肉、太谷饼、山西老陈醋、沁州黄小米、汾酒、剪纸、推光漆器（平遥）。平遥古城南大街、太原钟楼街是购物好去处。建议货比三家，选择正规商家购买。",
                "suggestions": [
                    "平遥必买特产",
                    "太原购物地点",
                    "适合送礼的物品",
                    "价格参考"
                ]
            }

        # 11. 节日/活动
        elif "节日" in message or "活动" in message or "庙会" in message or "春节" in message or "国庆" in message:
            return {
                "reply": "山西特色节庆：平遥中国年（春节期间）、五台山国际旅游月（8月）、大同云冈文化旅游节（7-8月）。春节时各景区有民俗表演、庙会活动，非常热闹！国庆期间人流量大，建议提前规划行程并预订。",
                "suggestions": [
                    "春节去山西好玩吗",
                    "五台山法会时间",
                    "国庆出行建议",
                    "节假日期间开放情况"
                ]
            }

        # 12. 特定景点咨询
        elif "平遥" in message:
            return {
                "reply": "平遥古城是世界文化遗产，有2800年历史，是中国保存最完整的明清古县城。必游景点：古城墙、日升昌票号、县衙、城隍庙、文庙。建议安排1-2天，晚上可以欣赏古城夜景，住一晚特色民宿体验更好。",
                "suggestions": [
                    "平遥古城门票",
                    "平遥住宿推荐",
                    "平遥美食攻略",
                    "平遥一日游路线"
                ]
            }

        elif "五台山" in message:
            return {
                "reply": "五台山是中国四大佛教名山之首，世界文化遗产。有寺庙100多座，必游：显通寺、塔院寺（大白塔）、菩萨顶、黛螺顶。建议安排2天，朝拜五台（东台望海峰、西台挂月峰、南台锦绣峰、北台叶斗峰、中台翠岩峰）需更长时间。",
                "suggestions": [
                    "五台山朝台攻略",
                    "五台山住宿",
                    "五台山交通",
                    "五台山素食推荐"
                ]
            }

        elif "云冈" in message:
            return {
                "reply": "云冈石窟是世界文化遗产，与敦煌莫高窟、洛阳龙门石窟、天水麦积山石窟并称中国四大石窟。开凿于5世纪，有佛像51000余尊。主要看点：第20窟露天大佛、昙曜五窟。建议安排半天，结合大同市区游览（华严寺、善化寺）。",
                "suggestions": [
                    "云冈石窟游览路线",
                    "云冈石窟门票",
                    "大同其他景点",
                    "石窟摄影技巧"
                ]
            }

        elif "晋祠" in message:
            return {
                "reply": "晋祠位于太原市西南，是中国现存最早的皇家祭祀园林，有3000年历史。必游：圣母殿（宋代彩塑侍女像）、鱼沼飞梁、献殿、难老泉。'不到晋祠，枉到太原'，建议安排2-3小时游览，可与太原市内其他景点组合。",
                "suggestions": [
                    "晋祠门票价格",
                    "太原其他景点",
                    "晋祠讲解服务",
                    "太原一日游路线"
                ]
            }

        # ========== 新增场景：具体景点深度咨询 ==========

        # 15. 景点开放时间具体询问
        elif "几点开" in message or "几点闭" in message or "闭馆" in message:
            return {
                "reply": "主要景点开放时间：平遥古城（24小时）、云冈石窟（8:30-17:30）、五台山寺庙（6:30-18:00）、晋祠（8:00-18:00）、乔家大院（8:00-19:00）、北岳恒山（8:00-18:00）。建议提前查询当日开放时间，节假日可能延长。",
                "suggestions": [
                    "平遥古城夜景时间",
                    "景区特殊闭馆日",
                    "节假日开放时间",
                    "夜游景区推荐"
                ]
            }

        # 16. 景点交通方式询问
        elif "怎么去" in message or "怎么走" in message or "交通" in message:
            target = None
            if "平遥" in message:
                target = "平遥"
                reply = "去平遥古城：1）高铁到平遥古城站（距景区3km）；2）太原出发乘大巴约2小时；3）自驾走京昆高速。"
            elif "五台山" in message:
                target = "五台山"
                reply = "去五台山：1）太原出发大巴约3小时到五台山景区；2）火车到五台山站（距景区50km）；3）自驾走沧榆高速。景区内需换乘环保车。"
            elif "云冈" in message or "大同" in message:
                reply = "去云冈石窟：1）大同市区乘公交或打车约40分钟；2）高铁到大同南站后转乘旅游专线；3）自驾走魏都大道。"
            else:
                reply = "山西交通便利！太原武宿国际机场是主要空港，高铁京原线、大西线贯穿全省，各地市间高速相连。"

            return {
                "reply": reply,
                "suggestions": [
                    f"{target}景区内部交通" if target else "山西自驾路线",
                    "包车服务推荐",
                    "景区间交通",
                    "机场到市区"
                ]
            }

        # 17. 景点周边推荐
        elif "周边" in message or "附近" in message or "附近有什么" in message:
            return {
                "reply": "山西景点周边推荐：平遥古城周边有双林寺、镇国寺；五台山周边有应县木塔、悬空寺；云冈石窟周边有大同华严寺、善化寺、九龙壁；晋祠周边有太原蒙山大佛、龙山石窟。建议组合游览，节省时间！",
                "suggestions": [
                    "平遥周边一日游",
                    "大同周边景点",
                    "太原周边游",
                    "忻州周边推荐"
                ]
            }

        # 18. 游览时长询问
        elif "玩多久" in message or "游览多久" in message or "需要几小时" in message or "需要几天" in message:
            return {
                "reply": "山西主要景点游览时长建议：平遥古城（1-2天）、五台山（2-3天，朝台需更久）、云冈石窟（3-4小时）、晋祠（2-3小时）、乔家大院（2-3小时）、北岳恒山+悬空寺（1天）。建议合理安排时间，深度体验山西文化！",
                "suggestions": [
                    "平遥两日游路线",
                    "五台山三日深度游",
                    "晋北五日游",
                    "时间紧张精选路线"
                ]
            }

        # 19. 最佳拍照点
        elif "拍照" in message or "摄影" in message or "打卡" in message:
            return {
                "reply": "山西最佳拍照点推荐：平遥古城墙日落、南大街夜景；五台山大白塔、黛螺顶全景；云冈石窟第20窟露天大佛；晋祠圣母殿侍女像；悬空寺险峻全景；乔家大院灯笼墙。最佳拍摄时间：日出后1小时、日落前1小时。",
                "suggestions": [
                    "平遥古城夜景摄影",
                    "云冈石窟拍照技巧",
                    "五台山日出点",
                    "古建筑摄影攻略"
                ]
            }

        # 20. 停车信息
        elif "停车" in message or "停车场" in message:
            return {
                "reply": "各景区停车信息：平遥古城（城外多个停车场，20-30元/天，不可开车进城）；五台山（游客中心停车场后换乘景区车）；云冈石窟（景区停车场10元/天）；晋祠（景区停车场5元/天）。建议早到避免停车位紧张。",
                "suggestions": [
                    "平遥古城停车攻略",
                    "景区停车收费",
                    "房车停车推荐",
                    "节假日停车建议"
                ]
            }

        # ========== 新增场景：季节性推荐 ==========

        # 21. 春季旅游
        elif "春季" in message or "三月" in message or "四月" in message or "五月" in message or "赏花" in message:
            return {
                "reply": "春季（3-5月）是山西旅游的好时节！气温适宜（10-20℃），万物复苏。推荐：晋祠赏桃花、蒙山踏青、平遥古城春游。春季注意：温差大，备件外套；花粉过敏请备药。最佳时间：4月中旬-5月中旬。",
                "suggestions": [
                    "山西春季赏花地点",
                    "清明节旅游推荐",
                    "五一出行攻略",
                    "春季穿衣指南"
                ]
            }

        # 22. 夏季避暑
        elif "夏季" in message or "六月" in message or "七月" in message or "八月" in message or "避暑" in message:
            return {
                "reply": "夏季（6-8月）来山西避暑是绝佳选择！五台山、恒山等高海拔地区气温仅20℃左右。推荐：五台山避暑、芦芽山、太行山大峡谷。暑期客流高峰，建议提前预订住宿。注意：防晒、防蚊虫、山区温差大。",
                "suggestions": [
                    "山西避暑胜地",
                    "暑期亲子游推荐",
                    "暑假出行攻略",
                    "五台山夏季住宿"
                ]
            }

        # 23. 秋季观景
        elif "秋季" in message or "九月" in message or "十月" in message or "十一月" in message or "秋天" in message:
            return {
                "reply": "秋季（9-11月）是山西最美的季节！满山红叶，天高气爽。推荐：五台山秋色、太行山红叶、壶口瀑布（10月水量最大）。'自古逢秋悲寂寥，我言秋日胜春朝'，国庆期间人多，建议错峰出行。",
                "suggestions": [
                    "山西红叶观赏地",
                    "国庆出行建议",
                    "秋季摄影路线",
                    "中秋赏月去处"
                ]
            }

        # 24. 冬季雪景
        elif "冬季" in message or "十二月" in message or "一月" in message or "雪" in message:
            return {
                "reply": "冬季（12-2月）来山西看雪景别有风味！平遥古城雪景、五台山雪覆佛国、壶口瀑布冰瀑。淡季人少价格低，但部分景点可能关闭。注意保暖（-10℃到5℃）、防滑。春节年味最浓，推荐平遥中国年活动！",
                "suggestions": [
                    "山西冬季旅游",
                    "春节去山西",
                    "平遥古城雪景",
                    "冬日温泉推荐"
                ]
            }

        # ========== 新增场景：特殊人群建议 ==========

        # 25. 亲子游
        elif "亲子" in message or "带小孩" in message or "孩子" in message or "儿童" in message:
            return {
                "reply": "山西亲子游推荐：平遥古城（学历史、坐小火车）、晋祠（故事多、场地大）、太原动物园、山西博物院（寓教于乐）。注意事项：避免行程过紧，每景点游览2-3小时；备零食和玩具；五台山爬坡多，小小孩需考虑体力。",
                "suggestions": [
                    "山西亲子游路线",
                    "适合儿童的景点",
                    "亲子酒店推荐",
                    "带娃避坑指南"
                ]
            }

        # 26. 老年游
        elif "老年" in message or "老人" in message or "父母" in message or "长辈" in message:
            return {
                "reply": "山西适合老年人的悠闲游：平遥古城（平坦、休息点多）、晋祠（轻松）、云冈石窟（有观光车）。建议：每天只安排1-2个景点，避开爬山（五台山黛螺顶可坐索道），带好常用药，选择市中心住宿方便就医。",
                "suggestions": [
                    "老年游推荐路线",
                    "无障碍设施查询",
                    "适合老人的酒店",
                    "老年优惠门票"
                ]
            }

        # 27. 学生游
        elif "学生" in message or "研学" in message or "毕业旅行" in message or "穷游" in message:
            return {
                "reply": "山西学生游超值！学生证半价或免票：云冈石窟（学生票60元）、晋祠（40元）。推荐：晋祠学历史、平遥了解晋商、山西博物院看国宝。省钱攻略：住青旅、吃当地小吃、乘公交/火车。学生穷游山西一周预算约1000-1500元。",
                "suggestions": [
                    "学生优惠政策",
                    "山西研学路线",
                    "穷游攻略",
                    "青年旅舍推荐"
                ]
            }

        # 28. 摄影游
        elif "摄影" in message or "拍照" in message or "器材" in message or "采风" in message:
            return {
                "reply": "山西摄影采风宝地！古建：平遥古城、乔家大院、各类寺庙；自然风光：五台山、太行山、黄河壶口；人文：晋商大院、古村落。器材建议：广角拍建筑、长焦拍细节、三脚架必备。最佳时间：日出日落时段，春秋两季。",
                "suggestions": [
                    "山西摄影路线",
                    "古建筑摄影技巧",
                    "最佳拍摄点",
                    "摄影团推荐"
                ]
            }

        # ========== 新增场景：实用信息 ==========

        # 29. 具体美食推荐
        elif "刀削面" in message or "面食" in message or "小吃" in message:
            return {
                "reply": "山西面食必吃：刀削面（推荐：太原剔尖八、平遥顺溜）、莜面栲栳栳（晋北特色）、擦尖、剔尖、猫耳朵。配菜：平遥牛肉、太谷饼、浑源凉粉、头脑（太原特色，羊肉汤）。面食馆推荐：当地老字号，看本地人去哪吃！",
                "suggestions": [
                    "太原面食馆推荐",
                    "平遥必吃美食",
                    "山西面食做法",
                    "特色小吃排行榜"
                ]
            }

        # 30. 具体住宿推荐
        elif "民宿" in message or "客栈" in message:
            return {
                "reply": "山西特色民宿推荐：平遥古城内传统客栈（体验古城夜生活，推荐：平遥锦宅、平遥衙门官舍）；五台山禅意客栈（适合静心，推荐：五台山万豪酒店、妙江法师客栈）；太原特色民宿（推荐：太原古韵客栈）。节假日需提前1-2周预订！",
                "suggestions": [
                    "平遥古城民宿大全",
                    "五台山住宿推荐",
                    "太原特色酒店",
                    "民宿预订攻略"
                ]
            }

        # 31. 避坑指南
        elif "避坑" in message or "注意事项" in message or "注意" in message or "小心" in message:
            return {
                "reply": "山西旅游避坑指南：1）不要在景区内买特产（价格贵），去市区超市；2）不要跟团购物（有回扣）；3）不要买'开光'佛像（多是普通工艺品）；4）不要相信'野导游'（免费讲解后强制消费）；5）五台山不要在景区内吃饭（贵），台怀镇有平价餐厅。",
                "suggestions": [
                    "常见旅游陷阱",
                    "如何识别黑导游",
                    "景区物价参考",
                    "投诉举报方式"
                ]
            }

        # 32. 预算询问
        elif "预算" in message or "多少钱" in message or "花费" in message or "贵不贵" in message:
            return {
                "reply": "山西旅游预算参考（每人）：经济型（500-800元/天）：住青旅/快捷酒店、吃小吃、乘公交；舒适型（800-1200元/天）：住三星酒店、吃普通餐厅、打车/包车；豪华型（1500+元/天）：住高档酒店、吃特色餐厅、专车接送。门票是主要支出，建议购买年票或套票。",
                "suggestions": [
                    "五日游预算规划",
                    "省钱攻略",
                    "学生穷游指南",
                    "门票优惠政策"
                ]
            }

        # 33. 最佳旅游时间
        elif "最佳时间" in message or "什么时候去" in message or "几月去" in message:
            return {
                "reply": "山西最佳旅游时间：春秋两季最佳！4-5月：气温适宜（15-25℃），花开满山；9-10月：秋高气爽，红叶满山。夏季（6-8月）适合避暑，五台山最凉爽；冬季（12-2月）淡季人少，可赏雪景，但部分景点关闭。国庆、春节人流量大，建议错峰。",
                "suggestions": [
                    "春季旅游攻略",
                    "秋季红叶推荐",
                    "暑期避暑指南",
                    "春节年味活动"
                ]
            }

        # 13. 问候/感谢
        elif any(word in message for word in ["你好", "您好", "hi", "hello", "哈喽"]):
            return {
                "reply": "您好！欢迎来到山西！我是山西文旅智能助手，可以为您提供景点推荐、行程规划、美食住宿、交通攻略等信息。请问有什么可以帮助您的？",
                "suggestions": [
                    "推荐必去景点",
                    "帮我规划行程",
                    "查询天气",
                    "美食推荐"
                ]
            }

        elif any(word in message for word in ["谢谢", "感谢", "bye", "再见"]):
            return {
                "reply": "不客气！祝您在山西旅途愉快！如有其他问题，随时可以问我。山西欢迎您！",
                "suggestions": []
            }

        # 14. 默认回复
        else:
            return {
                "reply": "您好！我是山西文旅智能助手，可以为您提供景点推荐、行程规划、美食住宿、交通攻略等信息。您想了解哪方面呢？",
                "suggestions": [
                    "推荐必去景点",
                    "帮我规划行程",
                    "美食攻略",
                    "交通指南",
                    "门票价格",
                    "住宿推荐"
                ]
            }

    async def get_realtime_info(self) -> dict:
        """获取实时信息（带时间感知）"""
        # 使用真实天气API数据
        try:
            from app.integrations.qweather_client import QWeatherClient, SHANXI_CITIES

            weather_client = QWeatherClient()
            cities_weather = await weather_client.get_cities_weather(SHANXI_CITIES)

            # 生成预警信息
            alerts = self._generate_weather_alerts(cities_weather)

            # 获取当前时间字符串
            from datetime import datetime
            update_time = datetime.now().strftime("%H:%M")

            # 获取太原天气用于主要显示
            taiyuan_weather = cities_weather.get("太原", {})
            weather_for_visitors = taiyuan_weather.get("condition", "晴")

        except Exception as e:
            # 如果真实API失败，使用模拟天气数据
            logger.warning(f"Failed to fetch real weather data in mock service: {e}")
            weather = self.time_gen.get_current_weather()
            cities_weather = {}
            # 生成模拟的各城市天气数据
            for city in ["太原", "大同", "晋中", "忻州", "运城", "临汾", "晋城", "长治", "朔州", "阳泉", "吕梁"]:
                cities_weather[city] = weather.copy()
            alerts = []
            update_time = datetime.now().strftime("%H:%M")
            weather_for_visitors = weather.get("condition", "晴")

        # 使用天气数据计算客流量（主要城市的天气状况）
        total_visitor_count = self.dynamic_gen.get_visitor_count(10000, weather_for_visitors)

        # 获取客流信息
        crowd_info = {}
        for city in ["太原", "大同", "晋中", "忻州", "运城", "临汾", "晋城", "长治", "朔州", "阳泉", "吕梁"]:
            visitor_num = self.dynamic_gen.get_attraction_visitors(2000, 6000)
            crowd_info[city.lower()] = f"{visitor_num['current']}人(当前)"

        return {
            "weather": {
                "condition": cities_weather.get("太原", {}).get("condition", "晴"),
                "temperature": cities_weather.get("太原", {}).get("temperature", "18°C"),
                "humidity": cities_weather.get("太原", {}).get("humidity", "45%"),
                "wind": cities_weather.get("太原", {}).get("wind_scale", "3级"),
                "tips": cities_weather.get("太原", {}).get("tips", "适宜游览"),
                "cities": cities_weather  # 包含所有城市的真实天气数据
            },
            "crowd_level": crowd_info,
            "alerts": alerts,
            "update_time": f"今天 {update_time}",
            # 修复：添加完整的时间感知字段
            "visitor_today": total_visitor_count,  # 今日游客总数
            "peak_hours": ["10:00-12:00", "14:00-16:00"],  # 高峰时段
            "is_peak_hour": self.time_gen.is_peak_hour(),
            "is_weekend": self.time_gen.is_weekend(),
            "is_holiday_season": self.time_gen.is_holiday_season(),
            "current_hour_factor": self.time_gen.get_hour_factor(),
            "current_weekend_factor": self.time_gen.get_weekend_factor(),
            "current_season_factor": self.time_gen.get_season_factor(),
            "time_tips": self._generate_time_tips()
        }

    def _generate_time_tips(self) -> list:
        """生成时间相关的旅游建议"""
        tips = []

        if self.time_gen.is_peak_hour():
            tips.append("当前为旅游高峰时段，景点可能较拥挤，建议提前预约")

        if self.time_gen.is_weekend():
            tips.append("今天是周末，游客较多，请注意错峰出行")

        if self.time_gen.is_holiday_season():
            tips.append("当前为旅游旺季，建议提前预订门票和住宿")

        hour = self.time_gen.now.hour
        if 6 <= hour < 9:
            tips.append("早晨空气清新，适合户外游览")
        elif 12 <= hour < 14:
            tips.append("午间较热，建议在室内景点或餐厅休息")
        elif 17 <= hour < 19:
            tips.append("傍晚时分光线柔和，适合拍照留念")
        elif hour >= 19 or hour < 6:
            tips.append("当前为夜间时段，多数景点已关闭，建议安排次日游览")

        return tips

    def _generate_weather_alerts(self, cities_weather: dict) -> list:
        """根据天气情况生成预警信息"""
        alerts = []
        for city, weather in cities_weather.items():
            condition = weather.get("condition", "")
            temperature = weather.get("temperature", "20°C")

            # 温度预警
            temp_val = int(temperature.replace("°C", ""))
            if temp_val > 35:
                alerts.append(f"{city}高温预警：气温{temperature}，注意防暑降温")
            elif temp_val < -5:
                alerts.append(f"{city}低温预警：气温{temperature}，注意保暖")

            # 天气预警
            if "雨" in condition and "大" in condition:
                alerts.append(f"{city}暴雨预警：请避免户外活动")
            elif "雪" in condition:
                alerts.append(f"{city}降雪预警：路面湿滑，注意安全")

        return alerts[:5]  # 最多返回5条预警

    # ========== 酒店预订接口 ==========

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
        from datetime import datetime

        # 转换日期字符串
        check_in_date = None
        check_out_date = None
        if check_in:
            check_in_date = datetime.fromisoformat(check_in).date()
        if check_out:
            check_out_date = datetime.fromisoformat(check_out).date()

        # 创建模拟酒店数据（简化版）
        hotels = [
            {
                "id": f"hotel_{i}",
                "name": f"{city or '山西'}酒店{i}",
                "city": city or "太原",
                "district": "市中心",
                "address": f"{city or '太原'}市某街道{i}号",
                "star_rating": (i % 5) + 1,
                "hotel_type": ["经济型", "舒适型", "高档型", "豪华型", "民俗客栈"][i % 5],
                "description": f"一家位于{city or '太原'}的{'高档' if i % 5 >= 3 else '经济'}酒店",
                "price_per_night": 200 + i * 100,
                "price_range": f"{200 + i * 100}-{300 + i * 100}元/晚",
                "rating": 3.5 + (i % 10) * 0.1,
                "review_count": 100 + i * 50,
                "amenities": ["免费WiFi", "停车场"],
                "room_types": [
                    {"type": "标准间", "price": 200 + i * 100, "area": "30㎡"},
                    {"type": "大床房", "price": 230 + i * 100, "area": "32㎡"}
                ],
                "check_in_time": "14:00",
                "check_out_time": "12:00",
                "image_url": f"/pictures/hotels/hotel_{i}.jpg",
                "phone": f"0351-{12340000 + i}",
                "tags": ["性价比高", "交通便利"]
            }
            for i in range(1, min(limit + 1, 21))
        ]

        # 价格筛选
        if price_min:
            hotels = [h for h in hotels if h["price_per_night"] >= price_min]
        if price_max:
            hotels = [h for h in hotels if h["price_per_night"] <= price_max]

        # 类型筛选
        if hotel_type:
            hotels = [h for h in hotels if h["hotel_type"] == hotel_type]

        return hotels[:limit]

    async def get_hotel_detail(self, hotel_id: str) -> Optional[dict]:
        """获取酒店详情"""
        # 返回模拟详情
        return {
            "id": hotel_id,
            "name": "示例酒店",
            "city": "太原",
            "district": "市中心",
            "address": "太原市某街道1号",
            "star_rating": 4,
            "hotel_type": "高档型",
            "description": "这是一家位于市中心的舒适酒店",
            "price_per_night": 388,
            "price_range": "300-500元/晚",
            "amenities": ["免费WiFi", "停车场", "餐厅", "健身房"],
            "room_types": [
                {"type": "标准间", "price": 388, "area": "30㎡"},
                {"type": "大床房", "price": 428, "area": "32㎡"}
            ],
            "check_in_time": "14:00",
            "check_out_time": "12:00",
            "rating": 4.5,
            "review_count": 1234,
            "cleanliness": 4.6,
            "service": 4.4,
            "location_score": 4.8,
            "image_url": "/pictures/hotels/sample.jpg",
            "phone": "0351-1234567",
            "tags": ["商务", "交通便利"],
            "nearby_attractions": [
                {"name": "晋祠", "distance": "15km"}
            ],
            "policies": {
                "check_in_policy": "14:00后入住",
                "cancellation_policy": "入住前18:00前可免费取消"
            }
        }

    async def check_hotel_availability(
        self,
        hotel_id: str,
        check_in: str,
        check_out: str,
        guests: int = 2
    ) -> dict:
        """检查酒店可用性"""
        from datetime import datetime

        check_in_date = datetime.fromisoformat(check_in).date()
        check_out_date = datetime.fromisoformat(check_out).date()
        nights = (check_out_date - check_in_date).days

        return {
            "available": True,
            "hotel_id": hotel_id,
            "check_in": check_in,
            "check_out": check_out,
            "nights": nights,
            "available_rooms": [
                {"type": "标准间", "price": 388, "available": True, "total_price": 388 * nights}
            ],
            "message": "有房"
        }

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
        """预订酒店（模拟）"""
        from datetime import datetime
        import uuid

        booking_id = f"BKG{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:8].upper()}"

        return {
            "success": True,
            "booking_id": booking_id,
            "hotel_name": "示例酒店",
            "room_type": room_type,
            "check_in": check_in,
            "check_out": check_out,
            "guest_name": guest_name,
            "total_price": 388,
            "status": "confirmed",
            "message": "预订成功！"
        }

    def _get_time_tips(self) -> str:
        """获取时间相关提示"""
        hour = datetime.now().hour
        is_weekend = self.time_gen.is_weekend()

        if is_weekend:
            base = "今天是周末，客流量较大，"
        else:
            base = "今天是工作日，"

        if 10 <= hour <= 15:
            return base + "当前为高峰时段，建议错峰游览热门景点"
        elif 8 <= hour <= 9:
            return base + "建议早点出发，可避开即将到来的客流高峰"
        elif 16 <= hour <= 18:
            return base + "下午客流逐渐减少，是游览的好时机"
        elif hour < 8:
            return "清晨时段，景区人流较少，适合喜欢安静的游客"
        else:
            return base + "当前客流较少，游览体验较好"

    # ========== 企业端实现 ==========

    async def get_dashboard_stats(
        self,
        time_range: str = "7d"
    ) -> dict:
        """获取仪表板统计数据（带时间感知）"""

        # 根据真实数据统计生成
        base_daily = self.stats["base_daily_records"]  # 2175
        weather = self.time_gen.get_current_weather()

        # 时间范围系数
        multipliers = {"7d": 7, "30d": 30, "90d": 90}
        days = multipliers.get(time_range, 7)

        # 使用时间感知计算当前客流量
        today = self.dynamic_gen.get_visitor_count(base_daily, weather["condition"])
        total = int(base_daily * days * self.generator._random_float(0.9, 1.1))
        forecast = int(today * self.generator._random_float(0.95, 1.15))

        return {
            "total_visitors": total,
            "today_visitors": today,
            "forecast_visitors": forecast,
            "avg_satisfaction": self.generator._random_float(4.3, 4.8),
            "alert_count": self.generator._random_int(0, 5),
            "popular_spots": self._generate_popular_spots(),
            "current_factors": {
                "hour_factor": round(self.time_gen.get_hour_factor(), 2),
                "weekend_factor": round(self.time_gen.get_weekend_factor(), 2),
                "season_factor": round(self.time_gen.get_season_factor(), 2),
                "weather_factor": round(self.time_gen.get_weather_factor(weather["condition"]), 2),
                "combined_factor": round(self.time_gen.get_combined_factor(weather["condition"]), 2)
            },
            "trend": {
                "visitor_growth": f"{'+' if self.generator._random_int(0, 10) > 3 else ''}{self.generator._random_int(-15, 20)}%",
                "satisfaction_change": f"+{self.generator._random_int(-5, 15) / 10:.1f}"
            }
        }

    def _generate_popular_spots(self) -> list:
        """生成热门景点排行（带时间感知）"""
        spots = []
        weather = self.time_gen.get_current_weather()

        for attraction in ATTRACTIONS_DATA[:4]:
            # 使用时间感知的客流量
            visitors = self.dynamic_gen.get_visitor_count(
                self.generator._random_int(2000, 6000),
                weather["condition"]
            )
            spots.append({
                "name": attraction["name"],
                "visitors": visitors,
                "trend": f"{'+' if self.generator._random_int(0, 10) > 3 else ''}{self.generator._random_int(-15, 20)}%",
                "revenue": visitors * self.generator._random_int(60, 120),
                "is_peak": self.time_gen.is_peak_hour()
            })
        return sorted(spots, key=lambda x: x["visitors"], reverse=True)

    async def get_customer_analytics(
        self,
        dimension: str = "all"
    ) -> dict:
        """获取客户分析数据（基于真实统计）"""

        # 基于真实数据统计
        total = self.stats["total_users"]

        return {
            "customer_sources": [
                {"region": "山西本地", "count": int(total * 0.35), "percentage": 35, "trend": "+5%"},
                {"region": "北京", "count": int(total * 0.18), "percentage": 18, "trend": "+12%"},
                {"region": "河北", "count": int(total * 0.12), "percentage": 12, "trend": "+8%"},
                {"region": "陕西", "count": int(total * 0.10), "percentage": 10, "trend": "+6%"},
                {"region": "其他", "count": int(total * 0.25), "percentage": 25, "trend": "+3%"}
            ],
            "age_distribution": [
                {"range": "18-25", "count": int(total * 0.15), "percentage": 15, "avg_spend": 450},
                {"range": "26-35", "count": int(total * 0.35), "percentage": 35, "avg_spend": 860},
                {"range": "36-45", "count": int(total * 0.30), "percentage": 30, "avg_spend": 950},
                {"range": "46-60", "count": int(total * 0.15), "percentage": 15, "avg_spend": 780},
                {"range": "60+", "count": int(total * 0.05), "percentage": 5, "avg_spend": 520}
            ],
            "preferences": [
                {"category": "古建筑", "count": int(total * 0.45), "percentage": 45, "satisfaction": 4.7},
                {"category": "自然风光", "count": int(total * 0.30), "percentage": 30, "satisfaction": 4.5},
                {"category": "美食", "count": int(total * 0.15), "percentage": 15, "satisfaction": 4.6},
                {"category": "民俗体验", "count": int(total * 0.10), "percentage": 10, "satisfaction": 4.4}
            ],
            "summary": {
                "total_customers": total,
                "avg_stay_days": 2.3,
                "avg_spend": 860,
                "gender_male_ratio": round(self.stats["gender_male_ratio"] * 100, 1),
                "car_owner_ratio": round(self.stats["car_owner_ratio"] * 100, 1)
            }
        }

    async def get_marketing_analysis(self) -> dict:
        """获取营销分析"""
        return {
            "opportunities": [
                {
                    "title": "寒假亲子游市场",
                    "potential": "高",
                    "suggestion": "推出亲子研学套餐，结合历史文化体验",
                    "expected_roi": "+25%"
                },
                {
                    "title": "春节庙会经济",
                    "potential": "极高",
                    "suggestion": "提前策划民俗体验活动",
                    "expected_roi": "+40%"
                }
            ],
            "channel_performance": [
                {"channel": "线上OTA", "conversion": 12.5, "trend": "+5%"},
                {"channel": "社交媒体", "conversion": 8.3, "trend": "+15%"},
                {"channel": "线下旅行社", "conversion": 23.1, "trend": "-3%"},
                {"channel": "直接预订", "conversion": 35.6, "trend": "+8%"}
            ]
        }

    async def get_operations_report(
        self,
        days: int = 7,
        format_type: str = "summary"
    ) -> dict:
        """获取运营报告"""
        base_daily = self.stats["base_daily_records"]
        total = base_daily * days

        return {
            "period": f"最近{days}天",
            "summary": {
                "total_revenue": total * 288,  # 平均消费288元
                "total_visitors": total,
                "avg_spend_per_visitor": 288,
                "occupancy_rate": self.generator._random_int(70, 85),
                "customer_satisfaction": 4.6
            },
            "trends": {
                "revenue_change": f"+{self.generator._random_int(10, 20)}%",
                "visitor_change": f"+{self.generator._random_int(5, 15)}%",
                "satisfaction_change": "+0.2"
            },
            "recommendations": [
                "建议增加平遥古城夜游项目",
                "优化乔家大院讲解服务",
                "加强与本地餐饮合作"
            ]
        }

    async def get_enterprise_alerts(self) -> list:
        """获取企业预警信息（基于数据的动态触发）"""

        alerts = []
        weather = self.time_gen.get_current_weather()
        current_visitors = self.dynamic_gen.get_visitor_count(self.stats["base_daily_records"], weather["condition"])
        capacity = 3000  # 假设承载能力

        # 1. 客流超载预警
        capacity_ratio = current_visitors / capacity
        if capacity_ratio > 0.95:
            alerts.append({
                "level": "critical",
                "title": f"客流严重超载预警（当前{current_visitors}人）",
                "message": f"当前客流量已达到承载能力的{capacity_ratio*100:.0f}%",
                "suggestion": "立即启动一级应急预案，停止售票，疏散游客",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "capacity"
            })
        elif capacity_ratio > 0.8:
            alerts.append({
                "level": "warning",
                "title": f"客流高峰预警（当前{current_visitors}人）",
                "message": f"当前客流量已达到承载能力的{capacity_ratio*100:.0f}%",
                "suggestion": "建议增加疏导人员，启动分流预案",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "capacity"
            })

        # 2. 天气预警
        if weather["condition"] in ["中雨", "大雨", "暴雨", "雪"]:
            alerts.append({
                "level": "critical",
                "title": f"极端天气预警（{weather['condition']}）",
                "message": f"当前{weather['condition']}，温度{weather['temperature']}℃",
                "suggestion": "建议暂停户外项目，确保游客安全",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "weather"
            })
        elif weather["condition"] == "小雨":
            alerts.append({
                "level": "info",
                "title": f"降雨提醒（{weather['condition']}）",
                "message": f"当前{weather['condition']}，路面湿滑",
                "suggestion": "建议提醒游客注意防滑，室内景点正常开放",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "weather"
            })

        # 3. 高温/低温预警
        if weather["temperature"] > 35:
            alerts.append({
                "level": "warning",
                "title": f"高温预警（{weather['temperature']}℃）",
                "message": "当前气温过高，游客容易中暑",
                "suggestion": "建议增加遮阳设施，提供免费饮水，增设医疗点",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "temperature"
            })
        elif weather["temperature"] < -10:
            alerts.append({
                "level": "warning",
                "title": f"低温预警（{weather['temperature']}℃）",
                "message": "当前气温过低，注意防寒保暖",
                "suggestion": "建议检查供暖设备，提供热水服务",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "temperature"
            })

        # 4. 周末高峰预警
        if self.time_gen.is_weekend() and self.time_gen.is_peak_hour():
            alerts.append({
                "level": "info",
                "title": "周末客流高峰",
                "message": "今天是周末，当前为高峰时段，客流量较大",
                "suggestion": "建议加强现场秩序维护，引导游客错峰游览",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "weekend"
            })

        # 5. 客流异常低预警
        if capacity_ratio < 0.5 and not self.time_gen.is_peak_hour():
            alerts.append({
                "level": "info",
                "title": "客流量偏低",
                "message": f"当前客流量仅{current_visitors}人，低于预期",
                "suggestion": "可考虑推出临时优惠活动吸引游客",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "low_traffic"
            })

        # 如果没有预警，返回空列表
        return alerts

    # ========== 政府端实现 ==========

    async def get_government_dashboard(
        self,
        region: str = "all"
    ) -> dict:
        """获取政府决策指挥舱数据"""
        base_daily = self.stats["base_daily_records"]

        return {
            "overview": {
                "total_visitors": int(base_daily * 30),
                "today_visitors": base_daily + self.generator._random_int(-200, 500),
                "forecast_7days": int(base_daily * 7),
                "safety_incidents": 0,
                "complaints": self.generator._random_int(1, 10)
            },
            "alerts": await self.get_government_alerts(),
            "regional_ranking": [
                {"rank": 1, "city": "太原", "visitors": 15678, "satisfaction": 4.7},
                {"rank": 2, "city": "晋中", "visitors": 12345, "satisfaction": 4.6},
                {"rank": 3, "city": "大同", "visitors": 10234, "satisfaction": 4.8},
                {"rank": 4, "city": "忻州", "visitors": 8901, "satisfaction": 4.5},
                {"rank": 5, "city": "运城", "visitors": 7654, "satisfaction": 4.4}
            ]
        }

    async def get_heatmap_data(
        self,
        level: str = "city",
        date: str = "today"
    ) -> dict:
        """
        获取热力图数据

        使用从地理映射算法处理结果加载的基准数据：
        - 城市坐标基于 22,115+ 个真实基站映射的统计中心点
        - 景区坐标基于真实景区配置
        - 客流量基于动态时间感知算法生成
        """
        # 使用从地理映射数据加载的基准
        cities_data = self.geo_baseline['cities']
        attractions_data = self.geo_baseline['attractions']

        # 城市级热力数据（基于真实基站映射）
        city_level = []
        for city in cities_data:
            # 基于该城市基站数量动态调整客流量基数
            base_station_count = city.get('base_station_count', 1000)
            base_value = int(1000 + (base_station_count / 100))  # 基站越多，基数越大

            city_level.append({
                "city": city["name"],
                "lat": city["lat"],
                "lon": city["lon"],
                "value": self.generator._random_int(base_value, base_value * 3),
                "level": "高" if self.generator._random_int(0, 10) > 7 else "中",
                "base_station_count": base_station_count,  # 元数据：基站数量
                "data_source": self.geo_baseline['source']  # 元数据：数据来源
            })

        # 景点级热力数据
        spot_level = []
        for attraction in attractions_data:
            spot_level.append({
                "name": attraction["name"],
                "city": attraction.get("city", "未知"),
                "lat": attraction["lat"],
                "lon": attraction["lon"],
                "value": self.generator._random_int(2000, 6000),
                "level": "高" if self.generator._random_int(0, 10) > 6 else "中",
                "data_source": self.geo_baseline['source']
            })

        # 客流数据
        flow_data = [
            {"from": "北京", "to": "大同", "count": self.generator._random_int(3000, 5000)},
            {"from": "河北", "to": "忻州", "count": self.generator._random_int(2000, 4000)},
            {"from": "陕西", "to": "运城", "count": self.generator._random_int(1500, 3000)},
            {"from": "河南", "to": "晋城", "count": self.generator._random_int(1000, 2500)},
            {"from": "内蒙古", "to": "朔州", "count": self.generator._random_int(800, 2000)}
        ]

        return {
            "city_level": city_level,
            "spot_level": spot_level,
            "flow_data": flow_data
        }

    async def get_forecasts(
        self,
        days: int = 7,
        region: str = "all"
    ) -> dict:
        """获取客流预测（多因素综合）"""

        forecasts = []
        base_value = 2500
        current_month = datetime.now().month

        for i in range(days):
            forecast_date = date.today() + timedelta(days=i)

            # 1. 周末效应 (周六1.35, 周日1.25, 工作日1.0)
            weekday = forecast_date.weekday()
            if weekday == 5:  # 周六
                weekend_factor = 1.35
                weekend_label = "周六高峰"
            elif weekday == 6:  # 周日
                weekend_factor = 1.25
                weekend_label = "周日"
            else:
                weekend_factor = 1.0
                weekend_label = "工作日"

            # 2. 节假日效应
            is_holiday = self._is_holiday(forecast_date)
            if is_holiday["is_holiday"]:
                holiday_factor = is_holiday["factor"]
                holiday_label = is_holiday["name"]
            else:
                holiday_factor = 1.0
                holiday_label = None

            # 3. 季节系数
            season_factor = self._get_season_factor_for_date(forecast_date)
            season_label = self._get_season_label(forecast_date.month)

            # 4. 模拟天气系数（随机生成）
            weather_conditions = ["晴", "多云", "阴", "小雨"]
            if forecast_date.month in [6, 7, 8]:
                weather_conditions.extend(["小雨", "中雨"])
            weather = random.choice(weather_conditions)
            weather_factor = self.time_gen.get_weather_factor(weather)

            # 5. 趋势波动（±10%随机）
            trend_factor = 1 + (self.generator._random_int(-10, 10) / 100)

            # 综合预测值
            predicted = int(base_value * weekend_factor * holiday_factor *
                          season_factor * weather_factor * trend_factor)

            # 置信区间（±15%）
            confidence_low = int(predicted * 0.85)
            confidence_high = int(predicted * 1.15)

            # 收集影响因子
            factors = [weekend_label]
            if holiday_label:
                factors.append(holiday_label)
            factors.append(season_label)
            if weather_factor < 0.9:
                factors.append(f"天气影响({weather})")

            forecasts.append({
                "date": forecast_date.strftime("%Y-%m-%d"),
                "weekday": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][weekday],
                "predicted": predicted,
                "confidence_low": confidence_low,
                "confidence_high": confidence_high,
                "factors": factors,
                "weather": weather,
                "is_weekend": weekday >= 5,
                "is_holiday": is_holiday["is_holiday"]
            })

        # 计算风险评级
        max_forecast = max(f["predicted"] for f in forecasts)
        if max_forecast > base_value * 1.5:
            risk_level = "高"
            risk_desc = "预测期内有大幅客流高峰"
        elif max_forecast > base_value * 1.2:
            risk_level = "中等"
            risk_desc = "周末和节假日客流较大"
        else:
            risk_level = "低"
            risk_desc = "客流平稳，无特殊风险"

        # 识别高风险景点
        high_risk_spots = []
        if max_forecast > base_value * 1.3:
            high_risk_spots = ["平遥古城", "五台山"]
        elif max_forecast > base_value * 1.2:
            high_risk_spots = ["平遥古城"]

        return {
            "period": f"未来{days}天",
            "base_value": base_value,
            "daily_forecast": forecasts,
            "regional_forecast": self._generate_regional_forecast(days),
            "risk_assessment": {
                "overall_risk": risk_level,
                "risk_description": risk_desc,
                "high_risk_spots": high_risk_spots,
                "max_predicted": max_forecast,
                "max_forecast_date": forecasts[
                    max(range(days), key=lambda j: forecasts[j]["predicted"])
                ]["date"],
                "recommendations": self._generate_forecast_recommendations(risk_level, high_risk_spots)
            },
            "factors_applied": {
                "weekend_effect": "周末客流增加25-35%",
                "holiday_effect": "节假日客流增加40-50%",
                "season_effect": f"当前季节系数: {season_factor}",
                "weather_effect": "恶劣天气减少30-50%客流"
            }
        }

    def _is_holiday(self, check_date: date) -> dict:
        """判断是否为节假日"""
        month = check_date.month
        day = check_date.day

        # 春节（农历正月初一前后，简化为固定日期）
        if month == 1 and 20 <= day <= 30:
            return {"is_holiday": True, "name": "春节", "factor": 1.5}
        # 国庆
        elif month == 10 and 1 <= day <= 7:
            return {"is_holiday": True, "name": "国庆", "factor": 1.4}
        # 清明（简化）
        elif month == 4 and 3 <= day <= 7:
            return {"is_holiday": True, "name": "清明", "factor": 1.2}
        # 劳动节
        elif month == 5 and 1 <= day <= 5:
            return {"is_holiday": True, "name": "劳动节", "factor": 1.3}
        # 端午（简化）
        elif month == 6 and 15 <= day <= 25:
            return {"is_holiday": True, "name": "端午", "factor": 1.2}
        # 中秋（简化）
        elif month == 9 and 15 <= day <= 25:
            return {"is_holiday": True, "name": "中秋", "factor": 1.25}
        else:
            return {"is_holiday": False, "name": None, "factor": 1.0}

    def _get_season_factor_for_date(self, check_date: date) -> float:
        """获取指定日期的季节系数"""
        month = check_date.month
        if month in [7, 8]:
            return 1.25
        elif month in [4, 5, 9, 10]:
            return 1.15
        elif month in [12, 1, 2]:
            return 0.8
        else:
            return 1.0

    def _get_season_label(self, month: int) -> str:
        """获取季节标签"""
        if month in [12, 1, 2]:
            return "冬季淡季"
        elif month in [3, 4, 5]:
            return "春季"
        elif month in [6, 7, 8]:
            return "夏季旺季"
        else:
            return "秋季"

    def _generate_regional_forecast(self, days: int) -> list:
        """生成区域预测"""
        base_value = 2500
        regions = [
            {"region": "太原", "base": int(base_value * 3.4), "change": "+12%"},
            {"region": "晋中", "base": int(base_value * 3.1), "change": "+18%"},
            {"region": "大同", "base": int(base_value * 2.6), "change": "+8%"},
            {"region": "忻州", "base": int(base_value * 2.2), "change": "+15%"},
            {"region": "其他", "base": int(base_value * 4.9), "change": "+5%"}
        ]
        return regions

    def _generate_forecast_recommendations(self, risk_level: str, high_risk_spots: list) -> list:
        """生成预测建议"""
        recommendations = []

        if risk_level == "高":
            recommendations.extend([
                f"建议{', '.join(high_risk_spots)}启动一级限流预案",
                "加强重点景区交通疏导和安保力量",
                "提前发布客流预警，引导游客错峰出行"
            ])
        elif risk_level == "中等":
            recommendations.extend([
                "建议关注周末客流变化，准备应急预案",
                "加强热门景区服务保障",
                "做好客流监测和及时疏导"
            ])
        else:
            recommendations.extend([
                "当前客流平稳，正常运营即可",
                "建议利用淡季进行设施维护和员工培训",
                "可推出促销活动吸引游客"
            ])

        return recommendations

    async def get_regional_analysis(self) -> dict:
        """获取区域分析"""
        return {
            "visitor_flow": [
                {"from": "北京", "to": "大同", "count": 3456},
                {"from": "河北", "to": "忻州", "count": 2134},
                {"from": "陕西", "to": "运城", "count": 1876},
                {"from": "河南", "to": "晋城", "count": 1543},
                {"from": "内蒙古", "to": "朔州", "count": 1234}
            ],
            "regional_ranking": [
                {"rank": 1, "city": "太原", "visitors": 15678, "satisfaction": 4.7},
                {"rank": 2, "city": "晋中", "visitors": 12345, "satisfaction": 4.6},
                {"rank": 3, "city": "大同", "visitors": 10234, "satisfaction": 4.8},
                {"rank": 4, "city": "忻州", "visitors": 8901, "satisfaction": 4.5},
                {"rank": 5, "city": "运城", "visitors": 7654, "satisfaction": 4.4}
            ],
            "economic_impact": {
                "total_revenue": 125600000,
                "accommodation_revenue": 45200000,
                "catering_revenue": 32100000,
                "ticket_revenue": 28900000,
                "shopping_revenue": 19400000
            }
        }

    async def get_government_alerts(self) -> list:
        """获取政府预警信息（基于数据的动态触发）"""

        alerts = []
        weather = self.time_gen.get_current_weather()

        # 计算明日预测客流量
        tomorrow = date.today() + timedelta(days=1)
        tomorrow_factor = self.time_gen.get_combined_factor(weather["condition"])

        # 明日是否周末/节假日
        tomorrow_weekday = tomorrow.weekday()
        if tomorrow_weekday >= 5:
            tomorrow_factor *= 1.3

        base_daily = self.stats["base_daily_records"]
        tomorrow_visitors = int(base_daily * tomorrow_factor)
        capacity = 3000

        # 1. 明日客流超载预警
        if tomorrow_visitors > capacity * 0.95:
            alerts.append({
                "level": "critical",
                "title": f"明日客流严重超载预警（预计{tomorrow_visitors}人）",
                "message": f"预计{tomorrow.strftime('%Y-%m-%d')}客流量将超过承载能力95%",
                "impact": "可能导致安全隐患和游客体验大幅下降",
                "suggestion": "建议立即启动一级应急预案，实施限流措施，发布出行提示",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "forecast"
            })
        elif tomorrow_visitors > capacity * 0.8:
            alerts.append({
                "level": "warning",
                "title": f"明日客流高峰预警（预计{tomorrow_visitors}人）",
                "message": f"预计{tomorrow.strftime('%Y-%m-%d')}客流量将超过承载能力80%",
                "impact": "需要增加人员和资源应对客流高峰",
                "suggestion": "建议启动二级预案，增派工作人员，准备分流措施",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "forecast"
            })

        # 2. 天气预警（政府关注范围更大）
        if weather["condition"] in ["中雨", "大雨", "暴雨"]:
            alerts.append({
                "level": "critical",
                "title": f"强降雨天气预警（{weather['condition']}）",
                "message": f"当前{weather['condition']}，可能引发山洪、滑坡等次生灾害",
                "impact": "山区景区可能关闭，交通出行受影响",
                "suggestion": "建议提前发布出行提示，准备应急救援力量，必要时关闭危险区域",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "weather"
            })
        elif weather["condition"] == "雪":
            alerts.append({
                "level": "warning",
                "title": f"降雪天气预警（{weather['condition']}）",
                "message": f"当前{weather['condition']}，温度{weather['temperature']}℃",
                "impact": "道路湿滑结冰，景区交通受阻",
                "suggestion": "建议准备除雪设备，发布路况信息，提醒游客注意安全",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "weather"
            })

        # 3. 客流趋势预警
        current_factor = self.time_gen.get_combined_factor(weather["condition"])
        if current_factor > 1.4:
            alerts.append({
                "level": "warning",
                "title": "全省客流激增趋势",
                "message": f"当前综合客流系数{current_factor:.2f}，客流大幅增长",
                "impact": "热门景区可能面临较大接待压力",
                "suggestion": "建议加强重点景区客流监测，做好应急准备",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "trend"
            })
        elif current_factor < 0.7:
            alerts.append({
                "level": "info",
                "title": "全省客流偏低趋势",
                "message": f"当前综合客流系数{current_factor:.2f}，客流低于预期",
                "impact": "旅游收入可能受到影响",
                "suggestion": "建议分析原因，推出促销活动刺激旅游消费",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "trend"
            })

        # 4. 节假日旺季预警
        if self.time_gen.is_holiday_season():
            alerts.append({
                "level": "info",
                "title": "节假日旺季提醒",
                "message": "当前为旅游旺季，客流量持续高位",
                "impact": "需持续关注各景区接待情况",
                "suggestion": "建议加强市场监管，确保服务质量，维护游客权益",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "season"
            })

        # 5. 安全投诉预警
        complaints = self.generator._random_int(0, 15)
        if complaints > 10:
            alerts.append({
                "level": "warning",
                "title": f"游客投诉增多（今日{complaints}起）",
                "message": "今日游客投诉量超过警戒线",
                "impact": "可能影响旅游口碑和游客满意度",
                "suggestion": "建议立即核查投诉原因，优化服务质量",
                "time": datetime.now().strftime('%Y-%m-%d %H:%M'),
                "type": "complaint"
            })

        return alerts

    async def get_decision_report(
        self,
        report_type: str = "daily",
        date: Optional[str] = None
    ) -> dict:
        """获取决策报告"""
        report_date = date or datetime.now().strftime("%Y-%m-%d")

        return {
            "type": report_type,
            "date": report_date,
            "executive_summary": """
            今日全省旅游市场运行平稳，接待游客2341人次，环比增长8.7%。
            平遥古城、五台山等热门景区客流保持高位，需关注明日客流增长趋势。
            建议：加强重点景区客流监测，做好应急准备。
            """,
            "key_metrics": {
                "total_visitors": 2341,
                "visitor_growth": "+8.7%",
                "avg_satisfaction": 4.6,
                "safety_incidents": 0,
                "complaints": 3
            },
            "regional_performance": [
                {"region": "太原", "visitors": 567, "satisfaction": 4.7},
                {"region": "晋中", "visitors": 678, "satisfaction": 4.6},
                {"region": "大同", "visitors": 456, "satisfaction": 4.8}
            ],
            "recommendations": [
                "持续监测平遥古城客流，准备启动限流预案",
                "加强五台山天气预警，确保游客安全",
                "做好节假日客流高峰应对准备"
            ]
        }
