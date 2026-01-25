"""
数据服务模块
集成现有数据，为智能体提供数据查询和分析服务
"""

import pandas as pd
import json
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import os
from pathlib import Path

# 导入路径配置
from config import paths

class DataService:
    """数据服务类"""

    def __init__(self, data_path: str = None):
        self.data_path = Path(data_path) if data_path else paths.DATA_DIR
        self.enhanced_data = None
        self.knowledge_base = {}
        self.tourism_insights = {}
        self._load_data()

    def _load_data(self):
        """加载所有数据"""
        try:
            # 加载增强数据
            enhanced_file = paths.ENHANCED_DATA_DIR / "final_enhanced_signals.csv"
            if os.path.exists(enhanced_file):
                self.enhanced_data = pd.read_csv(enhanced_file)
                print(f"加载增强数据: {len(self.enhanced_data)} 条记录")

            # 加载知识库
            kb_file = paths.KNOWLEDGE_BASE_DIR / "smart_agent_knowledge_base.json"
            if os.path.exists(kb_file):
                with open(kb_file, 'r', encoding='utf-8') as f:
                    self.knowledge_base = json.load(f)
                print("加载知识库成功")

            # 加载旅游洞察
            insights_file = paths.KNOWLEDGE_BASE_DIR / "tourism_insights.json"
            if os.path.exists(insights_file):
                with open(insights_file, 'r', encoding='utf-8') as f:
                    self.tourism_insights = json.load(f)
                print("加载旅游洞察成功")

        except Exception as e:
            print(f"加载数据失败: {e}")

    def get_area_statistics(self, area_id: str = None) -> Dict:
        """获取区域统计数据"""
        if self.enhanced_data is None or len(self.enhanced_data) == 0:
            return self._get_mock_area_stats(area_id)

        if area_id:
            # 特定区域统计
            area_data = self.enhanced_data[self.enhanced_data['posite_id'] == area_id]
            return {
                'visitor_count': len(area_data),
                'unique_visitors': area_data['subs_id'].nunique(),
                'avg_daily_visitors': len(area_data) / 30,
                'peak_hours': self._get_peak_hours(area_data),
                'visitor_types': self._get_visitor_types(area_data)
            }
        else:
            # 热门区域统计
            area_stats = self.enhanced_data['posite_id'].value_counts().head(10)
            return {
                'hot_areas': area_stats.to_dict(),
                'total_areas': self.enhanced_data['posite_id'].nunique()
            }

    def get_city_distribution(self) -> Dict:
        """获取城市分布数据"""
        if self.enhanced_data is None:
            return self._get_mock_city_distribution()

        # 统计各城市游客数量
        city_stats = self.enhanced_data[self.enhanced_data['city'].notna()]['city'].value_counts()

        return {
            'distribution': city_stats.to_dict(),
            'top_cities': city_stats.head(5).to_dict(),
            'total_cities': len(city_stats)
        }

    def get_visitor_demographics(self) -> Dict:
        """获取游客人口统计"""
        if self.enhanced_data is None:
            return self._get_mock_demographics()

        # 性别分布
        gender_dist = self.enhanced_data['gender_name'].value_counts()

        # 年龄分布（基于出生日期计算）
        if 'birth_day' in self.enhanced_data.columns:
            current_year = datetime.now().year
            ages = current_year - pd.to_datetime(self.enhanced_data['birth_day']).dt.year
            age_groups = pd.cut(ages, bins=[0, 18, 30, 45, 60, 100],
                             labels=['18岁以下', '18-30岁', '31-45岁', '46-60岁', '60岁以上'])
            age_dist = age_groups.value_counts().to_dict()
        else:
            age_dist = {}

        # 用户类型分布（如果存在）
        if 'user_type' in self.enhanced_data.columns:
            user_type_dist = self.enhanced_data['user_type'].value_counts().to_dict()
        else:
            # 使用知识库中的游客类型
            if self.knowledge_base and 'tourist_insights' in self.knowledge_base:
                user_type_dist = self.knowledge_base['tourist_insights'].get('by_type', {})
            else:
                user_type_dist = {}

        return {
            'gender': gender_dist.to_dict(),
            'age': age_dist,
            'user_type': user_type_dist
        }

    def get_temporal_patterns(self) -> Dict:
        """获取时间模式数据"""
        if self.enhanced_data is None:
            return self._get_mock_temporal_patterns()

        # 如果有日期列
        if 'date' in self.enhanced_data.columns:
            # 每日游客量
            daily_visitors = self.enhanced_data.groupby('date').size()

            # 每周模式
            self.enhanced_data['weekday'] = pd.to_datetime(self.enhanced_data['date']).dt.day_name()
            weekly_pattern = self.enhanced_data['weekday'].value_counts()

            # 每小时模式（如果有小时数据）
            if 'hour' in self.enhanced_data.columns:
                hourly_pattern = self.enhanced_data['hour'].value_counts().sort_index()
            else:
                hourly_pattern = {}

            return {
                'daily': daily_visitors.to_dict(),
                'weekly': weekly_pattern.to_dict(),
                'hourly': hourly_pattern
            }
        else:
            return self._get_mock_temporal_patterns()

    def predict_crowd(self, area_id: str, days_ahead: int = 3) -> List[Dict]:
        """预测客流量（简化版本）"""
        if self.enhanced_data is None:
            return self._get_mock_predictions(area_id, days_ahead)

        # 获取历史数据
        area_data = self.enhanced_data[self.enhanced_data['posite_id'] == area_id]

        if len(area_data) == 0:
            return self._get_mock_predictions(area_id, days_ahead)

        # 简单的移动平均预测
        daily_counts = area_data.groupby('date').size()
        avg_visitors = daily_counts.mean()

        predictions = []
        for i in range(days_ahead):
            future_date = datetime.now() + timedelta(days=i+1)
            # 添加一些随机变化
            predicted_count = int(avg_visitors * np.random.uniform(0.8, 1.2))

            predictions.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'predicted_visitors': predicted_count,
                'confidence': 'medium'
            })

        return predictions

    def get_attraction_recommendations(self, preferences: List[str] = None) -> List[Dict]:
        """获取景点推荐"""
        # 从知识库或预设数据中获取
        attractions = [
            {
                'id': 'pingyao',
                'name': '平遥古城',
                'type': '历史文化',
                'rating': 4.8,
                'description': '世界文化遗产，中国保存最完整的古城之一',
                'tags': ['世界遗产', '明清建筑', '晋商文化'],
                'avg_stay_time': '4-6小时',
                'best_visit_time': '春秋季节'
            },
            {
                'id': 'wutai',
                'name': '五台山',
                'type': '宗教文化',
                'rating': 4.9,
                'description': '中国佛教四大名山之一，文殊菩萨道场',
                'tags': ['佛教圣地', '世界遗产', '自然风光'],
                'avg_stay_time': '1-2天',
                'best_visit_time': '夏季'
            },
            {
                'id': 'qiao',
                'name': '乔家大院',
                'type': '历史文化',
                'rating': 4.6,
                'description': '晋商乔家宅院，展现晋商辉煌历史',
                'tags': ['晋商豪宅', '民居建筑', '影视取景'],
                'avg_stay_time': '2-3小时',
                'best_visit_time': '全年'
            },
            {
                'id': 'yungang',
                'name': '云冈石窟',
                'type': '历史文化',
                'rating': 4.9,
                'description': '中国四大石窟之一，北魏艺术瑰宝',
                'tags': ['石窟艺术', '世界遗产', '佛教文化'],
                'avg_stay_time': '3-4小时',
                'best_visit_time': '春秋季节'
            }
        ]

        # 根据偏好过滤
        if preferences:
            filtered = []
            for attraction in attractions:
                if any(pref in attraction['tags'] or pref in attraction['type'] for pref in preferences):
                    filtered.append(attraction)
            if filtered:
                return filtered

        return attractions

    def get_itinerary_suggestion(self, days: int, interests: List[str]) -> Dict:
        """获取行程建议"""
        # 预定义的行程模板
        templates = {
            1: {
                'name': '精华一日游',
                'itinerary': {
                    '上午': '太原晋祠 - 探索晋商文化源头',
                    '中午': '品尝太原刀削面',
                    '下午': '山西博物院 - 了解三晋历史',
                    '晚上': '柳巷美食街 - 品尝当地小吃'
                }
            },
            2: {
                'name': '文化深度游',
                'itinerary': {
                    'Day1_上午': '太原晋祠',
                    'Day1_下午': '山西博物院',
                    'Day2_上午': '平遥古城',
                    'Day2_下午': '乔家大院'
                }
            },
            3: {
                'name': '山西全景游',
                'itinerary': {
                    'Day1_上午': '太原晋祠',
                    'Day1_下午': '山西博物院',
                    'Day2_全天': '平遥古城 + 乔家大院',
                    'Day3_全天': '五台山'
                }
            }
        }

        # 根据天数返回对应模板
        return templates.get(days, templates[3])

    def get_business_insights(self, business_type: str = 'hotel') -> Dict:
        """获取商业洞察（面向企业用户）"""
        # 模拟商业数据
        insights = {
            'market_size': {
                'total_tourists': 5000000,  # 年游客量
                'growth_rate': 15.3,  # 增长率
                'avg_spending': 1500  # 人均消费
            },
            'customer_segments': {
                '文化探索者': 35,
                '休闲度假者': 40,
                '商务旅客': 15,
                '学生群体': 10
            },
            'seasonal_patterns': {
                'peak_season': '5-10月',
                'off_season': '11-4月',
                'peak_multiplier': 2.5
            },
            'opportunities': [
                '开发夜间旅游产品',
                '推出文化体验项目',
                '加强线上营销推广',
                '开发淡季促销活动'
            ]
        }

        return insights

    def _get_peak_hours(self, area_data: pd.DataFrame) -> List[int]:
        """获取高峰时段"""
        # 简化实现
        return [10, 14, 16, 18]

    def _get_visitor_types(self, area_data: pd.DataFrame) -> Dict:
        """获取游客类型分布"""
        # 简化实现
        return {
            'day_trip': 45,
            'overnight': 35,
            'multi_day': 20
        }

    # Mock数据方法（当真实数据不可用时）
    def _get_mock_area_stats(self, area_id: str) -> Dict:
        """模拟区域统计数据"""
        return {
            'visitor_count': np.random.randint(1000, 5000),
            'unique_visitors': np.random.randint(500, 2000),
            'avg_daily_visitors': np.random.randint(50, 200),
            'peak_hours': [10, 14, 16, 18],
            'visitor_types': {
                'day_trip': 45,
                'overnight': 35,
                'multi_day': 20
            }
        }

    def _get_mock_city_distribution(self) -> Dict:
        """模拟城市分布"""
        return {
            'distribution': {
                '太原': 10000,
                '大同': 8000,
                '运城': 6000,
                '临汾': 5500,
                '晋城': 5000,
                '长治': 4500,
                '晋中': 4000,
                '忻州': 3500,
                '吕梁': 3000,
                '阳泉': 2500
            },
            'top_cities': {
                '太原': 10000,
                '大同': 8000,
                '运城': 6000,
                '临汾': 5500,
                '晋城': 5000
            },
            'total_cities': 10
        }

    def _get_mock_demographics(self) -> Dict:
        """模拟人口统计数据"""
        return {
            'gender': {
                '男': 52,
                '女': 48
            },
            'age': {
                '18岁以下': 5,
                '18-30岁': 35,
                '31-45岁': 40,
                '46-60岁': 15,
                '60岁以上': 5
            },
            'user_type': {
                '游客': 45,
                '频繁旅行者': 23,
                '偶尔访问者': 22,
                '过客': 4,
                '本地居民': 6
            }
        }

    def _get_mock_temporal_patterns(self) -> Dict:
        """模拟时间模式"""
        dates = pd.date_range(start='2025-11-01', periods=30)
        daily_visitors = np.random.randint(1000, 5000, size=30)

        return {
            'daily': {str(d.date()): int(v) for d, v in zip(dates, daily_visitors)},
            'weekly': {
                'Monday': 1000,
                'Tuesday': 1100,
                'Wednesday': 1200,
                'Thursday': 1300,
                'Friday': 1500,
                'Saturday': 2000,
                'Sunday': 1800
            },
            'hourly': {
                f"{i:02d}:00": np.random.randint(50, 300) for i in range(24)
            }
        }

    def _get_mock_predictions(self, area_id: str, days_ahead: int) -> List[Dict]:
        """模拟预测数据"""
        predictions = []
        base_value = np.random.randint(1000, 3000)

        for i in range(days_ahead):
            future_date = datetime.now() + timedelta(days=i+1)
            predicted_value = base_value + np.random.randint(-200, 200)

            predictions.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'predicted_visitors': predicted_value,
                'confidence': np.random.choice(['high', 'medium', 'low'])
            })

        return predictions

# 全局数据服务实例
data_service = DataService()