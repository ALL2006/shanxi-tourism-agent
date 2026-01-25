"""
真实数据服务模块
完全基于67,487条真实信令数据的数据分析服务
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

class RealDataService:
    """基于真实信令数据的数据服务"""

    def __init__(self):
        self.data = None
        self.load_data()

    def load_data(self):
        """加载真实数据"""
        try:
            # 加载最终增强数据
            self.data = pd.read_csv(paths.FINAL_ENHANCED)
            print(f"✅ 成功加载真实数据: {len(self.data):,} 条记录, {self.data['subs_id'].nunique():,} 个独立用户")

            # 数据预处理
            self._preprocess_data()

        except Exception as e:
            print(f"❌ 加载数据失败: {e}")
            self.data = None

    def _preprocess_data(self):
        """数据预处理"""
        # 转换日期字段
        if 'statis_ymd' in self.data.columns:
            self.data['statis_ymd'] = pd.to_datetime(self.data['statis_ymd'], errors='coerce')

        # 过滤高置信度数据
        if 'confidence' in self.data.columns:
            self.data = self.data[self.data['confidence'] > 0.5]
            print(f"✅ 过滤后剩余数据: {len(self.data):,} 条记录")

        # 添加小时字段用于时间分析
        if 'statis_ymd' in self.data.columns:
            self.data['hour'] = self.data['statis_ymd'].dt.hour

    def get_realtime_heatmap(self) -> Dict:
        """获取实时热力图数据（基于真实信令）"""
        if self.data is None:
            return self._fallback_heatmap()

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
            heatmap_data.columns = ['lat', 'lon', 'visitor_count']

            # 添加城市信息
            heatmap_data['city'] = heatmap_data.apply(self._get_city_from_coords, axis=1)

            # 计算拥挤等级
            max_count = heatmap_data['visitor_count'].max()
            heatmap_data['crowd_level'] = heatmap_data['visitor_count'].apply(
                lambda x: '高' if x > max_count*0.8 else '中' if x > max_count*0.4 else '低'
            )

            # 转换为列表格式
            result = heatmap_data.to_dict('records')

            return {
                'data': result,
                'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_tourists': int(valid_data['subs_id'].nunique()),
                'data_source': '中国移动脱敏位置信令',
                'record_count': len(valid_data)
            }

        except Exception as e:
            print(f"❌ 生成热力图失败: {e}")
            return self._fallback_heatmap()

    def get_scenic_spot_analysis(self, spot_name: str = None) -> Dict:
        """景点分析（基于真实数据）"""
        if self.data is None:
            return self._fallback_spot_analysis(spot_name)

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
                return self._fallback_spot_analysis(spot_name)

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

                # 舒适度计算（基于承载量估算）
                capacity = self._estimate_capacity(scenic)
                comfort_level = self._calculate_comfort_level(realtime_visitors, capacity)

                results[scenic] = {
                    'realtime_visitors': realtime_visitors,
                    'daily_trend': daily_trend,
                    'tourist_profile': tourist_profile,
                    'capacity': capacity,
                    'comfort_level': comfort_level,
                    'avg_distance': spot_data['distance_km'].mean(),
                    'data_records': len(spot_data)
                }

            return {
                'spots': results,
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'data_source': '基于67,487条真实信令记录'
            }

        except Exception as e:
            print(f"❌ 景点分析失败: {e}")
            return self._fallback_spot_analysis(spot_name)

    def get_tourist_flow_analysis(self) -> Dict:
        """游客流动分析（基于真实轨迹）"""
        if self.data is None:
            return self._fallback_flow_analysis()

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

                return {
                    'flows': flow_summary.to_dict('records'),
                    'total_users_analyzed': len(user_trajectories['subs_id'].unique()),
                    'analysis_period': '2025年11月',
                    'data_source': '基于用户移动轨迹分析'
                }

            return self._fallback_flow_analysis()

        except Exception as e:
            print(f"❌ 流动分析失败: {e}")
            return self._fallback_flow_analysis()

    def get_tourist_portrait(self) -> Dict:
        """游客画像（基于真实用户数据）"""
        if self.data is None:
            return self._fallback_portrait()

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
                    '有车': car_dist.get('有车', 0),
                    '无车': car_dist.get('无车', 0)
                }
                # 有车比例作为消费能力指标
                if len(car_dist) > 0:
                    portrait['consumption_power'] = {
                        'high': car_dist.get('有车', 0) / len(self.data) * 100,
                        'low': car_dist.get('无车', 0) / len(self.data) * 100
                    }

            # 活跃度分析
            if 'user_activity_score' in self.data.columns:
                portrait['activity_analysis'] = {
                    'avg_score': self.data['user_activity_score'].mean(),
                    'high_activity_ratio': (self.data['user_activity_score'] > 0.8).sum() / len(self.data) * 100
                }

            # 基于位置的停留分析
            if 'user_total_records' in self.data.columns:
                portrait['travel_pattern'] = {
                    'avg_records_per_user': self.data['user_total_records'].mean(),
                    'multi_day_travelers': (self.data['user_total_records'] > 1).sum() / len(self.data) * 100
                }

            return {
                'portrait': portrait,
                'total_users': len(self.data['subs_id'].unique()),
                'total_records': len(self.data),
                'analysis_date': datetime.now().strftime('%Y-%m-%d'),
                'data_source': '基于67,487条真实信令记录'
            }

        except Exception as e:
            print(f"❌ 用户画像分析失败: {e}")
            return self._fallback_portrait()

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
        """估算景点承载量"""
        # 基于景点等级的承载量估算
        if any(x in str(scenic_name) for x in ['5A', '古城', '云冈', '五台山']):
            return 15000  # 5A景区
        elif '4A' in str(scenic_name):
            return 10000  # 4A景区
        else:
            return 5000   # 3A及以下

    def _calculate_comfort_level(self, visitors, capacity):
        """计算舒适度"""
        ratio = visitors / capacity
        if ratio > 0.85:
            return '拥挤'
        elif ratio > 0.65:
            return '适中'
        else:
            return '舒适'

    # ===== 回退数据方法 =====
    def _fallback_heatmap(self):
        """热力图回退数据"""
        return {
            'data': [],
            'last_update': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_tourists': 0,
            'message': '暂无实时数据，请先运行数据处理管道'
        }

    def _fallback_spot_analysis(self, spot_name):
        """景点分析回退数据"""
        return {
            'spots': {},
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'message': f'{spot_name or "所有景点"}暂无数据，请先运行数据处理管道'
        }

    def _fallback_flow_analysis(self):
        """流动分析回退数据"""
        return {
            'flows': [],
            'message': '暂无流动数据，请先运行数据处理管道'
        }

    def _fallback_portrait(self):
        """画像回退数据"""
        return {
            'portrait': {},
            'message': '暂无用户画像数据，请先运行数据处理管道'
        }

# ===== 全局实例 =====
real_data_service = RealDataService()