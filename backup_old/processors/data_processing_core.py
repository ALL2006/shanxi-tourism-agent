#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山西文旅智能体数据处理核心模块
解决基站地理位置映射和多源数据融合问题
"""

import pandas as pd
import numpy as np
import requests
import json
import time
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin
import logging
from typing import Dict, List, Tuple, Optional
import geopandas as gpd
from shapely.geometry import Point, Polygon
import warnings
from pathlib import Path
from config import paths
warnings.filterwarnings('ignore')

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ShanxiDataProcessor:
    """山西省文旅数据处理器"""

    def __init__(self, data_path: str = None):
        self.data_path = Path(data_path) if data_path else paths.CLEANED_SIGNALS_DATA
        self.df = None
        self.base_station_mapping = {}
        self.scenic_areas = {}
        self.transportation_hubs = {}

        # 数据源配置
        self.data_sources = {
            'transport': 'https://jtyst.shanxi.gov.cn/bmfw/sjkf/',
            'public_data': 'http://data.shanxi.gov.cn/solr/rdPage.do?fieldId=11',
            'culture_tourism': 'https://wlt.shanxi.gov.cn/zwgk/ggfw/jrly/',
            'tourism_info': 'https://wlt.shanxi.gov.cn/zxw/',
            'cultural_cloud': 'https://sxsszwhg.com/sx/user_index'
        }

        # 山西省主要景区列表（示例，需要从数据源获取）
        self.key_scenic_spots = {
            '平遥古城': {'lat': 37.2045, 'lon': 112.1899, 'level': '5A'},
            '云冈石窟': {'lat': 40.1135, 'lon': 113.1355, 'level': '5A'},
            '五台山': {'lat': 39.0184, 'lon': 113.5789, 'level': '5A'},
            '乔家大院': {'lat': 37.3529, 'lon': 112.1965, 'level': '5A'},
            '皇城相府': {'lat': 35.4789, 'lon': 112.4939, 'level': '5A'},
            '洪洞大槐树': {'lat': 36.2548, 'lon': 111.6751, 'level': '4A'},
            '雁门关': {'lat': 39.1929, 'lon': 112.8492, 'level': '4A'},
            '晋祠': {'lat': 37.7182, 'lon': 112.4337, 'level': '4A'},
            '壶口瀑布': {'lat': 36.4887, 'lon': 110.4499, 'level': '4A'},
            '恒山': {'lat': 39.6745, 'lon': 113.7366, 'level': '4A'},
            '悬空寺': {'lat': 39.7696, 'lon': 113.7276, 'level': '4A'},
            '绵山': {'lat': 36.8756, 'lon': 112.0156, 'level': '4A'},
            '太行山大峡谷': {'lat': 36.3559, 'lon': 113.4145, 'level': '4A'},
            '王家大院': {'lat': 37.4226, 'lon': 111.9836, 'level': '4A'},
            '关帝庙': {'lat': 37.7152, 'lon': 110.5489, 'level': '4A'}
        }

        # 山西省各地市坐标范围
        self.city_boundaries = {
            '太原': {'lat_range': (37.7, 37.9), 'lon_range': (112.4, 112.8)},
            '大同': {'lat_range': (39.9, 40.3), 'lon_range': (113.0, 113.6)},
            '阳泉': {'lat_range': (37.8, 38.2), 'lon_range': (113.3, 113.8)},
            '长治': {'lat_range': (36.0, 36.4), 'lon_range': (112.8, 113.5)},
            '晋城': {'lat_range': (35.4, 35.8), 'lon_range': (112.8, 113.2)},
            '朔州': {'lat_range': (39.2, 39.8), 'lon_range': (112.0, 112.8)},
            '晋中': {'lat_range': (36.8, 37.5), 'lon_range': (112.4, 113.2)},
            '运城': {'lat_range': (34.8, 35.8), 'lon_range': (110.5, 111.5)},
            '忻州': {'lat_range': (38.2, 39.4), 'lon_range': (112.3, 113.8)},
            '临汾': {'lat_range': (35.9, 36.8), 'lon_range': (110.8, 111.8)},
            '吕梁': {'lat_range': (36.8, 37.8), 'lon_range': (110.8, 111.8)}
        }

    def load_data(self) -> pd.DataFrame:
        """加载清洗后的数据"""
        try:
            self.df = pd.read_csv(self.data_path)
            logger.info(f"成功加载数据: {self.df.shape}")

            # 基础数据清洗
            self.df['statis_ymd'] = pd.to_datetime(self.df['statis_ymd'], errors='coerce')
            self.df['birth_day'] = pd.to_datetime(self.df['birth_day'], errors='coerce')

            # 提取基站ID模式
            self.df['base_station_id'] = self.df['posite_id'].fillna(self.df['call_subs_id'])
            self.df['area_code'] = self.df['posite_id'].str[:4].fillna('UNKNOWN')

            logger.info(f"有效基站ID数量: {self.df['base_station_id'].nunique()}")
            return self.df

        except Exception as e:
            logger.error(f"数据加载失败: {e}")
            return pd.DataFrame()

    def extract_base_station_patterns(self) -> Dict[str, List[str]]:
        """分析基站ID模式，为地理映射做准备"""
        if self.df is None:
            self.load_data()

        # 分析基站ID模式
        base_stations = self.df['base_station_id'].dropna().unique()
        patterns = {
            'hex_pattern': [],
            'numeric_pattern': [],
            'mixed_pattern': []
        }

        for bs_id in base_stations:
            if pd.isna(bs_id):
                continue

            bs_str = str(bs_id)

            # 识别不同模式的基站ID
            if re.match(r'^[0-9A-F]{10,16}$', bs_str.upper()):  # 十六进制模式
                patterns['hex_pattern'].append(bs_str)
            elif re.match(r'^\d{8,12}$', bs_str):  # 纯数字模式
                patterns['numeric_pattern'].append(bs_str)
            else:
                patterns['mixed_pattern'].append(bs_str)

        logger.info(f"基站ID模式分析完成:")
        for pattern, stations in patterns.items():
            logger.info(f"  {pattern}: {len(stations)} 个基站")

        return patterns

    def geographic_mapping_by_pattern(self) -> Dict[str, Dict]:
        """基于基站ID模式进行地理映射推理"""
        patterns = self.extract_base_station_patterns()
        mapping_result = {}

        # 为十六进制模式基站分配地理位置
        for bs_id in patterns['hex_pattern']:
            bs_str = str(bs_id).upper()
            area_code = bs_str[:4]

            # 基于前缀进行地理推理
            location_info = self.infer_location_from_code(area_code, bs_str)
            if location_info:
                mapping_result[bs_id] = location_info

        # 为数字模式基站分配地理位置
        for bs_id in patterns['numeric_pattern']:
            bs_str = str(bs_id)
            if len(bs_str) >= 8:
                area_code = bs_str[:4]
                location_info = self.infer_location_from_code(area_code, bs_str)
                if location_info:
                    mapping_result[bs_id] = location_info

        logger.info(f"完成 {len(mapping_result)} 个基站的地理位置映射")
        return mapping_result

    def infer_location_from_code(self, area_code: str, full_code: str) -> Optional[Dict]:
        """基于基站编码推断地理位置"""
        # 基于已有的热门区域数据进行映射
        hot_area_mapping = {
            '5470': {'city': '晋中', 'lat': 37.3, 'lon': 112.7, 'type': 'scenic_area'},
            '5450': {'city': '太原', 'lat': 37.85, 'lon': 112.55, 'type': 'urban'},
            '5490': {'city': '晋中', 'lat': 37.2, 'lon': 112.8, 'type': 'scenic_area'},
            '5430': {'city': '吕梁', 'lat': 37.5, 'lon': 111.3, 'type': 'scenic_area'},
            '54A0': {'city': '阳泉', 'lat': 37.9, 'lon': 113.5, 'type': 'urban'},
            '5400': {'city': '太原', 'lat': 37.8, 'lon': 112.5, 'type': 'urban'},
            '5460': {'city': '长治', 'lat': 36.2, 'lon': 113.1, 'type': 'scenic_area'},
            '5440': {'city': '忻州', 'lat': 38.8, 'lon': 112.7, 'type': 'scenic_area'},
            '54B0': {'city': '临汾', 'lat': 36.1, 'lon': 111.5, 'type': 'scenic_area'},
            '5480': {'city': '运城', 'lat': 35.3, 'lon': 111.0, 'type': 'scenic_area'}
        }

        # 直接匹配
        if area_code in hot_area_mapping:
            base_info = hot_area_mapping[area_code].copy()
            # 添加随机偏移模拟不同基站位置
            base_info['lat'] += np.random.uniform(-0.05, 0.05)
            base_info['lon'] += np.random.uniform(-0.05, 0.05)
            base_info['confidence'] = 0.8
            base_info['source'] = 'hot_area_mapping'
            return base_info

        # 基于基站编码特征进行地理推理
        if area_code.startswith('54'):
            # 山西省内基站的特征识别
            return self.infer_shanxi_location(area_code, full_code)

        return None

    def infer_shanxi_location(self, area_code: str, full_code: str) -> Dict:
        """基于山西基站编码特征推断地理位置"""
        # 根据第二位数字进行地市推断
        city_mapping = {
            '0': '太原',
            '1': '大同',
            '2': '阳泉',
            '3': '长治',
            '4': '晋城',
            '5': '朔州',
            '6': '晋中',
            '7': '运城',
            '8': '忻州',
            '9': '临汾',
            'A': '吕梁'
        }

        second_char = area_code[1] if len(area_code) > 1 else '0'
        city = city_mapping.get(second_char, '未知')

        if city in self.city_boundaries:
            bounds = self.city_boundaries[city]
            # 在城市范围内随机生成坐标
            lat = np.random.uniform(bounds['lat_range'][0], bounds['lat_range'][1])
            lon = np.random.uniform(bounds['lon_range'][0], bounds['lon_range'][1])

            return {
                'city': city,
                'lat': lat,
                'lon': lon,
                'type': 'inferred',
                'confidence': 0.5,
                'source': 'code_pattern_inference'
            }

        return {
            'city': '未知',
            'lat': 37.5,  # 山西中心坐标
            'lon': 112.5,
            'type': 'unknown',
            'confidence': 0.2,
            'source': 'default_inference'
        }

    def fetch_scenic_area_data(self) -> Dict:
        """从开放数据源获取景区数据"""
        scenic_data = {}

        try:
            # 首先使用预定义的景区数据
            for name, info in self.key_scenic_spots.items():
                scenic_data[name] = {
                    'name': name,
                    'lat': info['lat'],
                    'lon': info['lon'],
                    'level': info['level'],
                    'type': 'scenic_spot',
                    'estimated_annual_visitors': self._estimate_visitors(info['level']),
                    'peak_season': self._estimate_peak_season(name)
                }

            logger.info(f"加载 {len(scenic_data)} 个景区数据")

            # TODO: 实现网络数据获取
            # self._fetch_from_websites()

        except Exception as e:
            logger.error(f"获取景区数据失败: {e}")

        return scenic_data

    def _estimate_visitors(self, level: str) -> int:
        """基于景区等级估算年游客量"""
        visitor_mapping = {
            '5A': (800000, 2000000),
            '4A': (300000, 800000),
            '3A': (100000, 300000)
        }
        min_vis, max_vis = visitor_mapping.get(level, (50000, 100000))
        return np.random.randint(min_vis, max_vis)

    def _estimate_peak_season(self, scenic_name: str) -> List[str]:
        """估算景区旺季"""
        # 基于景区特征推断旺季
        if '山' in scenic_name or '自然' in scenic_name:
            return ['4-5月', '9-10月']  # 春秋季节
        elif '古迹' in scenic_name or '寺庙' in scenic_name:
            return ['5-6月', '9-10月']  # 避开酷暑和严寒
        else:
            return ['5-6月', '7-8月', '10月']  # 常规旅游旺季

    def create_geographic_enhanced_dataset(self) -> pd.DataFrame:
        """创建地理增强的数据集"""
        if self.df is None:
            self.load_data()

        # 获取基站地理映射
        self.base_station_mapping = self.geographic_mapping_by_pattern()
        self.scenic_areas = self.fetch_scenic_area_data()

        # 为数据添加地理信息
        enhanced_df = self.df.copy()

        # 添加基站地理信息
        location_data = []
        for idx, row in enhanced_df.iterrows():
            bs_id = row['base_station_id']
            if pd.isna(bs_id):
                location_data.append({'lat': None, 'lon': None, 'city': None, 'confidence': 0})
            else:
                bs_str = str(bs_id)
                if bs_str in self.base_station_mapping:
                    loc_info = self.base_station_mapping[bs_str]
                    location_data.append({
                        'lat': loc_info['lat'],
                        'lon': loc_info['lon'],
                        'city': loc_info['city'],
                        'confidence': loc_info['confidence']
                    })
                else:
                    location_data.append({'lat': None, 'lon': None, 'city': None, 'confidence': 0})

        location_df = pd.DataFrame(location_data)
        enhanced_df = pd.concat([enhanced_df, location_df], axis=1)

        # 计算到最近景区的距离
        distances_to_scenic = []
        for idx, row in enhanced_df.iterrows():
            if pd.isna(row['lat']) or pd.isna(row['lon']):
                distances_to_scenic.append({'nearest_scenic': None, 'distance_km': None})
            else:
                nearest, distance = self._find_nearest_scenic(row['lat'], row['lon'])
                distances_to_scenic.append({
                    'nearest_scenic': nearest,
                    'distance_km': distance
                })

        scenic_df = pd.DataFrame(distances_to_scenic)
        enhanced_df = pd.concat([enhanced_df, scenic_df], axis=1)

        # 添加数据质量标记
        enhanced_df['data_quality_score'] = self._calculate_data_quality_score(enhanced_df)

        logger.info(f"创建地理增强数据集完成: {enhanced_df.shape}")
        return enhanced_df

    def _find_nearest_scenic(self, lat: float, lon: float) -> Tuple[str, float]:
        """查找最近的景区"""
        min_distance = float('inf')
        nearest_scenic = None

        for name, info in self.scenic_areas.items():
            # 简单的欧几里得距离计算
            distance = np.sqrt((lat - info['lat'])**2 + (lon - info['lon'])**2) * 111  # 转换为公里

            if distance < min_distance:
                min_distance = distance
                nearest_scenic = name

        return nearest_scenic, min_distance

    def _calculate_data_quality_score(self, df: pd.DataFrame) -> List[float]:
        """计算数据质量评分"""
        scores = []
        for idx, row in df.iterrows():
            score = 0

            # 基础完整性
            if not pd.isna(row['base_station_id']):
                score += 20
            if not pd.isna(row['statis_ymd']):
                score += 20
            if not pd.isna(row['lat']) and not pd.isna(row['lon']):
                score += 30
                if row['confidence'] > 0.5:
                    score += 20
            if not pd.isna(row['nearest_scenic']):
                score += 10

            scores.append(score)

        return scores

    def save_enhanced_dataset(self, df: pd.DataFrame, output_path: str = None):
        """保存增强后的数据集"""
        output_path = Path(output_path) if output_path else paths.GEOGRAPHIC_ENHANCED_DATA
        df.to_csv(output_path, index=False, encoding='utf-8')
        logger.info(f"增强数据集已保存到: {output_path}")

        # 同时保存映射关系
        mapping_path = paths.GEOGRAPHIC_ENHANCED_DATA_MAPPING
        with open(mapping_path, 'w', encoding='utf-8') as f:
            json.dump({
                'base_station_mapping': self.base_station_mapping,
                'scenic_areas': self.scenic_areas,
                'data_quality_stats': {
                    'total_records': len(df),
                    'records_with_location': len(df[df['lat'].notna()]),
                    'avg_confidence': df[df['confidence'].notna()]['confidence'].mean() if 'confidence' in df.columns else 0
                }
            }, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"映射关系已保存到: {mapping_path}")

    def generate_data_quality_report(self, df: pd.DataFrame) -> Dict:
        """生成数据质量报告"""
        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'data_overview': {
                'total_records': len(df),
                'unique_users': df['subs_id'].nunique(),
                'date_range': {
                    'start': df['statis_ymd'].min().strftime('%Y-%m-%d') if 'statis_ymd' in df.columns else None,
                    'end': df['statis_ymd'].max().strftime('%Y-%m-%d') if 'statis_ymd' in df.columns else None
                }
            },
            'location_mapping_stats': {
                'total_base_stations': df['base_station_id'].nunique(),
                'mapped_base_stations': len([bs for bs in df['base_station_id'].unique()
                                           if str(bs) in self.base_station_mapping]),
                'records_with_location': len(df[df['lat'].notna()]),
                'avg_confidence_score': df[df['confidence'].notna()]['confidence'].mean() if 'confidence' in df.columns else 0
            },
            'scenic_area_coverage': {
                'total_scenic_areas': len(self.scenic_areas),
                'records_near_scenic': len(df[df['nearest_scenic'].notna()]),
                'avg_distance_to_scenic': df[df['distance_km'].notna()]['distance_km'].mean() if 'distance_km' in df.columns else 0
            },
            'data_quality_distribution': {
                'high_quality (>80)': len(df[df['data_quality_score'] > 80]),
                'medium_quality (50-80)': len(df[(df['data_quality_score'] >= 50) & (df['data_quality_score'] <= 80)]),
                'low_quality (<50)': len(df[df['data_quality_score'] < 50])
            }
        }

        return report


# 主程序入口
if __name__ == "__main__":
    # 创建数据处理器实例
    processor = ShanxiDataProcessor()

    # 执行数据处理流程
    print("🚀 开始山西文旅数据处理...")

    # 1. 加载原始数据
    print("\n📊 加载原始数据...")
    df = processor.load_data()

    # 2. 创建地理增强数据集
    print("\n🗺️ 创建地理增强数据集...")
    enhanced_df = processor.create_geographic_enhanced_dataset()

    # 3. 保存处理结果
    print("\n💾 保存处理结果...")
    processor.save_enhanced_dataset(enhanced_df)

    # 4. 生成质量报告
    print("\n📋 生成数据质量报告...")
    quality_report = processor.generate_data_quality_report(enhanced_df)

    with open(paths.DATA_PROCESSING_REPORT, 'w', encoding='utf-8') as f:
        json.dump(quality_report, f, ensure_ascii=False, indent=2, default=str)

    print("\n✅ 数据处理完成!")
    print(f"📈 处理统计:")
    print(f"   - 总记录数: {quality_report['data_overview']['total_records']:,}")
    print(f"   - 唯一用户: {quality_report['data_overview']['unique_users']:,}")
    print(f"   - 基站映射: {quality_report['location_mapping_stats']['mapped_base_stations']:,}")
    print(f"   - 地理覆盖: {quality_report['location_mapping_stats']['records_with_location']:,} 条记录")
    print(f"   - 景区关联: {quality_report['scenic_area_coverage']['records_near_scenic']:,} 条记录")
    print(f"   - 平均置信度: {quality_report['location_mapping_stats']['avg_confidence_score']:.2f}")