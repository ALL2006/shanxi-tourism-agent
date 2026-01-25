"""
真实数据服务模块 v2
完全基于67,487条真实信令数据的数据分析服务
支持数据源元数据跟踪和友好提示
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

from config import paths
from .base_data_service import BaseDataService, DataWithMetadata
from .data_source_config import (
    DataSourceMetadata,
    DataSourceType,
    DataQuality,
    DATA_FIELD_CONFIGS
)


class RealDataServiceV2(BaseDataService):
    """基于真实信令数据的数据服务 v2 - 支持元数据跟踪"""

    def __init__(self):
        super().__init__("真实数据服务")
        self.data = None
        self.load_data()

    def load_data(self):
        """加载真实数据"""
        try:
            # 加载最终增强数据
            self.data = pd.read_csv(paths.FINAL_ENHANCED_DATA)
            print(f"[OK] Loaded real data: {len(self.data):,} records, {self.data['subs_id'].nunique():,} unique users")

            # 数据预处理
            self._preprocess_data()

        except Exception as e:
            print(f"[ERROR] Failed to load data: {e}")
            self.data = None

    def _preprocess_data(self):
        """数据预处理"""
        # 转换日期字段
        if 'statis_ymd' in self.data.columns:
            self.data['statis_ymd'] = pd.to_datetime(self.data['statis_ymd'], errors='coerce')

        # 过滤高置信度数据
        if 'confidence' in self.data.columns:
            self.data = self.data[self.data['confidence'] > 0.5]
            print(f"[OK] Filtered data: {len(self.data):,} records")

        # 添加小时字段用于时间分析
        if 'statis_ymd' in self.data.columns:
            self.data['hour'] = self.data['statis_ymd'].dt.hour

    def get_realtime_heatmap(self) -> DataWithMetadata:
        """
        获取实时热力图数据（基于真实信令）

        Returns:
            DataWithMetadata: 包含数据和元数据的包装对象
        """
        if self.data is None:
            # 返回回退数据，带警告元数据
            empty_data = {
                'data': [],
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_tourists': 0,
                'message': '暂无实时数据，请先运行数据处理管道'
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="热力图回退数据",
                notes="数据文件不存在或加载失败"
            )
            return self.wrap_with_metadata(empty_data, "realtime_heatmap", metadata)

        try:
            # 筛选有效位置数据
            valid_data = self.data[self.data['has_valid_location'] == True]

            # 创建网格化热力图（0.1度网格）
            grid_size = 0.1
            valid_data = valid_data.dropna(subset=['lat', 'lon'])

            # 网格化聚合
            valid_data['lat_grid'] = (valid_data['lat'] // grid_size) * grid_size + grid_size/2
            valid_data['lon_grid'] = (valid_data['lon'] // grid_size) * grid_size + grid_size/2

            # 按网格聚合独立用户数
            heatmap_data = valid_data.groupby(['lat_grid', 'lon_grid'])['subs_id'].nunique().reset_index()
            heatmap_data.columns = ['lat', 'lon', 'count']

            # 添加城市信息
            heatmap_data['city'] = heatmap_data.apply(self._get_city_from_coords, axis=1)

            # 计算拥挤等级
            max_count = heatmap_data['count'].max()
            heatmap_data['level'] = heatmap_data['count'].apply(
                lambda x: '高' if x > max_count*0.8 else '中' if x > max_count*0.4 else '低'
            )

            # 转换为列表格式
            result = {
                'data': heatmap_data.to_dict('records'),
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_tourists': int(valid_data['subs_id'].nunique()),
                'data_source': '中国移动脱敏位置信令',
                'record_count': len(valid_data)
            }

            # 使用真实数据元数据
            metadata = DATA_FIELD_CONFIGS.get("realtime_visitors", DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.HIGH,
                description="实时客流数据",
                confidence_score=0.9,
                notes="基于信令数据实时统计"
            ))

            return self.wrap_with_metadata(result, "realtime_heatmap", metadata)

        except Exception as e:
            print(f"[ERROR] Failed to generate heatmap: {e}")
            # 返回错误回退数据
            error_data = {
                'data': [],
                'error': str(e),
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="热力图生成失败",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(error_data, "realtime_heatmap", metadata)

    def get_scenic_spot_analysis(self, spot_name: str = None) -> DataWithMetadata:
        """
        景点分析（基于真实数据）

        Returns:
            DataWithMetadata: 包含景点分析数据和元数据的包装对象
        """
        if self.data is None:
            empty_data = {
                'spots': {},
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'message': f'{spot_name or "所有景点"}暂无数据，请先运行数据处理管道'
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="景点分析回退数据",
                notes="数据文件不存在或加载失败"
            )
            return self.wrap_with_metadata(empty_data, "scenic_spot_analysis", metadata)

        try:
            # 筛选景点周边3公里数据
            scenic_data = self.data[
                (self.data['distance_km'] < 3) &
                (self.data['has_valid_location'] == True)
            ]

            # 如果指定景点，则筛选
            if spot_name:
                scenic_data = scenic_data[scenic_data['nearest_scenic'].str.contains(spot_name, na=False)]

            if scenic_data.empty:
                empty_data = {
                    'spots': {},
                    'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'message': f'{spot_name or "所有景点"}暂无数据'
                }
                metadata = DataSourceMetadata(
                    source_type=DataSourceType.FALLBACK,
                    quality=DataQuality.UNKNOWN,
                    description="景点无数据",
                    notes=f"未找到{spot_name}的相关数据"
                )
                return self.wrap_with_metadata(empty_data, "scenic_spot_analysis", metadata)

            # 按景点聚合分析
            results = {}

            for scenic in scenic_data['nearest_scenic'].unique():
                spot_data = scenic_data[scenic_data['nearest_scenic'] == scenic]

                # 实时客流
                realtime_visitors = spot_data['subs_id'].nunique()

                # 趋势分析
                daily_trend = self._analyze_trend(spot_data)

                # 游客画像
                tourist_profile = self._analyze_tourist_profile(spot_data)

                # 舒适度计算（基于承载量估算 - 这是混合数据）
                capacity = self._estimate_capacity(scenic)
                comfort_level = self._calculate_comfort_level(realtime_visitors, capacity)

                results[scenic] = {
                    'realtime_visitors': realtime_visitors,
                    'daily_trend': daily_trend,
                    'tourist_profile': tourist_profile,
                    'capacity': capacity,
                    'capacity_source': '估算',  # 标记承载量来源
                    'comfort_level': comfort_level,
                    'avg_distance': spot_data['distance_km'].mean(),
                    'data_records': len(spot_data)
                }

            result_data = {
                'spots': results,
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_source': '基于67,487条真实信令记录',
                'data_fields': {
                    'realtime_visitors': '真实数据',
                    'capacity': '估算数据'
                }
            }

            # 混合元数据：部分真实，部分估算
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.HIGH,
                description="景点综合分析",
                confidence_score=0.75,
                notes="客流数据为真实统计，承载量为估算值"
            )

            return self.wrap_with_metadata(result_data, "scenic_spot_analysis", metadata)

        except Exception as e:
            print(f"❌ 景点分析失败: {e}")
            error_data = {
                'spots': {},
                'error': str(e),
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="景点分析失败",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(error_data, "scenic_spot_analysis", metadata)

    def get_tourist_flow_analysis(self) -> DataWithMetadata:
        """
        游客流动分析（基于真实轨迹）

        Returns:
            DataWithMetadata: 包含流动分析数据和元数据的包装对象
        """
        if self.data is None:
            empty_data = {
                'flows': [],
                'message': '暂无流动数据，请先运行数据处理管道'
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="流动分析回退数据",
                notes="数据文件不存在或加载失败"
            )
            return self.wrap_with_metadata(empty_data, "intercity_flow_od", metadata)

        try:
            # 获取用户轨迹
            user_trajectories = self.data[
                self.data['has_valid_location'] == True
            ].sort_values(['subs_id', 'statis_ymd'])

            # 分析城市间流动
            city_flows = []

            # 计算城市间的OD矩阵
            for user_id, user_data in user_trajectories.groupby('subs_id'):
                cities = user_data['city'].unique()
                if len(cities) > 1:
                    for i in range(len(cities)-1):
                        flow = {
                            'from': cities[i],
                            'to': cities[i+1],
                            'user_count': 1
                        }
                        city_flows.append(flow)

            # 聚合流动数据
            flow_df = pd.DataFrame(city_flows)
            if not flow_df.empty:
                flow_summary = flow_df.groupby(['from', 'to']).agg({
                    'user_count': 'sum'
                }).reset_index()

                # 计算百分比
                total_flows = flow_summary['user_count'].sum()
                flow_summary['percentage'] = (flow_summary['user_count'] / total_flows * 100).round(2)

                result_data = {
                    'flows': flow_summary.to_dict('records'),
                    'total_users_analyzed': len(user_trajectories['subs_id'].unique()),
                    'analysis_period': '2025年11月',
                    'data_source': '基于用户移动轨迹分析'
                }

                # 使用真实数据元数据
                metadata = DATA_FIELD_CONFIGS.get("intercity_flow_od", DataSourceMetadata(
                    source_type=DataSourceType.REAL_SIGNAL,
                    quality=DataQuality.HIGH,
                    description="城市间游客流动数据",
                    confidence_score=0.8,
                    notes="基于用户移动轨迹的真实OD分析"
                ))

                return self.wrap_with_metadata(result_data, "intercity_flow_od", metadata)

            # 空数据回退
            empty_data = {
                'flows': [],
                'message': '未检测到跨城市移动数据'
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.MEDIUM,
                description="无跨城市流动",
                notes="当前数据中所有用户都只在单一城市活动"
            )
            return self.wrap_with_metadata(empty_data, "intercity_flow_od", metadata)

        except Exception as e:
            print(f"❌ 流动分析失败: {e}")
            error_data = {
                'flows': [],
                'error': str(e)
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="流动分析失败",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(error_data, "intercity_flow_od", metadata)

    def get_tourist_portrait(self) -> DataWithMetadata:
        """
        游客画像（基于真实用户数据）

        Returns:
            DataWithMetadata: 包含用户画像数据和元数据的包装对象
        """
        if self.data is None:
            empty_data = {
                'portrait': {},
                'message': '暂无用户画像数据，请先运行数据处理管道'
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="用户画像回退数据",
                notes="数据文件不存在或加载失败"
            )
            return self.wrap_with_metadata(empty_data, "tourist_portrait", metadata)

        try:
            portrait = {}

            # 用户类型分布
            if 'user_type' in self.data.columns:
                user_type_dist = self.data['user_type'].value_counts()
                user_type_percentages = (user_type_dist / len(self.data) * 100).round(1)
                portrait['user_type_distribution'] = user_type_percentages.to_dict()

            # 性别分布
            if 'gender_name' in self.data.columns:
                gender_dist = self.data['gender_name'].value_counts()
                gender_percentages = (gender_dist / len(self.data) * 100).round(1)
                portrait['gender_distribution'] = gender_percentages.to_dict()

            # 年龄分布
            if 'age' in self.data.columns:
                age_groups = pd.cut(
                    self.data['age'].dropna(),
                    bins=[0, 18, 30, 45, 60, 100],
                    labels=['18岁以下', '18-30岁', '31-45岁', '46-60岁', '60岁以上']
                ).value_counts()
                age_percentages = (age_groups / len(self.data) * 100).round(1)
                portrait['age_distribution'] = age_percentages.to_dict()

            # 消费能力指标（基于car_flag）
            if 'car_flag' in self.data.columns:
                car_dist = self.data['car_flag'].value_counts()
                portrait['car_ownership'] = {
                    '有车': int(car_dist.get('有车', 0)),
                    '无车': int(car_dist.get('无车', 0))
                }
                # 有车比例作为消费能力指标
                if len(car_dist) > 0:
                    portrait['consumption_power'] = {
                        'high': float(car_dist.get('有车', 0) / len(self.data) * 100),
                        'low': float(car_dist.get('无车', 0) / len(self.data) * 100)
                    }

            # 活跃度分析
            if 'user_activity_score' in self.data.columns:
                portrait['activity_analysis'] = {
                    'avg_score': float(self.data['user_activity_score'].mean()),
                    'high_activity_ratio': float((self.data['user_activity_score'] > 0.8).sum() / len(self.data) * 100)
                }

            # 基于位置的停留分析
            if 'user_total_records' in self.data.columns:
                portrait['travel_pattern'] = {
                    'avg_records_per_user': float(self.data['user_total_records'].mean()),
                    'multi_day_travelers': float((self.data['user_total_records'] > 1).sum() / len(self.data) * 100)
                }

            result_data = {
                'portrait': portrait,
                'total_users': len(self.data['subs_id'].unique()),
                'total_records': len(self.data),
                'analysis_date': datetime.now().strftime('%Y-%m-%d'),
                'data_source': '基于67,487条真实信令记录'
            }

            # 真实数据元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.HIGH,
                description="用户画像分析",
                confidence_score=0.85,
                record_count=len(self.data),
                notes="基于真实信令数据的用户画像分析"
            )

            return self.wrap_with_metadata(result_data, "tourist_portrait", metadata)

        except Exception as e:
            print(f"❌ 用户画像分析失败: {e}")
            error_data = {
                'portrait': {},
                'error': str(e)
            }
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="用户画像分析失败",
                notes=f"处理异常: {str(e)}"
            )
            return self.wrap_with_metadata(error_data, "tourist_portrait", metadata)

    # ===== 私有辅助方法 =====
    def _get_city_from_coords(self, row):
        """根据坐标推断城市"""
        lat, lon = row['lat'], row['lon']

        # 山西城市中心坐标
        city_centers = {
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

        # 找最近的城市
        min_dist = float('inf')
        nearest_city = '未知'

        for city, (city_lat, city_lon) in city_centers.items():
            dist = np.sqrt((lat - city_lat)**2 + (lon - city_lon)**2)
            if dist < min_dist:
                min_dist = dist
                nearest_city = city

        return nearest_city

    def _analyze_trend(self, spot_data):
        """分析景点趋势"""
        try:
            # 按日期聚合
            daily_stats = spot_data.groupby(spot_data['statis_ymd'].dt.date)['subs_id'].nunique()

            # 转换为列表
            trend = []
            for date, count in daily_stats.items():
                trend.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'visitors': int(count),
                    'weekday': ['周一','周二','周三','周四','周五','周六','周日'][date.weekday()]
                })

            return sorted(trend, key=lambda x: x['date'])
        except:
            return []

    def _analyze_tourist_profile(self, spot_data):
        """分析游客画像"""
        profile = {}

        # 用户类型
        if 'user_type' in spot_data.columns:
            user_types = spot_data['user_type'].value_counts()
            total = len(spot_data)
            profile['user_types'] = {k: round(v/total*100, 1) for k, v in user_types.items()}

        # 性别
        if 'gender_name' in spot_data.columns:
            genders = spot_data['gender_name'].value_counts()
            total = len(spot_data)
            profile['gender'] = {k: round(v/total*100, 1) for k, v in genders.items()}

        # 年龄
        if 'age' in spot_data.columns:
            avg_age = spot_data['age'].mean()
            profile['avg_age'] = round(avg_age, 1) if not pd.isna(avg_age) else 35

        return profile

    def _estimate_capacity(self, scenic_name):
        """
        估算景点承载量

        注意：这是估算数据，会记录警告
        """
        # 基于景点等级的承载量估算
        if any(x in str(scenic_name) for x in ['5A', '古城', '云冈', '五台山']):
            capacity = 15000  # 5A景区
        elif '4A' in str(scenic_name):
            capacity = 10000  # 4A景区
        else:
            capacity = 5000   # 3A及以下

        # 记录使用估算数据
        self.log_data_access("scenic_capacity", DATA_FIELD_CONFIGS.get("scenic_capacity"))

        return capacity

    def _calculate_comfort_level(self, visitors, capacity):
        """计算舒适度"""
        ratio = visitors / capacity
        if ratio > 0.85:
            return '拥挤'
        elif ratio > 0.65:
            return '适中'
        else:
            return '舒适'


# 创建兼容层：保持原有API的同时提供新功能
class RealDataService(RealDataServiceV2):
    """兼容层：保持与原有代码的兼容性"""

    def get_realtime_heatmap(self) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_realtime_heatmap()
        return result.get_data()

    def get_scenic_spot_analysis(self, spot_name: str = None) -> Dict:
        """兼容方法：返回纯数据字典（不含元数据）"""
        result = super().get_scenic_spot_analysis(spot_name)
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
    def get_realtime_heatmap_with_metadata(self) -> DataWithMetadata:
        """获取热力图数据（带元数据）"""
        return super().get_realtime_heatmap()

    def get_scenic_spot_analysis_with_metadata(self, spot_name: str = None) -> DataWithMetadata:
        """获取景点分析数据（带元数据）"""
        return super().get_scenic_spot_analysis(spot_name)

    def get_tourist_flow_analysis_with_metadata(self) -> DataWithMetadata:
        """获取流动分析数据（带元数据）"""
        return super().get_tourist_flow_analysis()

    def get_tourist_portrait_with_metadata(self) -> DataWithMetadata:
        """获取用户画像数据（带元数据）"""
        return super().get_tourist_portrait()


# ===== 全局实例 =====
real_data_service = RealDataService()
real_data_service_v2 = RealDataServiceV2()  # 新版本，支持元数据
