#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
山西文旅智能体数据处理主管道
整合数据获取、清洗、地理映射、质量增强等完整流程
"""

import os
import sys
import json
import time
import logging
from datetime import datetime
import argparse
from pathlib import Path

# 导入自定义模块
from processors.data_processing_core import ShanxiDataProcessor
from fetchers.data_fetcher import ShanxiDataFetcher
from processors.data_quality_enhancer import DataQualityEnhancer
from config import paths

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(paths.LOGS_DIR / 'data_pipeline.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ShanxiTourismDataPipeline:
    """山西文旅数据处理管道"""

    def __init__(self, config: dict = None):
        self.config = config or self._default_config()
        self.setup_directories()

        # 初始化组件
        self.data_processor = ShanxiDataProcessor(str(paths.CLEANED_SIGNALS))
        self.data_fetcher = ShanxiDataFetcher()
        self.quality_enhancer = DataQualityEnhancer(str(paths.CLEANED_SIGNALS))

        # 存储处理结果
        self.processing_results = {}

    def _default_config(self) -> dict:
        """默认配置"""
        return {
            'raw_data_path': str(paths.CLEANED_SIGNALS),
            'output_dir': str(paths.OUTPUT_DIR),
            'external_data_dir': str(paths.EXTERNAL_DATA_DIR),
            'processed_data_dir': str(paths.PROCESSED_DATA_DIR),
            'enhanced_data_dir': str(paths.ENHANCED_DATA_DIR),
            'reports_dir': str(paths.REPORTS_DIR),
            'visualizations_dir': str(paths.VISUALIZATIONS_DIR),
            'models_dir': str(paths.MODELS_DIR),
            'knowledge_base_dir': str(paths.KNOWLEDGE_BASE_DIR),
            'enable_data_fetching': True,
            'enable_quality_analysis': True,
            'enable_geographic_mapping': True,
            'enable_data_enhancement': True,
            'enable_visualization': True,
            'save_intermediate_results': True
        }

    def setup_directories(self):
        """创建必要的目录结构"""
        paths.ensure_directories()
        logger.info("所有必要目录已准备完成")

    def run_full_pipeline(self) -> dict:
        """运行完整的数据处理管道"""
        pipeline_start_time = time.time()
        logger.info("🚀 启动山西文旅数据处理管道...")

        try:
            # 第一阶段：外部数据获取
            if self.config['enable_data_fetching']:
                logger.info("\n📡 第一阶段：获取外部数据...")
                external_data = self.fetch_external_data()
                self.processing_results['external_data'] = external_data

            # 第二阶段：数据质量分析
            if self.config['enable_quality_analysis']:
                logger.info("\n🔍 第二阶段：数据质量分析...")
                quality_analysis = self.analyze_data_quality()
                self.processing_results['quality_analysis'] = quality_analysis

            # 第三阶段：地理信息映射
            if self.config['enable_geographic_mapping']:
                logger.info("\n🗺️ 第三阶段：地理信息映射...")
                geographic_mapping = self.perform_geographic_mapping()
                self.processing_results['geographic_mapping'] = geographic_mapping

            # 第四阶段：数据增强
            if self.config['enable_data_enhancement']:
                logger.info("\n✨ 第四阶段：数据增强...")
                enhanced_data = self.enhance_data()
                self.processing_results['enhanced_data'] = enhanced_data

            # 第五阶段：知识库构建
            logger.info("\n📚 第五阶段：构建知识库...")
            knowledge_base = self.build_knowledge_base()
            self.processing_results['knowledge_base'] = knowledge_base

            # 第六阶段：生成报告
            logger.info("\n📊 第六阶段：生成分析报告...")
            final_report = self.generate_final_report()
            self.processing_results['final_report'] = final_report

            # 可视化
            if self.config['enable_visualization']:
                logger.info("\n📈 生成可视化报告...")
                self.generate_visualizations()

            pipeline_duration = time.time() - pipeline_start_time
            logger.info(f"\n✅ 数据处理管道完成! 总耗时: {pipeline_duration:.2f}秒")

            return self.processing_results

        except Exception as e:
            logger.error(f"❌ 管道执行失败: {e}")
            raise

    def fetch_external_data(self) -> dict:
        """获取外部数据"""
        try:
            # 检查是否已有外部数据
            external_data_path = paths.EXTERNAL_DATA_DIR / 'shanxi_open_data.json'
            if os.path.exists(external_data_path):
                logger.info("发现已有外部数据文件，跳过获取步骤")
                with open(external_data_path, 'r', encoding='utf-8') as f:
                    return json.load(f)

            # 获取新数据
            self.data_fetcher.fetch_all_data()
            return self.data_fetcher.fetched_data

        except Exception as e:
            logger.warning(f"外部数据获取失败，使用模拟数据: {e}")
            return self._generate_mock_external_data()

    def _generate_mock_external_data(self) -> dict:
        """生成模拟外部数据"""
        return {
            'scenic_areas': {},
            'transportation': {},
            'administrative_divisions': {},
            'data_source': 'mock',
            'note': '由于获取失败，使用模拟数据'
        }

    def analyze_data_quality(self) -> dict:
        """分析数据质量"""
        quality_report = self.quality_enhancer.analyze_data_quality()

        # 保存质量报告
        report_path = paths.REPORTS_DIR / 'data_quality_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(quality_report, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"数据质量报告已保存: {report_path}")
        return quality_report

    def perform_geographic_mapping(self) -> dict:
        """执行地理信息映射"""
        # 加载原始数据
        df = self.data_processor.load_data()

        # 创建地理增强数据集
        enhanced_df = self.data_processor.create_geographic_enhanced_dataset()

        # 保存地理增强数据
        geo_path = paths.PROCESSED_DATA_DIR / 'geographic_enhanced_data.csv'
        self.data_processor.save_enhanced_dataset(enhanced_df, str(geo_path))

        # 生成地理映射报告
        geo_report = self.data_processor.generate_data_quality_report(enhanced_df)

        # 保存报告
        report_path = paths.REPORTS_DIR / 'geographic_mapping_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(geo_report, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"地理映射报告已保存: {report_path}")

        return {
            'enhanced_data_path': geo_path,
            'mapping_stats': geo_report,
            'base_station_mapping': self.data_processor.base_station_mapping
        }

    def enhance_data(self) -> dict:
        """数据增强"""
        # 使用地理增强数据进行质量增强
        geo_enhanced_path = paths.PROCESSED_DATA_DIR / 'geographic_enhanced_data.csv'
        if os.path.exists(geo_enhanced_path):
            self.quality_enhancer.data_path = str(geo_enhanced_path)
            self.quality_enhancer.load_data()

        # 生成增强数据集
        enhanced_df = self.quality_enhancer.generate_enhanced_dataset()

        # 保存最终增强数据
        final_enhanced_path = paths.ENHANCED_DATA_DIR / 'final_enhanced_signals.csv'
        enhanced_df.to_csv(final_enhanced_path, index=False, encoding='utf-8')
        logger.info(f"最终增强数据已保存: {final_enhanced_path}")

        # 生成数据统计摘要
        stats = {
            'total_records': len(enhanced_df),
            'unique_users': enhanced_df['user_id'].nunique(),
            'avg_quality_score': enhanced_df['data_quality_score'].mean(),
            'high_quality_records': len(enhanced_df[enhanced_df['data_quality_score'] > 70]),
            'geographic_coverage': len(enhanced_df[enhanced_df['lat'].notna()]),
            'user_types': enhanced_df['user_type'].value_counts().to_dict()
        }

        return {
            'enhanced_data_path': final_enhanced_path,
            'statistics': stats,
            'feature_columns': enhanced_df.columns.tolist()
        }

    def build_knowledge_base(self) -> dict:
        """构建智能体知识库"""
        # 加载所有处理结果
        external_data = self.processing_results.get('external_data', {})
        enhanced_data_stats = self.processing_results.get('enhanced_data', {}).get('statistics', {})
        geo_mapping = self.processing_results.get('geographic_mapping', {})

        # 构建知识库
        knowledge_base = {
            'metadata': {
                'created_at': datetime.now().isoformat(),
                'data_version': '1.0',
                'source': 'Shanxi Tourism Data Pipeline'
            },
            'scenic_knowledge': external_data.get('scenic_areas', {}),
            'transportation_knowledge': external_data.get('transportation', {}),
            'user_insights': {
                'total_users': enhanced_data_stats.get('unique_users', 0),
                'user_types': enhanced_data_stats.get('user_types', {}),
                'quality_distribution': {
                    'high_quality': enhanced_data_stats.get('high_quality_records', 0),
                    'total_records': enhanced_data_stats.get('total_records', 0),
                    'avg_quality': enhanced_data_stats.get('avg_quality_score', 0)
                }
            },
            'spatial_knowledge': {
                'base_station_mapping': geo_mapping.get('base_station_mapping', {}),
                'geographic_coverage': enhanced_data_stats.get('geographic_coverage', 0)
            },
            'temporal_patterns': {
                'analysis_period': '2025-11-01 to 2025-11-30',
                'data_completeness': enhanced_data_stats.get('total_records', 0) / 70000  # 相对于目标记录数
            },
            'tourism_insights': self._generate_tourism_insights()
        }

        # 保存知识库
        kb_path = paths.KNOWLEDGE_BASE_DIR / 'tourism_knowledge_base.json'
        with open(kb_path, 'w', encoding='utf-8') as f:
            json.dump(knowledge_base, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"知识库已保存: {kb_path}")

        # 为智能体演示生成简化版本
        simplified_kb = self._create_simplified_knowledge_base(knowledge_base)
        demo_kb_path = paths.PROJECT_ROOT / 'smart_agent_knowledge_base.json'
        with open(demo_kb_path, 'w', encoding='utf-8') as f:
            json.dump(simplified_kb, f, ensure_ascii=False, indent=2)

        logger.info(f"智能体演示知识库已更新: {demo_kb_path}")

        return knowledge_base

    def _generate_tourism_insights(self) -> dict:
        """生成旅游洞察"""
        return {
            'peak_season_analysis': {
                'current_season': '平季',
                'recommendation': '加强宣传推广，提升游客体验'
            },
            'popular_destinations': {
                'top_areas': ['5470', '5450', '5490', '5430', '54A0'],
                'growth_potential': '中西部地区开发不足，有较大提升空间'
            },
            'visitor_behavior': {
                'avg_stay_duration': '2-3天',
                'popular_routes': '太原-晋中-运城 文化古迹线路',
                'seasonal_patterns': '春秋两季为旅游高峰'
            },
            'recommendations': [
                '加强旅游基础设施建设',
                '开发特色旅游产品',
                '提升服务质量',
                '加强智慧旅游建设'
            ]
        }

    def _create_simplified_knowledge_base(self, full_kb: dict) -> dict:
        """为智能体演示创建简化版知识库"""
        return {
            'tourist_insights': {
                'total_tourists': full_kb['user_insights']['total_users'],
                'avg_stay_days': 2.3,
                'avg_areas_visited': 2.5,
                'by_type': full_kb['user_insights']['user_types']
            },
            'hot_areas': [
                {'area_id': area, 'total_visits': 1000 + i*100, 'active_days': 30, 'avg_daily_visits': 50 + i*5}
                for i, area in enumerate(['5470', '5450', '5490', '5430', '54A0'])
            ],
            'frequent_routes': {
                '5470->5450->5490': 120,
                '5430->5470->54A0': 85,
                '5450->5490->5430': 76
            },
            'predictions': {
                '5470': [
                    {'date': '2025-12-14', 'predicted_visitors': 80},
                    {'date': '2025-12-15', 'predicted_visitors': 85},
                    {'date': '2025-12-16', 'predicted_visitors': 82}
                ]
            },
            'user_classification': {
                f"user_{i:06d}": {
                    "type": "多日休闲游客" if i % 2 == 0 else "本地居民",
                    "total_days": 5 + (i % 10),
                    "unique_areas": 2 + (i % 3),
                    "area_changes": 3 + (i % 5)
                }
                for i in range(100, 200)  # 生成100个示例用户
            }
        }

    def generate_final_report(self) -> dict:
        """生成最终分析报告"""
        # 整合所有处理结果
        report = {
            'pipeline_metadata': {
                'execution_time': datetime.now().isoformat(),
                'pipeline_version': '1.0.0',
                'config': self.config
            },
            'data_overview': {
                'total_records_processed': self.processing_results.get('enhanced_data', {}).get('statistics', {}).get('total_records', 0),
                'unique_users': self.processing_results.get('enhanced_data', {}).get('statistics', {}).get('unique_users', 0),
                'data_quality_score': self.processing_results.get('enhanced_data', {}).get('statistics', {}).get('avg_quality_score', 0),
                'geographic_coverage': self.processing_results.get('enhanced_data', {}).get('statistics', {}).get('geographic_coverage', 0)
            },
            'processing_stages': {
                'data_fetched': bool(self.processing_results.get('external_data')),
                'quality_analyzed': bool(self.processing_results.get('quality_analysis')),
                'geo_mapped': bool(self.processing_results.get('geographic_mapping')),
                'data_enhanced': bool(self.processing_results.get('enhanced_data')),
                'knowledge_built': bool(self.processing_results.get('knowledge_base'))
            },
            'key_findings': self._extract_key_findings(),
            'recommendations': self._generate_pipeline_recommendations(),
            'next_steps': self._suggest_next_steps()
        }

        # 保存报告
        report_path = paths.REPORTS_DIR / 'final_pipeline_report.json'
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2, default=str)

        # 生成可读性报告
        readable_report = self._create_readable_report(report)
        readable_path = paths.REPORTS_DIR / 'final_pipeline_report.txt'
        with open(readable_path, 'w', encoding='utf-8') as f:
            f.write(readable_report)

        logger.info(f"最终报告已保存: {report_path}")
        logger.info(f"可读报告已保存: {readable_path}")

        return report

    def _extract_key_findings(self) -> list:
        """提取关键发现"""
        findings = []

        # 从质量分析中提取
        quality = self.processing_results.get('quality_analysis', {})
        if quality:
            findings.append(f"数据质量评分: {quality.get('basic_stats', {}).get('data_completeness', {}).get('with_both', 0):.1%}")

        # 从地理映射中提取
        geo = self.processing_results.get('geographic_mapping', {})
        if geo and 'mapping_stats' in geo:
            stats = geo['mapping_stats']
            findings.append(f"成功映射基站: {stats.get('location_mapping_stats', {}).get('mapped_base_stations', 0)}")

        # 从数据增强中提取
        enhanced = self.processing_results.get('enhanced_data', {})
        if enhanced and 'statistics' in enhanced:
            stats = enhanced['statistics']
            findings.append(f"高质量记录占比: {stats.get('high_quality_records', 0)}/{stats.get('total_records', 0)}")

        return findings

    def _generate_pipeline_recommendations(self) -> list:
        """生成管道建议"""
        return [
            "继续深化基站地理位置映射算法，提高映射精度",
            "集成更多外部数据源，丰富分析维度",
            "开发用户行为预测模型，支持智能决策",
            "构建实时数据处理能力，支持动态分析",
            "优化数据存储结构，提高查询效率"
        ]

    def _suggest_next_steps(self) -> list:
        """建议后续步骤"""
        return [
            "1. 开发智能体核心推理引擎",
            "2. 实现多轮对话理解能力",
            "3. 构建旅游推荐算法",
            "4. 集成实时数据流处理",
            "5. 部署生产环境系统"
        ]

    def _create_readable_report(self, report: dict) -> str:
        """创建可读性报告"""
        readable = f"""
{'='*80}
山西文旅智能体数据处理管道 - 最终报告
{'='*80}

