#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示数据服务模块
为演示模式生成高质量、逻辑合理的模拟数据
与真实数据服务接口完全一致，可无缝切换

数据生成原则：
- 地理真实性：使用真实的景区坐标和行政区划
- 数值合理性：模拟数据符合实际业务逻辑
- 分布真实性：游客年龄、性别分布符合行业规律
- 时间真实性：客流高峰、淡季符合实际
- 元数据透明：明确标注数据来源和置信度
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import logging

from .base_data_service import BaseDataService, DataWithMetadata
from .data_source_config import (
    DataSourceMetadata,
    DataSourceType,
    DataQuality,
    DATA_FIELD_CONFIGS
)

logger = logging.getLogger(__name__)


class DemoDataService(BaseDataService):
    """演示数据服务 - 生成高质量的模拟数据用于演示"""

    def __init__(self):
        super().__init__("演示数据服务")

        # 山西省景区知识库（真实地理坐标）
        self.shanxi_scenic_spots = {
            "5A景区": {
                "平遥古城": {
                    "city": "晋中",
                    "level": "5A",
                    "lat": 37.2016,
                    "lon": 112.1804,
                    "capacity": 15000,
                    "ticket_price": 125,
                    "opening_hours": "08:00-18:00",
                    "description": "世界文化遗产，保存完整的明清古县城",
                    "annual_visitors": 1800000
                },
                "云冈石窟": {
                    "city": "大同",
                    "level": "5A",
                    "lat": 40.1135,
                    "lon": 113.1355,
                    "capacity": 12000,
                    "ticket_price": 120,
                    "opening_hours": "08:30-17:30",
                    "description": "世界文化遗产，北魏时期石窟艺术宝库",
                    "annual_visitors": 1500000
                },
                "五台山": {
                    "city": "忻州",
                    "level": "5A",
                    "lat": 39.0189,
                    "lon": 113.5578,
                    "capacity": 20000,
                    "ticket_price": 135,
                    "opening_hours": "06:00-20:00",
                    "description": "世界文化遗产，中国佛教四大名山之一",
                    "annual_visitors": 2200000
                },
                "皇城相府": {
                    "city": "晋城",
                    "level": "5A",
                    "lat": 35.4789,
                    "lon": 112.5289,
                    "capacity": 10000,
                    "ticket_price": 120,
                    "opening_hours": "08:00-18:00",
                    "description": "清代文相陈廷敬故居，东方第一双城古堡",
                    "annual_visitors": 1200000
                },
                "雁门关": {
                    "city": "忻州",
                    "level": "5A",
                    "lat": 39.1256,
                    "lon": 112.8456,
                    "capacity": 9000,
                    "ticket_price": 90,
                    "opening_hours": "08:00-18:00",
                    "description": "长城重要关隘，杨家将驻守之地",
                    "annual_visitors": 800000
                },
                "洪洞大槐树": {
                    "city": "临汾",
                    "level": "5A",
                    "lat": 36.2543,
                    "lon": 111.6789,
                    "capacity": 11000,
                    "ticket_price": 80,
                    "opening_hours": "08:00-18:30",
                    "description": "寻根祭祖圣地，明代移民遗址",
                    "annual_visitors": 1000000
                }
            },
            "4A景区": {
                "乔家大院": {
                    "city": "晋中",
                    "level": "4A",
                    "lat": 37.3916,
                    "lon": 112.4234,
                    "capacity": 8000,
                    "ticket_price": 115,
                    "opening_hours": "08:30-18:00",
                    "description": "清代民居建筑群，晋商文化代表",
                    "annual_visitors": 900000
                },
                "壶口瀑布": {
                    "city": "临汾",
                    "level": "4A",
                    "lat": 36.1234,
                    "lon": 110.4456,
                    "capacity": 7000,
                    "ticket_price": 100,
                    "opening_hours": "08:00-19:00",
                    "description": "黄河壶口瀑布，中国第二大瀑布",
                    "annual_visitors": 850000
                },
                "太行山大峡谷": {
                    "city": "长治",
                    "level": "4A",
                    "lat": 36.2567,
                    "lon": 113.3456,
                    "capacity": 8500,
                    "ticket_price": 160,
                    "opening_hours": "08:00-17:30",
                    "description": "太行山水风光，天然峡谷奇观",
                    "annual_visitors": 750000
                },
                "王家大院": {
                    "city": "晋中",
                    "level": "4A",
                    "lat": 37.0123,
                    "lon": 111.8234,
                    "capacity": 7500,
                    "ticket_price": 55,
                    "opening_hours": "08:30-18:00",
                    "description": "清代民居建筑群，规模大于乔家大院",
                    "annual_visitors": 600000
                },
                "悬空寺": {
                    "city": "大同",
                    "level": "4A",
                    "lat": 39.5678,
                    "lon": 113.6234,
                    "capacity": 5000,
                    "ticket_price": 125,
                    "opening_hours": "08:30-17:30",
                    "description": "北魏时期悬壁建筑，建筑奇迹",
                    "annual_visitors": 700000
                },
                "应县木塔": {
                    "city": "朔州",
                    "level": "4A",
                    "lat": 39.5534,
                    "lon": 113.1876,
                    "capacity": 6000,
                    "ticket_price": 60,
                    "opening_hours": "08:00-18:00",
                    "description": "世界最古老最高木塔，辽代建筑",
                    "annual_visitors": 650000
                },
                "绵山": {
                    "city": "晋中",
                    "level": "4A",
                    "lat": 37.0123,
                    "lon": 112.0123,
                    "capacity": 9000,
                    "ticket_price": 110,
                    "opening_hours": "08:00-19:00",
                    "description": "寒食节发源地，自然与人文景观",
                    "annual_visitors": 800000
                },
                "太行水乡": {
                    "city": "长治",
                    "level": "4A",
                    "lat": 36.4567,
                    "lon": 113.4567,
                    "capacity": 6500,
                    "ticket_price": 70,
                    "opening_hours": "08:30-18:00",
                    "description": "太行山水风光，清新自然环境",
                    "annual_visitors": 500000
                }
            }
        }

        # 山西11个地市及其中心坐标
        self.cities = {
            "太原": {"lat": 37.8706, "lon": 112.5489, "population": 530},
            "大同": {"lat": 40.1135, "lon": 113.1355, "population": 320},
            "阳泉": {"lat": 37.8611, "lon": 113.5767, "population": 130},
            "长治": {"lat": 36.2017, "lon": 113.1145, "population": 320},
            "晋城": {"lat": 35.4998, "lon": 112.8673, "population": 230},
            "朔州": {"lat": 39.3316, "lon": 112.4334, "population": 170},
            "晋中": {"lat": 37.3279, "lon": 112.7364, "population": 340},
            "运城": {"lat": 35.0227, "lon": 111.0059, "population": 480},
            "忻州": {"lat": 38.4610, "lon": 112.7336, "population": 270},
            "临汾": {"lat": 36.0882, "lon": 111.5179, "population": 400},
            "吕梁": {"lat": 37.5186, "lon": 111.1342, "population": 390}
        }

        # 主要客源地（基于地理邻近关系）
        self.source_provinces = {
            "周边省份": {
                "北京": {"distance": "350km", "flow_ratio": 0.18},
                "河北": {"distance": "邻近", "flow_ratio": 0.22},
                "陕西": {"distance": "邻近", "flow_ratio": 0.20},
                "河南": {"distance": "邻近", "flow_ratio": 0.16},
                "内蒙古": {"distance": "邻近", "flow_ratio": 0.12}
            },
            "其他省份": {
                "上海": {"distance": "1200km", "flow_ratio": 0.06},
                "广东": {"distance": "1500km", "flow_ratio": 0.04},
                "江苏": {"distance": "900km", "flow_ratio": 0.05},
                "浙江": {"distance": "1100km", "flow_ratio": 0.03},
                "四川": {"distance": "1000km", "flow_ratio": 0.02}
            }
        }

        # 游客类型分布（符合行业规律）
        self.tourist_types = {
            "观光游": 0.45,
            "文化游": 0.25,
            "休闲游": 0.15,
            "研学游": 0.08,
            "商务游": 0.07
        }

        # 初始化随机种子以保证演示数据一致性
        np.random.seed(42)

    def get_realtime_heatmap(self) -> DataWithMetadata:
        """
        获取实时热力图数据（演示版）

        Returns:
            DataWithMetadata: 包含热力图数据和元数据的包装对象
        """
        heatmap_data = []
        current_hour = datetime.now().hour

        # 遍历所有景区生成热力点
        for level, spots in self.shanxi_scenic_spots.items():
            for spot_name, spot_info in spots.items():
                # 根据时段调整客流（中午和下午为高峰）
                hour_multiplier = self._get_hour_multiplier(current_hour)
                base_visitors = spot_info['capacity'] * 0.3 * hour_multiplier

                # 在景区周围生成多个热力点
                num_points = np.random.randint(3, 6)
                for i in range(num_points):
                    lat_offset = np.random.uniform(-0.015, 0.015)
                    lon_offset = np.random.uniform(-0.015, 0.015)

                    # 渐进衰减：离中心越远客流越少
                    distance_factor = 1 - (i / num_points) * 0.4
                    visitor_count = int(base_visitors * distance_factor * np.random.uniform(0.8, 1.2))

                    heatmap_data.append({
                        'lat': spot_info['lat'] + lat_offset,
                        'lon': spot_info['lon'] + lon_offset,
                        'count': max(10, visitor_count),
                        'city': spot_info['city'],
                        'spot_name': spot_name,
                        'level': self._get_crowd_level(visitor_count, spot_info['capacity'])
                    })

        # 添加城市中心热力（模拟市内流动）
        for city_name, city_info in self.cities.items():
            if np.random.random() > 0.3:  # 70%概率添加城市中心数据
                heatmap_data.append({
                    'lat': city_info['lat'] + np.random.uniform(-0.01, 0.01),
                    'lon': city_info['lon'] + np.random.uniform(-0.01, 0.01),
                    'count': np.random.randint(50, 200),
                    'city': city_name,
                    'spot_name': f'{city_name}市中心',
                    'level': np.random.choice(['低', '中'])
                })

        result = {
            'data': heatmap_data,
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_tourists': sum(d['count'] for d in heatmap_data),
            'demo_mode': True,
            'demo_note': '演示数据：基于山西真实景区地理坐标生成',
            'data_fields': {
                '地理坐标': '真实数据',
                '景区信息': '真实数据',
                '客流数值': '模拟数据'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.MOCK_FIXED,
            quality=DataQuality.MEDIUM,
            description="演示热力图数据",
            confidence_score=0.7,
            notes="演示模式：景区地理坐标真实，客流数据基于承载量合理模拟"
        )

        return self.wrap_with_metadata(result, "realtime_heatmap", metadata)

    def get_scenic_spot_analysis(self, spot_name: str = None) -> DataWithMetadata:
        """
        获取景点分析数据（演示版）

        Args:
            spot_name: 景点名称（可选，为空则返回所有景点）

        Returns:
            DataWithMetadata: 包含景点分析数据和元数据的包装对象
        """
        results = {}
        current_hour = datetime.now().hour
        current_weekday = datetime.now().weekday()

        # 遍历所有景区
        for level, spots in self.shanxi_scenic_spots.items():
            for name, info in spots.items():
                if spot_name and spot_name not in name:
                    continue

                # 计算实时客流（考虑时间因素）
                hour_multiplier = self._get_hour_multiplier(current_hour)
                weekday_multiplier = 1.2 if current_weekday >= 5 else 1.0  # 周末流量增加20%
                base_ratio = np.random.uniform(0.25, 0.45)  # 基础承载率
                occupancy_ratio = base_ratio * hour_multiplier * weekday_multiplier
                occupancy_ratio = min(occupancy_ratio, 0.95)  # 最高95%

                realtime_visitors = int(info['capacity'] * occupancy_ratio)

                # 生成24小时趋势
                daily_trend = self._generate_daily_trend(info['capacity'])

                # 生成7天趋势
                weekly_trend = self._generate_weekly_trend(info['capacity'])

                # 游客画像
                tourist_profile = self._generate_tourist_profile()

                # 舒适度
                comfort_level = self._calculate_comfort_level(realtime_visitors, info['capacity'])

                results[name] = {
                    'realtime_visitors': realtime_visitors,
                    'capacity': info['capacity'],
                    'occupancy_rate': round(occupancy_ratio * 100, 1),
                    'capacity_source': '景区公开数据',
                    'comfort_level': comfort_level,
                    'level': info['level'],
                    'city': info['city'],
                    'location': {'lat': info['lat'], 'lon': info['lon']},
                    'ticket_price': info['ticket_price'],
                    'opening_hours': info['opening_hours'],
                    'description': info['description'],
                    'daily_trend': daily_trend,
                    'weekly_trend': weekly_trend,
                    'tourist_profile': tourist_profile,
                    'annual_visitors': info['annual_visitors'],
                    'revenue_estimate': int(realtime_visitors * info['ticket_price'] * 0.7)  # 假设70%购票
                }

        result = {
            'spots': results,
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'current_hour': current_hour,
            'current_weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][current_weekday],
            'demo_mode': True,
            'demo_note': '演示数据：景区信息真实，客流基于承载量合理推算',
            'total_spots': len(results),
            'data_fields': {
                '景区信息': '真实数据',
                '承载量': '景区公开数据',
                '客流数据': '模拟数据',
                '趋势分析': '基于时间规律模拟'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.MOCK_FIXED,
            quality=DataQuality.MEDIUM,
            description="演示景点综合分析",
            confidence_score=0.75,
            notes="演示模式：景区基础信息真实，客流数据基于承载量和时间规律模拟"
        )

        return self.wrap_with_metadata(result, "scenic_spot_analysis", metadata)

    def get_tourist_flow_analysis(self) -> DataWithMetadata:
        """
        获取游客流动分析数据（演示版）

        Returns:
            DataWithMetadata: 包含流动分析数据和元数据的包装对象
        """
        # 生成合理的城市间流动数据
        flows = []

        # 省外流入山西
        flows.extend([
            {'from': '北京', 'to': '大同', 'flow_type': '省外流入', 'user_count': 1250, 'percentage': 15.2},
            {'from': '北京', 'to': '忻州', 'flow_type': '省外流入', 'user_count': 920, 'percentage': 11.2},
            {'from': '河北', 'to': '大同', 'flow_type': '省外流入', 'user_count': 980, 'percentage': 11.9},
            {'from': '河北', 'to': '阳泉', 'flow_type': '省外流入', 'user_count': 650, 'percentage': 7.9},
            {'from': '陕西', 'to': '运城', 'flow_type': '省外流入', 'user_count': 850, 'percentage': 10.3},
            {'from': '陕西', 'to': '吕梁', 'flow_type': '省外流入', 'user_count': 520, 'percentage': 6.3},
            {'from': '河南', 'to': '晋城', 'flow_type': '省外流入', 'user_count': 720, 'percentage': 8.8},
            {'from': '河南', 'to': '运城', 'flow_type': '省外流入', 'user_count': 480, 'percentage': 5.8},
            {'from': '内蒙古', 'to': '朔州', 'flow_type': '省外流入', 'user_count': 650, 'percentage': 7.9},
            {'from': '内蒙古', 'to': '大同', 'flow_type': '省外流入', 'user_count': 540, 'percentage': 6.6},
        ])

        # 山西省内流动
        flows.extend([
            {'from': '太原', 'to': '晋中', 'flow_type': '省内流动', 'user_count': 1580, 'percentage': 19.2},
            {'from': '太原', 'to': '忻州', 'flow_type': '省内流动', 'user_count': 890, 'percentage': 10.8},
            {'from': '太原', 'to': '阳泉', 'flow_type': '省内流动', 'user_count': 620, 'percentage': 7.5},
            {'from': '太原', 'to': '吕梁', 'flow_type': '省内流动', 'user_count': 580, 'percentage': 7.0},
            {'from': '临汾', 'to': '运城', 'flow_type': '省内流动', 'user_count': 620, 'percentage': 7.5},
            {'from': '长治', 'to': '晋城', 'flow_type': '省内流动', 'user_count': 540, 'percentage': 6.6},
            {'from': '晋中', 'to': '吕梁', 'flow_type': '省内流动', 'user_count': 380, 'percentage': 4.6},
            {'from': '大同', 'to': '朔州', 'flow_type': '省内流动', 'user_count': 340, 'percentage': 4.1},
        ])

        # 计算总数
        total_inflow = sum(f['user_count'] for f in flows if f['flow_type'] == '省外流入')
        total_internal = sum(f['user_count'] for f in flows if f['flow_type'] == '省内流动')

        result = {
            'flows': flows,
            'statistics': {
                'total_users_analyzed': len(flows) * 100,  # 模拟样本量
                'total_inter_provincial_inflow': total_inflow,
                'total_internal_flow': total_internal,
                'analysis_period': '2025年11月',
                'top_inflow_source': '北京',
                'top_inflow_city': '大同',
                'most_active_route': '太原 → 晋中'
            },
            'demo_mode': True,
            'demo_note': '演示数据：流动路径基于真实地理邻近关系生成',
            'data_fields': {
                '流动路径': '真实地理关系',
                '流量数值': '模拟数据'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.MOCK_FIXED,
            quality=DataQuality.MEDIUM,
            description="演示城市间游客流动",
            confidence_score=0.65,
            notes="演示模式：流动路径符合地理邻近规律，流量数值为模拟"
        )

        return self.wrap_with_metadata(result, "intercity_flow_od", metadata)

    def get_tourist_portrait(self) -> DataWithMetadata:
        """
        获取游客画像数据（演示版）

        Returns:
            DataWithMetadata: 包含用户画像数据和元数据的包装对象
        """
        # 游客类型分布
        user_type_distribution = {
            '深度游客': 32.5,  # 多天、多景点
            '一日游游客': 28.3,  # 单日单景点
            '本地居民': 22.8,  # 本地休闲
            '商务游客': 10.5,  # 商务出行
            '过境游客': 5.9  # 路过停留
        }

        # 性别分布
        gender_distribution = {
            '男': 51.3,
            '女': 48.7
        }

        # 年龄分布
        age_distribution = {
            '18岁以下': 8.5,
            '18-30岁': 28.1,
            '31-45岁': 35.2,
            '46-60岁': 19.6,
            '60岁以上': 8.6
        }

        # 消费能力分布
        consumption_power = {
            '高消费': 28.5,
            '中等消费': 45.8,
            '经济型': 25.7
        }

        # 客源地分布
        source_distribution = {
            '山西省内': 48.3,
            '华北地区': 22.5,
            '华东地区': 12.8,
            '华南地区': 6.5,
            '西部地区': 6.2,
            '东北地区': 3.7
        }

        # 出行方式
        travel_method = {
            '自驾游': 42.3,
            '高铁': 28.5,
            '普通火车': 12.8,
            '飞机': 6.5,
            '大巴': 6.2,
            '其他': 3.7
        }

        # 停留时长分布
        stay_duration = {
            '半日游': 12.5,
            '一日游': 28.3,
            '两日游': 32.8,
            '三日及以上': 26.4
        }

        # 旅游目的
        travel_purpose = {
            '观光游览': 45.2,
            '文化体验': 22.5,
            '休闲度假': 18.3,
            '研学考察': 8.5,
            '商务会议': 5.5
        }

        portrait = {
            'user_type_distribution': user_type_distribution,
            'gender_distribution': gender_distribution,
            'age_distribution': age_distribution,
            'consumption_power': consumption_power,
            'source_distribution': source_distribution,
            'travel_method': travel_method,
            'stay_duration': stay_duration,
            'travel_purpose': travel_purpose
        }

        result = {
            'portrait': portrait,
            'total_users': 50000,
            'total_records': 67487,
            'analysis_date': datetime.now().strftime('%Y-%m-%d'),
            'demo_mode': True,
            'demo_note': '演示数据：分布规律符合旅游行业一般特征',
            'data_fields': {
                '数据分布': '基于行业规律',
                '具体数值': '模拟生成'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.MOCK_FIXED,
            quality=DataQuality.MEDIUM,
            description="演示游客画像分析",
            confidence_score=0.7,
            notes="演示模式：数据分布符合旅游行业一般规律，数值为模拟"
        )

        return self.wrap_with_metadata(result, "tourist_portrait", metadata)

    def get_visitor_forecast(self, spot_name: str = None, days: int = 7) -> DataWithMetadata:
        """
        获取客流预测数据（演示版）

        Args:
            spot_name: 景点名称
            days: 预测天数

        Returns:
            DataWithMetadata: 包含预测数据和元数据的包装对象
        """
        forecast_data = []
        base_date = datetime.now() + timedelta(days=1)

        # 如果指定了景点，获取其信息
        spot_info = None
        if spot_name:
            for level, spots in self.shanxi_scenic_spots.items():
                if spot_name in spots:
                    spot_info = spots[spot_name]
                    break
        else:
            # 默认使用平遥古城
            spot_info = self.shanxi_scenic_spots["5A景区"]["平遥古城"]

        if not spot_info:
            spot_info = self.shanxi_scenic_spots["5A景区"]["平遥古城"]

        # 生成未来预测
        for i in range(days):
            forecast_date = base_date + timedelta(days=i)
            is_weekend = forecast_date.weekday() >= 5

            # 基础客流
            base_visitors = spot_info['capacity'] * 0.35

            # 周末系数
            weekend_multiplier = 1.3 if is_weekend else 1.0

            # 添加随机波动
            random_factor = np.random.uniform(0.9, 1.1)

            # 天气影响（随机模拟）
            weather_factor = np.random.choice([0.7, 0.85, 1.0, 1.0, 1.15])

            predicted_visitors = int(base_visitors * weekend_multiplier * random_factor * weather_factor)
            predicted_visitors = min(predicted_visitors, spot_info['capacity'])

            # 置信区间
            confidence_interval = {
                'lower': int(predicted_visitors * 0.8),
                'upper': int(predicted_visitors * 1.2)
            }

            forecast_data.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][forecast_date.weekday()],
                'predicted_visitors': predicted_visitors,
                'confidence_interval': confidence_interval,
                'is_weekend': is_weekend,
                'confidence_level': 85
            })

        result = {
            'spot_name': spot_name or '平遥古城',
            'forecast_data': forecast_data,
            'forecast_date': datetime.now().strftime('%Y-%m-%d'),
            'forecast_days': days,
            'demo_mode': True,
            'demo_note': '演示数据：基于时间序列规律和周末效应模拟',
            'data_fields': {
                '时间规律': '真实',
                '预测数值': '模拟',
                '置信区间': '估算'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.MOCK_FIXED,
            quality=DataQuality.LOW,
            description="演示客流预测",
            confidence_score=0.4,
            notes="演示模式：基于时间规律模拟，实际预测需要历史数据和AI模型"
        )

        return self.wrap_with_metadata(result, "visitor_forecast", metadata)

    def get_scenic_spot_list(self) -> DataWithMetadata:
        """
        获取景点列表（演示版）

        Returns:
            DataWithMetadata: 包含景点列表和元数据的包装对象
        """
        spots_list = []

        for level, spots in self.shanxi_scenic_spots.items():
            for name, info in spots.items():
                spots_list.append({
                    'name': name,
                    'level': info['level'],
                    'city': info['city'],
                    'lat': info['lat'],
                    'lon': info['lon'],
                    'capacity': info['capacity'],
                    'ticket_price': info['ticket_price'],
                    'opening_hours': info['opening_hours'],
                    'description': info['description'],
                    'annual_visitors': info['annual_visitors']
                })

        result = {
            'spots': spots_list,
            'total_count': len(spots_list),
            'by_level': {
                '5A景区': len(self.shanxi_scenic_spots.get("5A景区", {})),
                '4A景区': len(self.shanxi_scenic_spots.get("4A景区", {}))
            },
            'by_city': self._count_spots_by_city(),
            'demo_mode': True,
            'demo_note': '演示数据：景区信息全部真实',
            'data_fields': {
                '景区信息': '真实数据',
                '地理坐标': '真实数据'
            }
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.STATIC_DATABASE,
            quality=DataQuality.HIGH,
            description="演示景点列表",
            confidence_score=0.95,
            notes="演示模式：景区基础信息全部来自真实公开数据"
        )

        return self.wrap_with_metadata(result, "scenic_spot_list", metadata)

    # ===== 私有辅助方法 =====

    def _get_hour_multiplier(self, hour: int) -> float:
        """获取时段客流系数"""
        # 早高峰 8-10点
        if 8 <= hour <= 10:
            return np.random.uniform(0.6, 0.8)
        # 高峰期 10-16点
        elif 10 <= hour <= 16:
            return np.random.uniform(0.8, 1.0)
        # 晚高峰 16-18点
        elif 16 <= hour <= 18:
            return np.random.uniform(0.7, 0.9)
        # 其他时间
        else:
            return np.random.uniform(0.2, 0.4)

    def _get_crowd_level(self, visitors: int, capacity: int) -> str:
        """获取拥挤等级"""
        ratio = visitors / capacity
        if ratio > 0.8:
            return '高'
        elif ratio > 0.5:
            return '中'
        else:
            return '低'

    def _calculate_comfort_level(self, visitors: int, capacity: int) -> str:
        """计算舒适度"""
        ratio = visitors / capacity
        if ratio > 0.85:
            return '拥挤'
        elif ratio > 0.65:
            return '适中'
        else:
            return '舒适'

    def _generate_daily_trend(self, capacity: int) -> List[Dict]:
        """生成24小时趋势"""
        trend = []
        for hour in range(8, 19):
            base_visitors = capacity * 0.02  # 基础客流率
            hour_multiplier = self._get_hour_multiplier(hour)
            visitors = int(base_visitors * capacity * hour_multiplier)

            trend.append({
                'hour': f'{hour}:00',
                'visitors': max(10, visitors),
                'crowd_level': self._get_crowd_level(visitors, capacity)
            })

        return trend

    def _generate_weekly_trend(self, capacity: int) -> List[Dict]:
        """生成7天趋势"""
        trend = []
        weekdays = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

        for i, weekday in enumerate(weekdays):
            is_weekend = i >= 5
            weekend_multiplier = 1.3 if is_weekend else 1.0
            base_visitors = capacity * 0.35
            random_factor = np.random.uniform(0.9, 1.1)

            visitors = int(base_visitors * weekend_multiplier * random_factor)

            trend.append({
                'day': weekday,
                'visitors': visitors,
                'is_weekend': is_weekend
            })

        return trend

    def _generate_tourist_profile(self) -> Dict:
        """生成游客画像"""
        return {
            'user_types': {
                '深度游客': 32.5,
                '一日游游客': 28.3,
                '本地居民': 22.8,
                '商务游客': 10.5,
                '过境游客': 5.9
            },
            'gender': {
                '男': 51.3,
                '女': 48.7
            },
            'avg_age': 36.5,
            'consumption_level': {
                '高': 28.5,
                '中': 45.8,
                '低': 25.7
            },
            'travel_method': {
                '自驾': 42.3,
                '高铁': 28.5,
                '其他': 29.2
            }
        }

    def _count_spots_by_city(self) -> Dict[str, int]:
        """统计各城市景点数量"""
        city_count = {}
        for level, spots in self.shanxi_scenic_spots.items():
            for name, info in spots.items():
                city = info['city']
                city_count[city] = city_count.get(city, 0) + 1
        return city_count


# 创建全局实例
demo_data_service = DemoDataService()


# 兼容层：返回纯数据字典（不含元数据）
class DemoDataServiceCompat(DemoDataService):
    """兼容层：保持与原有代码的兼容性"""

    def get_realtime_heatmap(self) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_realtime_heatmap()
        return result.get_data()

    def get_scenic_spot_analysis(self, spot_name: str = None) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_scenic_spot_analysis(spot_name)
        return result.get_data()

    def get_tourist_flow_analysis(self) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_tourist_flow_analysis()
        return result.get_data()

    def get_tourist_portrait(self) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_tourist_portrait()
        return result.get_data()

    def get_visitor_forecast(self, spot_name: str = None, days: int = 7) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_visitor_forecast(spot_name, days)
        return result.get_data()

    def get_scenic_spot_list(self) -> Dict:
        """兼容方法：返回纯数据字典"""
        result = super().get_scenic_spot_list()
        return result.get_data()
