"""
数据服务工厂
根据配置创建对应的数据服务实例
"""
from typing import Optional
from ..config.settings import settings
from .base_service import DataServiceBase
from .mock_service import MockDataService
from .real_service import RealDataService


def get_data_service(source: Optional[str] = None) -> DataServiceBase:
    """
    获取数据服务实例

    Args:
        source: 数据源类型（"mock" 或 "real"）
               如果为None，则使用配置文件中的设置

    Returns:
        DataServiceBase: 数据服务实例
    """
    # 如果指定了source，使用指定的；否则使用配置文件
    data_source = source or settings.DATA_SOURCE

    if data_source == "real":
        return RealDataService()
    else:
        # 默认返回mock服务
        return MockDataService()


# 注意：移除了全局的 default_data_service，避免在模块导入时创建实例
# 每次调用 get_data_service() 都会根据当前配置创建新实例
