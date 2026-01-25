#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据质量增强工具
针对山西文旅位置信令数据进行深度清洗和质量提升
"""

import pandas as pd
import numpy as np
import json
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Tuple, Optional
from pathlib import Path
from sklearn.cluster import DBSCAN
from sklearn.preprocessing import StandardScaler
import warnings
from config import paths
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataQualityEnhancer:
    """数据质量增强器"""

    def __init__(self, data_path: str = None):
        self.data_path = Path(data_path) if data_path else paths.CLEANED_SIGNALS_DATA
        self.df = None
        self.quality_report = {}

    def load_data(self) -> pd.DataFrame:
        """加载数据并执行基础清洗"""
        try:
            self.df = pd.read_csv(self.data_path)
            logger.info(f"原始数据加载完成: {self.df.shape}")

            # 基础数据类型转换
            self.df['statis_ymd'] = pd.to_datetime(self.df['statis_ymd'], errors='coerce')
            self.df['birth_day'] = pd.to_datetime(self.df['birth_day'], errors='coerce')

            # 清理和标准化字段
            self.df = self._basic_data_cleaning(self.df)

            logger.info(f"基础清洗完成: {self.df.shape}")
            return self.df

        except Exception as e:
            logger.error(f"数据加载失败: {e}")
            return pd.DataFrame()

    def _basic_data_cleaning(self, df: pd.DataFrame) -> pd.DataFrame:
        """基础数据清洗"""
        # 移除完全重复的记录
        initial_rows = len(df)
        df = df.drop_duplicates()
        logger.info(f"移除重复记录: {initial_rows - len(df)} 条")

        # 创建标准化用户ID
        df['user_id'] = df['subs_id'].astype(str)

        # 创建基站ID标准化
        df['base_station_id'] = df['posite_id'].fillna(df['call_subs_id'])
        df['base_station_id'] = df['base_station_id'].astype(str).replace('nan', '')

        # 提取区域编码（基站前4位）
        df['area_code'] = df['base_station_id'].str[:4].fillna('UNKNOWN')

        # 计算用户年龄
        current_year = 2025
        df['age'] = df['birth_day'].dt.year.apply(lambda x: current_year - x if pd.notna(x) and x > 1900 else np.nan)

        # 创建数据质量标记
        df['has_valid_date'] = df['statis_ymd'].notna()
        df['has_valid_location'] = df['base_station_id'] != ''

        return df

    def analyze_data_quality(self) -> Dict:
        """深度数据质量分析"""
        if self.df is None:
            self.load_data()

        self.quality_report = {
            'basic_stats': self._analyze_basic_stats(),
            'user_analysis': self._analyze_user_patterns(),
            'location_analysis': self._analyze_location_patterns(),
            'temporal_analysis': self._analyze_temporal_patterns(),
            'quality_issues': self._identify_quality_issues(),
            'enhancement_recommendations': self._generate_enhancement_recommendations()
        }

        return self.quality_report

    def _analyze_basic_stats(self) -> Dict:
        """基础统计分析"""
        total_records = len(self.df)
        valid_date_records = len(self.df[self.df['has_valid_date']])
        valid_location_records = len(self.df[self.df['has_valid_location']])

        return {
            'total_records': total_records,
            'unique_users': self.df['user_id'].nunique(),
            'unique_base_stations': self.df['base_station_id'].nunique(),
            'date_range': {
                'start': self.df['statis_ymd'].min().strftime('%Y-%m-%d') if valid_date_records > 0 else None,
                'end': self.df['statis_ymd'].max().strftime('%Y-%m-%d') if valid_date_records > 0 else None,
                'coverage_days': (self.df['statis_ymd'].max() - self.df['statis_ymd'].min()).days if valid_date_records > 0 else 0
            },
            'data_completeness': {
                'with_valid_date': valid_date_records / total_records,
                'with_valid_location': valid_location_records / total_records,
                'with_both': len(self.df[(self.df['has_valid_date']) & (self.df['has_valid_location'])]) / total_records
            },
            'missing_values': self.df.isnull().sum().to_dict()
        }

    def _analyze_user_patterns(self) -> Dict:
        """用户模式分析"""
        # 用户记录分布
        user_stats = self.df.groupby('user_id').agg({
            'statis_ymd': ['count', 'nunique'],
            'base_station_id': 'nunique',
            'area_code': 'nunique'
        }).round(2)

        user_stats.columns = ['total_records', 'active_days', 'unique_stations', 'unique_areas']
        user_stats = user_stats.sort_values('total_records', ascending=False)

        # 用户分层
        single_record_users = (user_stats['total_records'] == 1).sum()
        multi_record_users = (user_stats['total_records'] > 1).sum()
        active_users = (user_stats['total_records'] >= 10).sum()
        super_users = (user_stats['total_records'] >= 50).sum()

        # 用户类型识别
        user_types = self._classify_users(user_stats)

        return {
            'user_distribution': {
                'single_record': single_record_users,
                'multi_record': multi_record_users,
                'active': active_users,
                'super': super_users,
                'total': len(user_stats)
            },
            'user_stats_summary': {
                'avg_records_per_user': user_stats['total_records'].mean(),
                'median_records_per_user': user_stats['total_records'].median(),
                'max_records_per_user': user_stats['total_records'].max(),
                'avg_active_days': user_stats['active_days'].mean(),
                'avg_unique_areas': user_stats['unique_areas'].mean()
            },
            'user_types': user_types
        }

    def _classify_users(self, user_stats: pd.DataFrame) -> Dict:
        """用户分类"""
        user_types = {
            'transient_users': 0,      # 瞬时用户（1-2条记录）
            'occasional_users': 0,     # 偶尔用户（3-9条记录）
            'regular_users': 0,        # 常规用户（10-49条记录）
            'heavy_users': 0,          # 重度用户（50+条记录）
            'potential_tourists': 0,   # 潜在游客（跨区域移动）
            'local_residents': 0       # 本地居民（固定区域）
        }

        for _, user in user_stats.iterrows():
            records = user['total_records']
            areas = user['unique_areas']

            # 基于记录数量分类
            if records <= 2:
                user_types['transient_users'] += 1
            elif records <= 9:
                user_types['occasional_users'] += 1
            elif records <= 49:
                user_types['regular_users'] += 1
            else:
                user_types['heavy_users'] += 1

            # 基于行为模式分类
            if areas > 2 and records > 5:
                user_types['potential_tourists'] += 1
            elif areas == 1 and records > 10:
                user_types['local_residents'] += 1

        return user_types

    def _analyze_location_patterns(self) -> Dict:
        """位置模式分析"""
        # 热门区域分析
        area_stats = self.df[self.df['area_code'] != 'UNKNOWN'].groupby('area_code').agg({
            'user_id': ['count', 'nunique'],
            'statis_ymd': 'nunique'
        })

        area_stats.columns = ['total_visits', 'unique_visitors', 'active_days']
        area_stats = area_stats.sort_values('total_visits', ascending=False)

        # 基站分布分析
        station_stats = self.df[self.df['base_station_id'] != ''].groupby('base_station_id').agg({
            'user_id': ['count', 'nunique']
        })
        station_stats.columns = ['total_records', 'unique_users']
        station_stats = station_stats.sort_values('total_records', ascending=False)

        return {
            'area_stats': {
                'total_areas': len(area_stats),
                'top_10_areas': area_stats.head(10).to_dict('index'),
                'avg_visits_per_area': area_stats['total_visits'].mean(),
                'max_visits_area': area_stats['total_visits'].max()
            },
            'station_stats': {
                'total_stations': len(station_stats),
                'top_10_stations': station_stats.head(10).to_dict('index'),
                'avg_records_per_station': station_stats['total_records'].mean(),
                'single_record_stations': (station_stats['total_records'] == 1).sum()
            },
            'coverage_analysis': self._analyze_spatial_coverage()
        }

    def _analyze_spatial_coverage(self) -> Dict:
        """空间覆盖分析"""
        # 区域分布
        area_counts = self.df['area_code'].value_counts()
        known_areas = area_counts[area_counts.index != 'UNKNOWN']

        if len(known_areas) == 0:
            return {'coverage_rate': 0, 'diversity_score': 0}

        # 计算覆盖率和多样性
        coverage_rate = len(known_areas) / 4096  # 假设有4096个可能的区域码
        diversity_score = 1 - (area_counts.std() / area_counts.mean()) if area_counts.mean() > 0 else 0

        return {
            'coverage_rate': min(coverage_rate, 1.0),
            'diversity_score': max(diversity_score, 0),
            'dominant_areas': area_counts.head(5).to_dict()
        }

    def _analyze_temporal_patterns(self) -> Dict:
        """时间模式分析"""
        valid_date_df = self.df[self.df['has_valid_date']]

        if len(valid_date_df) == 0:
            return {'temporal_coverage': 0, 'daily_distribution': {}}

        # 按日期统计
        daily_stats = valid_date_df.groupby(valid_date_df['statis_ymd'].dt.date).agg({
            'user_id': ['count', 'nunique'],
            'base_station_id': 'nunique'
        })
        daily_stats.columns = ['total_records', 'unique_users', 'active_stations']

        # 按星期几统计
        valid_date_df['weekday'] = valid_date_df['statis_ymd'].dt.day_name()
        weekday_stats = valid_date_df.groupby('weekday').size().to_dict()

        # 按小时统计（如果有时分秒信息）
        hourly_stats = {}
        if valid_date_df['statis_ymd'].dt.hour.nunique() > 1:
            hourly_stats = valid_date_df.groupby(valid_date_df['statis_ymd'].dt.hour).size().to_dict()

        return {
            'temporal_coverage': len(daily_stats) / 30,  # 相对于30天的覆盖率
            'daily_stats': {
                'avg_daily_records': daily_stats['total_records'].mean(),
                'max_daily_records': daily_stats['total_records'].max(),
                'min_daily_records': daily_stats['total_records'].min(),
                'peak_day': daily_stats['total_records'].idxmax().strftime('%Y-%m-%d') if len(daily_stats) > 0 else None
            },
            'weekday_distribution': weekday_stats,
            'hourly_distribution': hourly_stats
        }

    def _identify_quality_issues(self) -> List[Dict]:
        """识别数据质量问题"""
        issues = []

        # 检查缺失值问题
        missing_rate = self.df.isnull().sum() / len(self.df)
        high_missing_cols = missing_rate[missing_rate > 0.1].index.tolist()
        if high_missing_cols:
            issues.append({
                'type': 'high_missing_rate',
                'severity': 'high',
                'description': f'字段缺失率过高: {", ".join(high_missing_cols)}',
                'affected_records': int(self.df[high_missing_cols].isnull().any(axis=1).sum()),
                'recommendation': '需要补充或推导这些字段的值'
            })

        # 检查数据分布问题
        single_record_users = (self.df.groupby('user_id').size() == 1).sum()
        if single_record_users / self.df['user_id'].nunique() > 0.3:
            issues.append({
                'type': 'data_sparsity',
                'severity': 'medium',
                'description': f'单点用户比例过高: {single_record_users} ({single_record_users/self.df["user_id"].nunique():.1%})',
                'affected_records': single_record_users,
                'recommendation': '考虑聚合单点用户或增强数据收集策略'
            })

        # 检查时间连续性
        if self.df['statis_ymd'].notna().any():
            date_range = (self.df['statis_ymd'].max() - self.df['statis_ymd'].min()).days
            unique_dates = self.df['statis_ymd'].dt.date.nunique()
            if unique_dates / date_range < 0.5:
                issues.append({
                    'type': 'temporal_gaps',
                    'severity': 'medium',
                    'description': f'时间数据存在较大缺口: 覆盖率 {unique_dates/date_range:.1%}',
                    'affected_records': None,
                    'recommendation': '分析数据缺失的原因，考虑插值或外部数据补充'
                })

        # 检查位置信息质量
        unknown_location_rate = (self.df['base_station_id'] == '').sum() / len(self.df)
        if unknown_location_rate > 0.1:
            issues.append({
                'type': 'location_quality',
                'severity': 'high',
                'description': f'位置信息缺失率过高: {unknown_location_rate:.1%}',
                'affected_records': int((self.df['base_station_id'] == '').sum()),
                'recommendation': '实施位置推断算法或整合外部地理数据'
            })

        return issues

    def _generate_enhancement_recommendations(self) -> List[Dict]:
        """生成数据增强建议"""
        recommendations = []

        # 基于质量问题生成建议
        recommendations.extend([
            {
                'priority': 'high',
                'category': 'data_enrichment',
                'action': '地理位置映射增强',
                'description': '基于基站ID模式和历史数据建立地理位置映射模型',
                'expected_improvement': '提升位置信息覆盖率至80%以上'
            },
            {
                'priority': 'high',
                'category': 'data_cleaning',
                'action': '用户轨迹重构',
                'description': '基于时间序列分析重建用户移动轨迹',
                'expected_improvement': '识别有效用户轨迹，提升分析价值'
            },
            {
                'priority': 'medium',
                'category': 'data_validation',
                'action': '异常值检测和处理',
                'description': '识别和处理数据中的异常值和噪声',
                'expected_improvement': '提高数据质量和分析准确性'
            },
            {
                'priority': 'medium',
                'category': 'data_integration',
                'action': '多源数据融合',
                'description': '整合景区、交通、天气等外部数据',
                'expected_improvement': '丰富分析维度，提升智能体能力'
            },
            {
                'priority': 'low',
                'category': 'data_sampling',
                'action': '数据采样策略优化',
                'description': '针对长尾分布设计智能采样策略',
                'expected_improvement': '平衡分析效果，提升模型性能'
            }
        ])

        return recommendations

    def generate_quality_visualizations(self) -> None:
        """生成数据质量可视化报告"""
        if self.df is None:
            self.load_data()

        # 创建图形
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('山西文旅数据质量分析报告', fontsize=16, fontweight='bold')

        # 1. 用户记录分布
        user_counts = self.df.groupby('user_id').size()
        user_counts_log = np.log10(user_counts + 1)
        axes[0, 0].hist(user_counts_log, bins=30, alpha=0.7, color='skyblue')
        axes[0, 0].set_title('用户记录数量分布（对数尺度）')
        axes[0, 0].set_xlabel('log10(记录数量+1)')
        axes[0, 0].set_ylabel('用户数量')
        axes[0, 0].axvline(user_counts_log.mean(), color='red', linestyle='--', label=f'平均值: {user_counts_log.mean():.2f}')
        axes[0, 0].legend()

        # 2. 热门区域分布
        if 'area_code' in self.df.columns:
            area_counts = self.df['area_code'].value_counts().head(10)
            areas = area_counts.index.tolist()
            counts = area_counts.values
            axes[0, 1].barh(range(len(areas)), counts)
            axes[0, 1].set_yticks(range(len(areas)))
            axes[0, 1].set_yticklabels(areas)
            axes[0, 1].set_title('Top 10 热门区域')
            axes[0, 1].set_xlabel('记录数量')

        # 3. 时间分布
        if self.df['statis_ymd'].notna().any():
            daily_counts = self.df.groupby(self.df['statis_ymd'].dt.date).size()
            axes[0, 2].plot(daily_counts.index, daily_counts.values, marker='o', linestyle='-', alpha=0.7)
            axes[0, 2].set_title('每日记录数量趋势')
            axes[0, 2].set_xlabel('日期')
            axes[0, 2].set_ylabel('记录数量')
            axes[0, 2].tick_params(axis='x', rotation=45)

        # 4. 用户活跃天数分布
        user_active_days = self.df.groupby('user_id')['statis_ymd'].nunique()
        axes[1, 0].hist(user_active_days, bins=30, alpha=0.7, color='lightgreen')
        axes[1, 0].set_title('用户活跃天数分布')
        axes[1, 0].set_xlabel('活跃天数')
        axes[1, 0].set_ylabel('用户数量')
        axes[1, 0].axvline(user_active_days.mean(), color='red', linestyle='--', label=f'平均值: {user_active_days.mean():.1f}')
        axes[1, 0].legend()

        # 5. 数据质量热力图
        quality_matrix = pd.DataFrame({
            '完整性': self.df.notna().mean(),
            '唯一性': [self.df[col].nunique() / len(self.df) for col in self.df.columns]
        }, index=self.df.columns)

        sns.heatmap(quality_matrix.T, annot=True, fmt='.2f', cmap='YlOrRd', ax=axes[1, 1])
        axes[1, 1].set_title('数据质量矩阵')

        # 6. 用户类型分布饼图
        user_stats = self.df.groupby('user_id').agg({
            'base_station_id': 'nunique',
            'statis_ymd': 'count'
        })

        # 简单用户分类
        def classify_user(row):
            if row['statis_ymd'] <= 2:
                return '瞬时用户'
            elif row['base_station_id'] == 1:
                return '固定用户'
            elif row['statis_ymd'] > 10:
                return '活跃用户'
            else:
                return '偶尔用户'

        user_types = user_stats.apply(classify_user, axis=1)
        type_counts = user_types.value_counts()

        axes[1, 2].pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%', startangle=90)
        axes[1, 2].set_title('用户类型分布')

        plt.tight_layout()

        # 保存图形
        output_dir = paths.REPORTS_DIR / 'data_quality_analysis'
        output_dir.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_dir / 'data_quality_report.png', dpi=300, bbox_inches='tight')
        logger.info(f"数据质量可视化报告已保存到: {output_dir / 'data_quality_report.png'}")

        plt.show()

    def generate_enhanced_dataset(self) -> pd.DataFrame:
        """生成增强版数据集"""
        if self.df is None:
            self.load_data()

        enhanced_df = self.df.copy()

        # 1. 用户特征增强
        enhanced_df = self._enhance_user_features(enhanced_df)

        # 2. 位置特征增强
        enhanced_df = self._enhance_location_features(enhanced_df)

        # 3. 时间特征增强
        enhanced_df = self._enhance_temporal_features(enhanced_df)

        # 4. 数据质量评分
        enhanced_df = self._calculate_quality_scores(enhanced_df)

        logger.info(f"数据增强完成: {enhanced_df.shape}")
        return enhanced_df

    def _enhance_user_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """增强用户特征"""
        # 计算用户活跃度指标
        user_stats = df.groupby('user_id').agg({
            'statis_ymd': ['count', 'nunique'],
            'base_station_id': 'nunique',
            'area_code': 'nunique'
        })
        user_stats.columns = ['user_total_records', 'user_active_days', 'user_unique_stations', 'user_unique_areas']

        # 合并用户统计信息
        df = df.merge(user_stats, left_on='user_id', right_index=True, how='left')

        # 用户类型标记
        def classify_user(row):
            if row['user_total_records'] <= 2:
                return 'transient'
            elif row['user_unique_areas'] == 1 and row['user_active_days'] > 10:
                return 'local_resident'
            elif row['user_unique_areas'] > 3 and row['user_total_records'] > 5:
                return 'tourist'
            elif row['user_active_days'] > 20:
                return 'frequent_traveler'
            else:
                return 'occasional'

        df['user_type'] = df.apply(classify_user, axis=1)

        # 用户活跃度评分
        df['user_activity_score'] = (
            np.log1p(df['user_total_records']) * 0.4 +
            df['user_active_days'] / 30 * 0.3 +
            np.log1p(df['user_unique_areas']) * 0.3
        )
        df['user_activity_score'] = df['user_activity_score'].clip(0, 1)

        return df

    def _enhance_location_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """增强位置特征"""
        # 区域访问频率
        area_stats = df.groupby('area_code').agg({
            'user_id': ['count', 'nunique'],
            'statis_ymd': 'nunique'
        })
        area_stats.columns = ['area_total_visits', 'area_unique_visitors', 'area_active_days']

        # 合并区域统计信息
        df = df.merge(area_stats, left_on='area_code', right_index=True, how='left')

        # 区域热度评分
        df['area_popularity_score'] = (
            np.log1p(df['area_total_visits']) * 0.5 +
            df['area_unique_visitors'] / df['area_unique_visitors'].max() * 0.5
        )
        df['area_popularity_score'] = df['area_popularity_score'].clip(0, 1)

        return df

    def _enhance_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """增强时间特征"""
        if df['statis_ymd'].notna().any():
            # 提取时间特征
            df['date'] = df['statis_ymd'].dt.date
            df['weekday'] = df['statis_ymd'].dt.dayofweek
            df['hour'] = df['statis_ymd'].dt.hour
            df['is_weekend'] = df['weekday'].isin([5, 6])
            df['month'] = df['statis_ymd'].dt.month
            df['day_of_month'] = df['statis_ymd'].dt.day

        return df

    def _calculate_quality_scores(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算数据质量评分"""
        def calculate_row_quality(row):
            score = 0

            # 基础完整性 (40%)
            if pd.notna(row['statis_ymd']):
                score += 15
            if row['base_station_id'] != '':
                score += 15
            if pd.notna(row['user_id']):
                score += 10

            # 数据合理性 (30%)
            if pd.notna(row['age']) and 0 < row['age'] < 100:
                score += 10
            if row['user_type'] != 'transient':  # 非瞬时用户更有价值
                score += 10
            if row['area_popularity_score'] > 0.5:  # 热门区域
                score += 10

            # 数据价值性 (30%)
            if row['user_activity_score'] > 0.5:
                score += 15
            if pd.notna(row['user_active_days']) and row['user_active_days'] > 1:
                score += 15

            return score

        df['data_quality_score'] = df.apply(calculate_row_quality, axis=1)

        return df

    def save_enhanced_data(self, df: pd.DataFrame, output_path: str = None):
        """保存增强后的数据"""
        output_path = Path(output_path) if output_path else paths.ENHANCED_SIGNALS_DATA
        df.to_csv(output_path, index=False, encoding='utf-8')
        logger.info(f"增强数据已保存到: {output_path}")

        # 保存质量报告
        report_path = paths.ENHANCED_SIGNALS_QUALITY_REPORT
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(self.quality_report, f, ensure_ascii=False, indent=2, default=str)
        logger.info(f"质量报告已保存到: {report_path}")


