#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据服务工厂模块
根据数据可用性自动选择真实数据服务或演示数据服务
提供统一的数据访问接口
"""

import logging
from pathlib import Path
from typing import Optional

from .real_data_service_v2 import RealDataServiceV2
from .demo_data_service import DemoDataService
from .base_data_service import BaseDataService

logger = logging.getLogger(__name__)


class DataServiceFactory:
    """
    数据服务工厂

    根据数据文件是否可用，智能选择真实数据服务或演示数据服务
    """

    # 单例实例
    _instance: Optional['DataServiceFactory'] = None
    _service: Optional[BaseDataService] = None
    _demo_mode: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """初始化数据服务工厂"""
        if self._service is None:
            self._auto_select_service()

    @staticmethod
    def set_demo_mode(enabled: bool = True):
        """
        设置演示模式

        Args:
            enabled: 是否启用演示模式
        """
        DataServiceFactory._demo_mode = enabled
        DataServiceFactory._service = None  # 重置服务

        if enabled:
            logger.info("🎭 演示模式已启用")
        else:
            logger.info("✅ 真实数据模式已启用")
            DataServiceFactory()._auto_select_service()

    @staticmethod
    def is_demo_mode() -> bool:
        """是否为演示模式"""
        return DataServiceFactory._demo_mode

    @staticmethod
    def get_service() -> BaseDataService:
        """
        获取当前数据服务实例

        Returns:
            BaseDataService: 数据服务实例
        """
        if DataServiceFactory._service is None:
            factory = DataServiceFactory()
            factory._auto_select_service()

        return DataServiceFactory._service

    @staticmethod
    def get_real_service():
        """强制获取真实数据服务"""
        return RealDataServiceV2()

    @staticmethod
    def get_demo_service():
        """强制获取演示数据服务"""
        return DemoDataService()

    @staticmethod
    def check_data_availability() -> dict:
        """
        检查数据可用性

        Returns:
            dict: 数据可用性状态
        """
        from config import paths

        final_data_path = paths.FINAL_ENHANCED_DATA

        data_exists = Path(final_data_path).exists()

        if data_exists:
            # 检查文件是否有内容
            try:
                import pandas as pd
                df = pd.read_csv(final_data_path)
                record_count = len(df)
                user_count = df['subs_id'].nunique() if 'subs_id' in df.columns else 0

                return {
                    'available': True,
                    'file_path': str(final_data_path),
                    'record_count': record_count,
                    'user_count': user_count,
                    'status': 'data_loaded',
                    'message': f'✅ 真实数据可用：{record_count:,} 条记录，{user_count:,} 个用户'
                }
            except Exception as e:
                return {
                    'available': False,
                    'file_path': str(final_data_path),
                    'status': 'file_corrupted',
                    'message': f'⚠️ 数据文件损坏：{str(e)}'
                }
        else:
            return {
                'available': False,
                'file_path': str(final_data_path),
                'status': 'file_not_found',
                'message': '⚠️ 真实数据文件不存在，将使用演示数据'
            }

    def _auto_select_service(self):
        """自动选择数据服务"""
        # 如果手动设置了演示模式，使用演示服务
        if DataServiceFactory._demo_mode:
            DataServiceFactory._service = DemoDataService()
            logger.info("🎭 使用演示数据服务（演示模式）")
            return

        # 检查真实数据可用性
        availability = self.check_data_available()

        if availability['available']:
            DataServiceFactory._service = RealDataServiceV2()
            logger.info(f"✅ 使用真实数据服务: {availability['message']}")
        else:
            DataServiceFactory._service = DemoDataService()
            logger.warning(f"⚠️ 使用演示数据服务: {availability['message']}")

    def check_data_available(self) -> dict:
        """检查数据是否可用（实例方法）"""
        return self.check_data_availability()

    def get_status(self) -> dict:
        """
        获取当前数据服务状态

        Returns:
            dict: 服务状态信息
        """
        service = self.get_service()
        availability = self.check_data_availability()

        return {
            'service_name': service.service_name,
            'service_type': 'demo' if isinstance(service, DemoDataService) else 'real',
            'demo_mode': self.is_demo_mode(),
            'data_available': availability['available'],
            'data_status': availability['status'],
            'message': availability['message']
        }


# 便捷函数
def get_data_service() -> BaseDataService:
    """
    获取数据服务实例（便捷函数）

    Returns:
        BaseDataService: 数据服务实例
    """
    return DataServiceFactory.get_service()


def set_demo_mode(enabled: bool = True):
    """
    设置演示模式（便捷函数）

    Args:
        enabled: 是否启用演示模式
    """
    DataServiceFactory.set_demo_mode(enabled)


def is_demo_mode() -> bool:
    """
    检查是否为演示模式（便捷函数）

    Returns:
        bool: 是否为演示模式
    """
    return DataServiceFactory.is_demo_mode()


def get_service_status() -> dict:
    """
    获取服务状态（便捷函数）

    Returns:
        dict: 服务状态信息
    """
    return DataServiceFactory().get_status()


def check_real_data() -> dict:
    """
    检查真实数据可用性（便捷函数）

    Returns:
        dict: 数据可用性状态
    """
    return DataServiceFactory.check_data_availability()


# 全局服务实例（使用工厂创建）
data_service = get_data_service()


if __name__ == "__main__":
    print("=" * 60)
    print("数据服务工厂测试")
    print("=" * 60)

    # 测试1：检查数据可用性
    print("\n1. 检查数据可用性:")
    availability = check_real_data()
    print(f"   数据可用: {availability['available']}")
    print(f"   状态: {availability['status']}")
    print(f"   消息: {availability['message']}")

    # 测试2：获取服务状态
    print("\n2. 当前服务状态:")
    status = get_service_status()
    print(f"   服务名称: {status['service_name']}")
    print(f"   服务类型: {status['service_type']}")
    print(f"   演示模式: {status['demo_mode']}")

    # 测试3：测试数据获取
    print("\n3. 测试数据获取:")
    service = get_data_service()
    heatmap = service.get_realtime_heatmap()
    print(f"   数据源: {heatmap.get_source_info()}")
    print(f"   数据点数: {len(heatmap.get_data().get('data', []))}")

    # 测试4：切换到演示模式
    print("\n4. 切换到演示模式:")
    set_demo_mode(True)
    status = get_service_status()
    print(f"   服务名称: {status['service_name']}")
    print(f"   服务类型: {status['service_type']}")

    heatmap = service.get_realtime_heatmap()
    print(f"   数据源: {heatmap.get_source_info()}")
