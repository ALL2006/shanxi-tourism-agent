"""
配置模块初始化文件

此文件提供了配置模块的公共接口，导出了路径配置类。
"""

from .paths import DataPaths, paths

__all__ = [
    'DataPaths',
    'paths',
]

# 版本信息
__version__ = '1.0.0'