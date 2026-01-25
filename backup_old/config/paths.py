"""
项目统一路径配置模块

此模块提供项目中所有路径的统一配置管理，使用pathlib.Path进行路径操作，
确保跨平台兼容性和路径操作的可靠性。
"""

import os
from pathlib import Path
from typing import Dict, List


class DataPaths:
    """数据路径配置类，管理项目中所有目录和文件路径"""

    def __init__(self):
        """初始化路径配置"""
        # 项目根目录
        self.ROOT = Path(__file__).parent.parent
        self.PROJECT_ROOT = self.ROOT

        # 主要目录结构
        self.CONFIG_DIR = self.ROOT / "config"
        self.DATA_DIR = self.ROOT / "data"
        self.OUTPUT_DIR = self.ROOT / "output"
        self.SRC_DIR = self.ROOT / "src"
        self.TESTS_DIR = self.ROOT / "tests"
        self.DOCS_DIR = self.ROOT / "docs"

        # 数据子目录
        self.RAW_DATA_DIR = self.DATA_DIR / "raw"
        self.PROCESSED_DATA_DIR = self.DATA_DIR / "processed"
        self.EXTERNAL_DATA_DIR = self.DATA_DIR / "external"
        self.CACHE_DIR = self.DATA_DIR / "cache"
        self.ENHANCED_DATA_DIR = self.DATA_DIR / "enhanced"

        # 输出子目录
        self.RESULTS_DIR = self.OUTPUT_DIR / "results"
        self.REPORTS_DIR = self.OUTPUT_DIR / "reports"
        self.FIGURES_DIR = self.OUTPUT_DIR / "figures"
        self.LOGS_DIR = self.OUTPUT_DIR / "logs"
        self.MODELS_DIR = self.OUTPUT_DIR / "models"
        self.KNOWLEDGE_BASE_DIR = self.OUTPUT_DIR / "knowledge_base"
        self.VISUALIZATIONS_DIR = self.OUTPUT_DIR / "visualizations"

        # 数据文件
        self.SCENT_SPOT_DATA = self.PROCESSED_DATA_DIR / "scent_spot_data.csv"
        self.HOTEL_DATA = self.PROCESSED_DATA_DIR / "hotel_data.csv"
        self.RESTAURANT_DATA = self.PROCESSED_DATA_DIR / "restaurant_data.csv"

        # 配置文件
        self.DATABASE_CONFIG = self.CONFIG_DIR / "database.yaml"
        self.PROCESSING_CONFIG = self.CONFIG_DIR / "processing.yaml"

        # 输出文件
        self.ANALYSIS_RESULTS = self.RESULTS_DIR / "analysis_results.json"
        self.VISUALIZATION_FIGURES = self.FIGURES_DIR / "visualizations"
        self.METRICS_REPORT = self.REPORTS_DIR / "metrics_report.html"

        # 特定数据文件
        self.CLEANED_SIGNALS = self.PROCESSED_DATA_DIR / "cleaned_signals.csv"
        self.CLEANED_SIGNALS_DATA = self.CLEANED_SIGNALS
        self.ENHANCED_SIGNALS_DATA = self.ENHANCED_DATA_DIR / "enhanced_signals.csv"
        self.ENHANCED_SIGNALS_QUALITY_REPORT = self.PROCESSED_DATA_DIR / "enhanced_signals_quality_report.json"
        self.GEOGRAPHIC_ENHANCED_DATA = self.PROCESSED_DATA_DIR / "geographic_enhanced_data.csv"
        self.GEOGRAPHIC_ENHANCED_DATA_MAPPING = self.PROCESSED_DATA_DIR / "geographic_enhanced_data_mapping.json"
        self.SHANXI_OPEN_DATA = self.EXTERNAL_DATA_DIR / "shanxi_open_data.json"
        self.REAL_FETCHED_DATA = self.EXTERNAL_DATA_DIR / "real_fetched_data.json"
        self.FETCH_METADATA = self.EXTERNAL_DATA_DIR / "fetch_metadata.json"
        self.FINAL_ENHANCED_DATA = self.ENHANCED_DATA_DIR / "final_enhanced_signals.csv"
        self.ENHANCED_FINAL_ENHANCED_DATA = self.ENHANCED_DATA_DIR / "enhanced_final_enhanced_signals.csv"

        # 报告文件
        self.DATA_PROCESSING_REPORT = self.OUTPUT_DIR / "data_processing_report.json"
        self.DATA_QUALITY_REPORT = self.REPORTS_DIR / "data_quality_report.json"
        self.GEOGRAPHIC_MAPPING_REPORT = self.REPORTS_DIR / "geographic_mapping_report.json"
        self.ENHANCED_DATA_QUALITY_REPORT = self.REPORTS_DIR / "enhanced_data_quality_report.json"
        self.ENHANCED_GEOGRAPHIC_MAPPING_REPORT = self.REPORTS_DIR / "enhanced_geographic_mapping_report.json"
        self.FINAL_PIPELINE_REPORT = self.REPORTS_DIR / "final_pipeline_report.json"
        self.FINAL_PIPELINE_REPORT_TXT = self.REPORTS_DIR / "final_pipeline_report.txt"
        self.ENHANCED_FINAL_PIPELINE_REPORT = self.REPORTS_DIR / "enhanced_final_pipeline_report.json"
        self.ENHANCED_FINAL_PIPELINE_REPORT_TXT = self.REPORTS_DIR / "enhanced_final_pipeline_report.txt"

        # 日志文件
        self.APP_LOG = self.LOGS_DIR / "app.log"
        self.ERROR_LOG = self.LOGS_DIR / "error.log"
        self.PERFORMANCE_LOG = self.LOGS_DIR / "performance.log"

    def ensure_directories(self) -> None:
        """
        创建所有必要的目录结构

        此方法会创建所有配置的目录，如果目录已存在则不会报错。
        建议在项目启动时调用此方法确保目录结构完整。
        """
        # 获取所有目录路径
        directories = [
            # 主要目录
            self.CONFIG_DIR,
            self.DATA_DIR,
            self.OUTPUT_DIR,
            self.SRC_DIR,
            self.TESTS_DIR,
            self.DOCS_DIR,

            # 数据子目录
            self.RAW_DATA_DIR,
            self.PROCESSED_DATA_DIR,
            self.ENHANCED_DATA_DIR,
            self.EXTERNAL_DATA_DIR,
            self.CACHE_DIR,

            # 输出子目录
            self.RESULTS_DIR,
            self.REPORTS_DIR,
            self.FIGURES_DIR,
            self.LOGS_DIR,
            self.MODELS_DIR,
            self.KNOWLEDGE_BASE_DIR,
            self.VISUALIZATIONS_DIR,
        ]

        # 创建所有目录
        for directory in directories:
            try:
                directory.mkdir(parents=True, exist_ok=True)
                print(f"目录已确保存在: {directory}")
            except Exception as e:
                print(f"创建目录失败 {directory}: {e}")

    def get_all_directories(self) -> List[Path]:
        """
        获取所有配置的目录路径列表

        Returns:
            List[Path]: 目录路径列表
        """
        return [
            self.CONFIG_DIR,
            self.DATA_DIR,
            self.OUTPUT_DIR,
            self.SRC_DIR,
            self.TESTS_DIR,
            self.DOCS_DIR,
            self.RAW_DATA_DIR,
            self.PROCESSED_DATA_DIR,
            self.ENHANCED_DATA_DIR,
            self.EXTERNAL_DATA_DIR,
            self.CACHE_DIR,
            self.RESULTS_DIR,
            self.REPORTS_DIR,
            self.FIGURES_DIR,
            self.LOGS_DIR,
            self.MODELS_DIR,
            self.KNOWLEDGE_BASE_DIR,
            self.VISUALIZATIONS_DIR,
        ]

    def get_path_info(self) -> Dict[str, str]:
        """
        获取所有路径的信息

        Returns:
            Dict[str, str]: 路径名称到路径字符串的映射
        """
        paths = {}
        for attr_name in dir(self):
            if not attr_name.startswith('_') and attr_name.isupper():
                path_obj = getattr(self, attr_name)
                if isinstance(path_obj, Path):
                    paths[attr_name] = str(path_obj)
        return paths

    def validate_paths(self) -> Dict[str, bool]:
        """
        验证所有目录路径是否存在

        Returns:
            Dict[str, bool]: 路径名称到存在状态的映射
        """
        validation = {}
        for directory in self.get_all_directories():
            validation[str(directory.relative_to(self.ROOT))] = directory.exists()
        return validation

    def __str__(self) -> str:
        """返回路径配置的字符串表示"""
        return f"DataPaths(项目根目录: {self.ROOT})"

    def __repr__(self) -> str:
        """返回路径配置的详细表示"""
        return f"{self.__class__.__name__}(root='{self.ROOT}')"


# 创建全局路径配置实例
paths = DataPaths()