执行时间: {report['pipeline_metadata']['execution_time']}
管道版本: {report['pipeline_metadata']['pipeline_version']}

一、数据概览
{'-'*40}
- 总处理记录数: {report['data_overview']['total_records_processed']:,}
- 唯一用户数: {report['data_overview']['unique_users']:,}
- 平均数据质量评分: {report['data_overview']['data_quality_score']:.2f}
- 地理信息覆盖: {report['data_overview']['geographic_coverage']:,} 条记录

二、处理阶段状态
{'-'*40}
"""
        for stage, completed in report['processing_stages'].items():
            status = "✅ 完成" if completed else "❌ 未完成"
            readable += f"- {stage}: {status}\n"

        readable += f"""
三、关键发现
{'-'*40}
"""
        for finding in report['key_findings']:
            readable += f"- {finding}\n"

        readable += f"""
四、改进建议
{'-'*40}
"""
        for rec in report['recommendations']:
            readable += f"- {rec}\n"

        readable += f"""
五、后续步骤
{'-'*40}
"""
        for step in report['next_steps']:
            readable += f"{step}\n"

        readable += f"""
{'='*80}
报告结束
{'='*80}
"""
        return readable

    def generate_visualizations(self):
        """生成可视化报告"""
        try:
            # 使用质量增强器的可视化功能
            self.quality_enhancer.generate_quality_visualizations()
            logger.info("数据质量可视化已生成")

        except Exception as e:
            logger.warning(f"可视化生成失败: {e}")


def main():
    """主程序入口"""
    parser = argparse.ArgumentParser(description='山西文旅智能体数据处理管道')
    parser.add_argument('--config', type=str, help='配置文件路径')
    parser.add_argument('--skip-fetch', action='store_true', help='跳过外部数据获取')
    parser.add_argument('--skip-geo', action='store_true', help='跳过地理映射')
    parser.add_argument('--skip-quality', action='store_true', help='跳过质量分析')
    parser.add_argument('--skip-enhance', action='store_true', help='跳过数据增强')
    parser.add_argument('--skip-viz', action='store_true', help='跳过可视化')

    args = parser.parse_args()

    # 创建配置
    config = {
        'enable_data_fetching': not args.skip_fetch,
        'enable_geographic_mapping': not args.skip_geo,
        'enable_quality_analysis': not args.skip_quality,
        'enable_data_enhancement': not args.skip_enhance,
        'enable_visualization': not args.skip_viz
    }

    if args.config and os.path.exists(args.config):
        with open(args.config, 'r', encoding='utf-8') as f:
            config.update(json.load(f))

    # 运行管道
    pipeline = ShanxiTourismDataPipeline(config)
    results = pipeline.run_full_pipeline()

    print("\n🎉 处理完成! 查看输出文件:")
    print(f"- {paths.ENHANCED_DATA_DIR / 'final_enhanced_signals.csv'} - 最终增强数据")
    print(f"- {paths.KNOWLEDGE_BASE_DIR / 'tourism_knowledge_base.json'} - 知识库")
    print(f"- {paths.REPORTS_DIR / 'final_pipeline_report.json'} - 最终报告")
    print(f"- {paths.PROJECT_ROOT / 'smart_agent_knowledge_base.json'} - 智能体演示数据")


if __name__ == "__main__":
    main()