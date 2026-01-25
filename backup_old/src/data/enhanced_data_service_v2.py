"""
增强数据服务模块 v2
提供基于真实信令数据的查询和分析功能
支持数据源元数据跟踪和友好提示
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path

from config import paths
from .base_data_service import BaseDataService, DataWithMetadata
from .data_source_config import (
    DataSourceMetadata,
    DataSourceType,
    DataQuality,
    DATA_FIELD_CONFIGS
)


class EnhancedDataServiceV2(BaseDataService):
    """增强数据服务类 v2 - 支持元数据跟踪"""

    def __init__(self):
        super().__init__("增强数据服务")
        self.data = None
        self.load_data()

    def load_data(self):
        """加载增强后的信令数据"""
        try:
            # 尝试加载最终增强数据
            self.data = pd.read_csv(paths.FINAL_ENHANCED)
            print(f"✅ 成功加载增强数据: {len(self.data):,} 条记录")

            # 确保日期列是datetime类型
            if 'statis_ymd' in self.data.columns:
                self.data['statis_ymd'] = pd.to_datetime(self.data['statis_ymd'], errors='coerce')

        except Exception as e:
            print(f"❌ 加载数据失败: {e}")
            self.data = None

    def get_realtime_crowd_heatmap(self) -> DataWithMetadata:
        """
        获取实时客流热力图数据

        Returns:
            DataWithMetadata: 包含数据和元数据的包装对象
        """
        if self.data is None:
            mock_data = self._mock_heatmap_data()
            metadata = DataSourceMetadata(
                source_type=DataSourceType.MOCK_FIXED,
                quality=DataQuality.LOW,
                description="模拟热力图数据",
                notes="数据文件不存在，返回模拟数据"
            )
            return self.wrap_with_metadata(mock_data, "realtime_heatmap", metadata)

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

            result = {
                'data': city_crowd,
                'last_update': latest_date.strftime('%Y-%m-%d %H:%M:%S'),
                'total_tourists': int(latest_data['subs_id'].nunique()) if 'subs_id' in latest_data.columns else 0
            }

            # 真实数据元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.HIGH,
                description="实时客流热力图",
                confidence_score=0.9,
                notes="基于信令数据实时统计"
            )

            return self.wrap_with_metadata(result, "realtime_heatmap", metadata)

        except Exception as e:
            print(f"❌ 获取热力图数据失败: {e}")
            mock_data = self._mock_heatmap_data()
            metadata = DataSourceMetadata(
                source_type=DataSourceType.MOCK_FIXED,
                quality=DataQuality.LOW,
                description="模拟热力图数据（异常回退）",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(mock_data, "realtime_heatmap", metadata)

    def get_scenic_spot_forecast(self, spot_name: str, days: int = 7) -> DataWithMetadata:
        """
        获取景点客流预测

        ⚠️ 警告：当前使用随机模拟数据，需要历史数据+时序模型

        Returns:
            DataWithMetadata: 包含预测数据和元数据的包装对象
        """
        if self.data is None:
            mock_data = self._mock_forecast_data(spot_name, days)
            # 使用配置的元数据
            metadata = DATA_FIELD_CONFIGS.get("visitor_forecast", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description="模拟客流预测数据",
                confidence_score=0.1,
                notes="当前：随机数+周末系数；需要：历史数据+时序预测模型"
            ))
            return self.wrap_with_metadata(mock_data, "visitor_forecast", metadata)

        try:
            # 🔴 这里应该调用实际的预测模型
            # 当前使用基于历史数据的简单预测（模拟）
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

                # 🔴 添加随机波动
                predicted = base_crowd * (1.5 if is_weekend else 1.0) * (1 + np.random.normal(0, variance))
                predicted = max(0, int(predicted))

                forecasts.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date.weekday()],
                    'predicted_visitors': predicted,
                    'comfort_level': self._calculate_comfort_level(predicted, base_crowd)
                })

            result = {
                'spot_name': spot_name,
                'forecasts': forecasts,
                'forecast_method': '模拟数据（实际应用将使用时序预测模型）',
                'is_simulated': True  # 标记为模拟数据
            }

            # 使用配置的元数据（标记为模拟数据）
            metadata = DATA_FIELD_CONFIGS.get("visitor_forecast", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description=f"{spot_name}客流预测",
                confidence_score=0.1,
                notes="⚠️ 当前使用随机数生成预测；需要：历史客流数据+ARIMA/LSTM模型"
            ))

            return self.wrap_with_metadata(result, "visitor_forecast", metadata)

        except Exception as e:
            print(f"❌ 获取预测数据失败: {e}")
            mock_data = self._mock_forecast_data(spot_name, days)
            metadata = DATA_FIELD_CONFIGS.get("visitor_forecast", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description="模拟客流预测数据（异常回退）",
                notes=f"处理异常: {str(e)}"
            ))
            return self.wrap_with_metadata(mock_data, "visitor_forecast", metadata)

    def get_tourist_flow_analysis(self) -> DataWithMetadata:
        """
        获取游客流动分析

        ⚠️ 警告：当前使用随机模拟数据，需要用户移动轨迹分析

        Returns:
            DataWithMetadata: 包含流动数据和元数据的包装对象
        """
        if self.data is None:
            mock_data = self._mock_flow_data()
            metadata = DATA_FIELD_CONFIGS.get("intercity_flow_od", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description="模拟流动数据",
                confidence_score=0.1,
                notes="当前：随机生成OD矩阵；需要：基于用户移动轨迹分析"
            ))
            return self.wrap_with_metadata(mock_data, "intercity_flow_od", metadata)

        try:
            # 分析游客在不同区域间的流动
            flow_data = []
            cities = ['太原', '晋中', '大同', '忻州', '运城']

            # 🔴 当前使用模拟流动数据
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

            result = {
                'flows': flow_data,
                'analysis_period': '最近7天',
                'total_tourists': 10000,
                'is_simulated': True  # 标记为模拟数据
            }

            # 使用配置的元数据（标记为模拟数据）
            metadata = DATA_FIELD_CONFIGS.get("intercity_flow_od", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description="城市间游客流动分析",
                confidence_score=0.1,
                notes="⚠️ 当前使用随机生成；需要：分析用户移动轨迹构建真实OD矩阵"
            ))

            return self.wrap_with_metadata(result, "intercity_flow_od", metadata)

        except Exception as e:
            print(f"❌ 获取流动分析失败: {e}")
            mock_data = self._mock_flow_data()
            metadata = DATA_FIELD_CONFIGS.get("intercity_flow_od", DataSourceMetadata(
                source_type=DataSourceType.MOCK_RANDOM,
                quality=DataQuality.LOW,
                description="模拟流动数据（异常回退）",
                notes=f"处理异常: {str(e)}"
            ))
            return self.wrap_with_metadata(mock_data, "intercity_flow_od", metadata)

    def get_tourist_portrait(self) -> DataWithMetadata:
        """
        获取游客画像分析

        ⚠️ 警告：部分字段使用固定模拟数据

        Returns:
            DataWithMetadata: 包含画像数据和元数据的包装对象
        """
        if self.data is None:
            mock_data = self._mock_portrait_data()
            metadata = DataSourceMetadata(
                source_type=DataSourceType.MOCK_FIXED,
                quality=DataQuality.LOW,
                description="模拟用户画像数据",
                notes="数据文件不存在，返回固定模拟数据"
            )
            return self.wrap_with_metadata(mock_data, "tourist_portrait", metadata)

        try:
            portrait = {}

            # 年龄分布（真实数据）
            if 'age' in self.data.columns:
                age_groups = pd.cut(
                    self.data['age'].fillna(30),
                    bins=[0, 18, 30, 45, 60, 100],
                    labels=['18岁以下', '18-30岁', '31-45岁', '46-60岁', '60岁以上']
                ).value_counts()
                portrait['age_distribution'] = age_groups.to_dict()

            # 性别分布（真实数据）
            if 'gender_name' in self.data.columns:
                gender_dist = self.data['gender_name'].value_counts()
                portrait['gender_distribution'] = gender_dist.to_dict()

            # 🔴 来源地分布（固定模拟数据）
            source_metadata = DATA_FIELD_CONFIGS.get("visitor_source_distribution")
            portrait['source_distribution'] = {
                '山西省内': 45,
                '河北': 15,
                '北京': 12,
                '河南': 10,
                '陕西': 8,
                '内蒙古': 5,
                '其他': 5,
                '_is_simulated': True,
                '_metadata': source_metadata.notes if source_metadata else "模拟数据"
            }

            # 记录使用模拟数据
            self.log_data_access("visitor_source_distribution", source_metadata)

            # 🔴 停留时长分布（固定模拟数据）
            stay_metadata = DATA_FIELD_CONFIGS.get("visitor_stay_duration")
            portrait['stay_duration'] = {
                '1日游': 25,
                '2-3日游': 45,
                '4-7日游': 25,
                '7日以上': 5,
                '_is_simulated': True,
                '_metadata': stay_metadata.notes if stay_metadata else "模拟数据"
            }

            # 记录使用模拟数据
            self.log_data_access("visitor_stay_duration", stay_metadata)

            result = {
                'portrait': portrait,
                '_data_fields_quality': {
                    'age_distribution': '真实数据',
                    'gender_distribution': '真实数据',
                    'source_distribution': '模拟数据',
                    'stay_duration': '模拟数据'
                }
            }

            # 混合元数据：部分真实，部分模拟
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.MEDIUM,
                description="用户画像（混合数据源）",
                confidence_score=0.5,
                notes="年龄/性别为真实数据；来源地/停留时长为固定模拟值"
            )

            return self.wrap_with_metadata(result, "tourist_portrait", metadata)

        except Exception as e:
            print(f"❌ 获取游客画像失败: {e}")
            mock_data = self._mock_portrait_data()
            metadata = DataSourceMetadata(
                source_type=DataSourceType.MOCK_FIXED,
                quality=DataQuality.LOW,
                description="模拟用户画像数据（异常回退）",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(mock_data, "tourist_portrait", metadata)

    # ===== 私有模拟数据方法（保持向后兼容） =====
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
            'total_tourists': 25900,
            '_is_simulated': True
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
                'comfort_level': self._calculate_comfort_level(max(0, int(predicted)), base)
            })

        return {
            'spot_name': spot_name,
            'forecasts': forecasts,
            'forecast_method': '模拟数据（实际应用将使用机器学习模型）',
            '_is_simulated': True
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
            'total_tourists': 10000,
            '_is_simulated': True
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
            },
            '_is_simulated': True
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


# 创建兼容层：保持原有API的同时提供新功能
class EnhancedDataService(EnhancedDataServiceV2):
    """兼容层：保持与原有代码的兼容性"""

    def get_realtime_crowd_heatmap(self) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_realtime_crowd_heatmap()
        return result.get_data()

    def get_scenic_spot_forecast(self, spot_name: str, days: int = 7) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_scenic_spot_forecast(spot_name, days)
        return result.get_data()

    def get_tourist_flow_analysis(self) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_tourist_flow_analysis()
        return result.get_data()

    def get_tourist_portrait(self) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_tourist_portrait()
        return result.get_data()

    # 新增：带元数据的方法
    def get_realtime_crowd_heatmap_with_metadata(self) -> DataWithMetadata:
        """获取热力图数据（带元数据）"""
        return super().get_realtime_crowd_heatmap()

    def get_scenic_spot_forecast_with_metadata(self, spot_name: str, days: int = 7) -> DataWithMetadata:
        """获取预测数据（带元数据）"""
        return super().get_scenic_spot_forecast(spot_name, days)

    def get_tourist_flow_analysis_with_metadata(self) -> DataWithMetadata:
        """获取流动分析数据（带元数据）"""
        return super().get_tourist_flow_analysis()

    def get_tourist_portrait_with_metadata(self) -> DataWithMetadata:
        """获取用户画像数据（带元数据）"""
        return super().get_tourist_portrait()


# ===== 全局实例 =====
enhanced_data_service = EnhancedDataService()
enhanced_data_service_v2 = EnhancedDataServiceV2()  # 新版本，支持元数据