# 主程序入口
if __name__ == "__main__":
    print("🔍 开始数据质量分析...")

    # 创建质量增强器
    enhancer = DataQualityEnhancer()

    # 1. 加载数据
    print("\n📊 加载数据...")
    enhancer.load_data()

    # 2. 分析数据质量
    print("\n📋 分析数据质量...")
    quality_report = enhancer.analyze_data_quality()

    # 3. 生成可视化报告
    print("\n📈 生成可视化报告...")
    enhancer.generate_quality_visualizations()

    # 4. 生成增强数据集
    print("\n✨ 生成增强数据集...")
    enhanced_df = enhancer.generate_enhanced_dataset()

    # 5. 保存结果
    print("\n💾 保存结果...")
    enhancer.save_enhanced_data(enhanced_df)

    print("\n✅ 数据质量分析完成!")
    print(f"📊 分析摘要:")
    print(f"   - 总记录数: {quality_report['basic_stats']['total_records']:,}")
    print(f"   - 唯一用户: {quality_report['basic_stats']['unique_users']:,}")
    print(f"   - 唯一基站: {quality_report['basic_stats']['unique_base_stations']:,}")
    print(f"   - 数据覆盖率: {quality_report['basic_stats']['data_completeness']['with_both']:.1%}")
    print(f"   - 识别质量问题: {len(quality_report['quality_issues'])} 个")
    print(f"   - 增强建议: {len(quality_report['enhancement_recommendations'])} 条")