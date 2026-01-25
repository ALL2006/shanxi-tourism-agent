#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据服务模块
提供统一的数据访问接口
"""

from .base_data_service import (
    BaseDataService,
    DataWithMetadata,
    DataSourceInterface
)

from .data_source_config import (
    DataSourceType,
    DataQuality,
    DataSourceMetadata,
    DATA_FIELD_CONFIGS,
    get_field_metadata,
    get_data_source_status_summary
)

from .real_data_service_v2 import (
    RealDataServiceV2,
    RealDataService,
    real_data_service,
    real_data_service_v2
)

from .demo_data_service import (
    DemoDataService,
    DemoDataServiceCompat,
    demo_data_service
)

from .service_factory import (
    DataServiceFactory,
    get_data_service,
    set_demo_mode,
    is_demo_mode,
    get_service_status,
    check_real_data,
    data_service
)

__all__ = [
    # 基础类
    'BaseDataService',
    'DataWithMetadata',
    'DataSourceInterface',

    # 配置
    'DataSourceType',
    'DataQuality',
    'DataSourceMetadata',
    'DATA_FIELD_CONFIGS',
    'get_field_metadata',
    'get_data_source_status_summary',

    # 真实数据服务
    'RealDataServiceV2',
    'RealDataService',
    'real_data_service',
    'real_data_service_v2',

    # 演示数据服务
    'DemoDataService',
    'DemoDataServiceCompat',
    'demo_data_service',

    # 服务工厂
    'DataServiceFactory',
    'get_data_service',
    'set_demo_mode',
    'is_demo_mode',
    'get_service_status',
    'check_real_data',
    'data_service',
]
