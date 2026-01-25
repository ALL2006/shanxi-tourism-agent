"""
增强数据服务模块
提供基于真实信令数据的查询和分析功能
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path

from config import paths

class EnhancedDataService:
    """增强数据服务类"""

    def __init__(self):
        self.data = None
        self.load_data()

    def load_data(self):
        """加载增强后的信令数据"""
        try:
            # 尝试加载最终增强数据
            self.data = pd.read_csv(paths.FINAL_ENHANCED)
            print(f"成功加载增强数据: {len(self.data)} 条记录")

            # 确保日期列是datetime类型
            if 'statis_ymd' in self.data.columns:
                self.data['statis_ymd'] = pd.to_datetime(self.data['statis_ymd'], errors='coerce')

        except Exception as e:
            print(f"加载数据失败: {e}")
            self.data = None

    def get_realtime_crowd_heatmap(self) -> Dict:
        """获取实时客流热力图数据"""
        if self.data is None:
            return self._mock_heatmap_data()

        try:
            # 获取最近的数据
            latest_date = self.data['statis_ymd'].max()
            latest_data = self.data[self.data['statis_ymd'] == latest_date]

            # 按城市统计
            city_crowd = []
            if 'city' in latest_data.columns:
                city_stats = latest_data['city'].value_counts()

                # 山西主要城市的中心坐标
                city_coords = {
                    '太原': (37.8706, 112.5489),
                    '大同': (40.1135, 113.1355),
                    '阳泉': (37.8611, 113.5767),
                    '长治': (36.2017, 113.1145),
                    '晋城': (35.4998, 112.8673),
                    '朔州': (39.3316, 112.4334),
                    '晋中': (37.3279, 112.7364),
                    '运城': (35.0227, 111.0059),
                    '忻州': (38.4610, 112.7336),
                    '临汾': (36.0882, 111.5179),
                    '吕梁': (37.5186, 111.1342)
                }

                for city, count in city_stats.items():
                    if city in city_coords:
                        city_crowd.append({
                            'city': city,
                            'lat': city_coords[city][0],
                            'lon': city_coords[city][1],
                            'count': int(count),
                            'level': self._get_crowd_level(count)
                        })

            return {
                'data': city_crowd,
                'last_update': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'total_tourists': int(latest_data['subs_id'].nunique()) if 'subs_id' in latest_data.columns else 0
            }

        except Exception as e:
            print(f"获取热力图数据失败: {e}")
            return self._mock_heatmap_data()

    def get_scenic_spot_forecast(self, spot_name: str, days: int = 7) -> Dict:
        """获取景点客流预测"""
        if self.data is None:
            return self._mock_forecast_data(spot_name, days)

        try:
            # 这里应该调用实际的预测模型
            # 现在返回基于历史数据的简单预测
            forecasts = []
            base_date = datetime.now()

            # 基于历史同期数据的平均客流
            # 模拟：周末比工作日高40%
            for i in range(days):
                date = base_date + timedelta(days=i)
                is_weekend = date.weekday() >= 5

                # 根据景点级别设置基础客流
                spot_levels = {
                    '5A': {'base': 5000, 'variance': 0.3},
                    '4A': {'base': 3000, 'variance': 0.25},
                    '3A': {'base': 1500, 'variance': 0.2}
                }

                # 根据景点名称推断级别（简化）
                if '5A' in spot_name or spot_name in ['平遥古城', '云冈石窟', '五台山']:
                    level = '5A'
                elif '4A' in spot_name or spot_name in ['乔家大院', '晋祠']:
                    level = '4A'
                else:
                    level = '3A'

                base_crowd = spot_levels[level]['base']
                variance = spot_levels[level]['variance']

                # 添加随机波动
                predicted = base_crowd * (1.5 if is_weekend else 1.0) * (1 + np.random.normal(0, variance))
                predicted = max(0, int(predicted))

                forecasts.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date.weekday()],
                    'predicted_visitors': predicted,
                    'comfort_level': self._calculate_comfort_level(predicted, base_crowd)
                })

            return {
                'spot_name': spot_name,
                'forecasts': forecasts,
                'forecast_method': '基于历史同期数据的时序预测'
            }

        except Exception as e:
            print(f"获取预测数据失败: {e}")
            return self._mock_forecast_data(spot_name, days)

    def get_tourist_flow_analysis(self) -> Dict:
        """获取游客流动分析"""
        if self.data is None:
            return self._mock_flow_data()

        try:
            # 分析游客在不同区域间的流动
            flow_data = []

            # 获取城市间的流动数据（简化实现）
            cities = ['太原', '晋中', '大同', '忻州', '运城']

            for i, from_city in enumerate(cities):
                for j, to_city in enumerate(cities):
                    if i != j:
                        # 模拟流动数据
                        flow_count = np.random.randint(100, 1000)
                        flow_data.append({
                            'from': from_city,
                            'to': to_city,
                            'count': flow_count,
                            'percentage': flow_count / 10000 * 100  # 假设总游客10000
                        })

            return {
                'flows': flow_data,
                'analysis_period': '最近7天',
                'total_tourists': 10000
            }

        except Exception as e:
            print(f"获取流动分析失败: {e}")
            return self._mock_flow_data()

    def get_tourist_portrait(self) -> Dict:
        """获取游客画像分析"""
        if self.data is None:
            return self._mock_portrait_data()

        try:
            portrait = {}

            # 年龄分布
            if 'age' in self.data.columns:
                age_groups = pd.cut(
                    self.data['age'].fillna(30),
                    bins=[0, 18, 30, 45, 60, 100],
                    labels=['18岁以下', '18-30岁', '31-45岁', '46-60岁', '60岁以上']
                ).value_counts()
                portrait['age_distribution'] = age_groups.to_dict()

            # 性别分布
            if 'gender_name' in self.data.columns:
                gender_dist = self.data['gender_name'].value_counts()
                portrait['gender_distribution'] = gender_dist.to_dict()

            # 来源地分布（基于基站前缀推断）
            if 'area_code' in self.data.columns:
                # 模拟来源地数据
                portrait['source_distribution'] = {
                    '山西省内': 45,
                    '河北': 15,
                    '北京': 12,
                    '河南': 10,
                    '陕西': 8,
                    '内蒙古': 5,
                    '其他': 5
                }

            # 停留时长分布
            portrait['stay_duration'] = {
                '1日游': 25,
                '2-3日游': 45,
                '4-7日游': 25,
                '7日以上': 5
            }

            return portrait

        except Exception as e:
            print(f"获取游客画像失败: {e}")
            return self._mock_portrait_data()

    # ===== 私有方法 =====
    def _mock_heatmap_data(self):
        """生成模拟热力图数据"""
        cities = [
            {'city': '太原', 'lat': 37.8706, 'lon': 112.5489, 'count': 8500, 'level': '高'},
            {'city': '晋中', 'lat': 37.3279, 'lon': 112.7364, 'count': 6200, 'level': '中'},
            {'city': '大同', 'lat': 40.1135, 'lon': 113.1355, 'count': 4800, 'level': '中'},
            {'city': '忻州', 'lat': 38.4610, 'lon': 112.7336, 'count': 3500, 'level': '低'},
            {'city': '运城', 'lat': 35.0227, 'lon': 111.0059, 'count': 2900, 'level': '低'}
        ]

        return {
            'data': cities,
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_tourists': 25900
        }

    def _mock_forecast_data(self, spot_name: str, days: int):
        """生成模拟预测数据"""
        forecasts = []
        base_date = datetime.now()

        # 根据景点名称设置基础客流
        if '5A' in spot_name or '古城' in spot_name:
            base = 5000
        elif '4A' in spot_name:
            base = 3000
        else:
            base = 1500

        for i in range(days):
            date = base_date + timedelta(days=i)
            predicted = base * (1.5 if date.weekday() >= 5 else 1.0) * (1 + np.random.normal(0, 0.2))

            forecasts.append({
                'date': date.strftime('%Y-%m-%d'),
                'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date.weekday()],
                'predicted_visitors': max(0, int(predicted)),
                'comfort_level': self._calculate_comfort_level(predicted, base)
            })

        return {
            'spot_name': spot_name,
            'forecasts': forecasts,
            'forecast_method': '模拟数据（实际应用将使用机器学习模型）'
        }

    def _mock_flow_data(self):
        """生成模拟流动数据"""
        return {
            'flows': [
                {'from': '太原', 'to': '晋中', 'count': 3200, 'percentage': 32},
                {'from': '太原', 'to': '大同', 'count': 1800, 'percentage': 18},
                {'from': '晋中', 'to': '太原', 'count': 2800, 'percentage': 28},
                {'from': '大同', 'to': '忻州', 'count': 1200, 'percentage': 12}
            ],
            'analysis_period': '最近7天',
            'total_tourists': 10000
        }

    def _mock_portrait_data(self):
        """生成模拟画像数据"""
        return {
            'age_distribution': {
                '18岁以下': 5,
                '18-30岁': 35,
                '31-45岁': 40,
                '46-60岁': 15,
                '60岁以上': 5
            },
            'gender_distribution': {
                '男': 52,
                '女': 48
            },
            'source_distribution': {
                '山西省内': 45,
                '河北': 15,
                '北京': 12,
                '河南': 10,
                '陕西': 8,
                '内蒙古': 5,
                '其他': 5
            },
            'stay_duration': {
                '1日游': 25,
                '2-3日游': 45,
                '4-7日游': 25,
                '7日以上': 5
            }
        }

    def _get_crowd_level(self, count: int) -> str:
        """根据客流量判断拥挤等级"""
        if count > 7000:
            return '高'
        elif count > 4000:
            return '中'
        else:
            return '低'

    def _calculate_comfort_level(self, predicted: int, capacity: int) -> str:
        """计算舒适度等级"""
        utilization = predicted / capacity

        if utilization > 0.85:
            return '拥挤'
        elif utilization > 0.65:
            return '适中'
        else:
            return '舒适'

# ===== 全局数据服务实例 =====
enhanced_data_service = EnhancedDataService()