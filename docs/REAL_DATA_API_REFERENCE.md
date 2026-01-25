# 真实数据接入接口文档

## 概述

本文档详细说明了为接入真实数据预留的所有接口和扩展点。

---

## 一、标准数据接口层

### 1.1 DataSourceInterface - 数据源标准接口

**位置**：`src/data/base_data_service.py`

**定义**：所有数据服务应实现的标准方法

```python
class DataSourceInterface:
    """数据源接口 - 定义标准的数据获取方法"""

    @staticmethod
    def get_realtime_heatmap() -> DataWithMetadata:
        """获取实时热力图数据"""
        raise NotImplementedError

    @staticmethod
    def get_scenic_spot_analysis(spot_name: str = None) -> DataWithMetadata:
        """获取景点分析数据"""
        raise NotImplementedError

    @staticmethod
    def get_visitor_forecast(spot_name: str, days: int = 7) -> DataWithMetadata:
        """获取客流预测数据"""
        raise NotImplementedError

    @staticmethod
    def get_visitor_flow_analysis() -> DataWithMetadata:
        """获取游客流动分析"""
        raise NotImplementedError

    @staticmethod
    def get_visitor_portrait() -> DataWithMetadata:
        """获取游客画像数据"""
        raise NotImplementedError

    @staticmethod
    def get_intercity_flow() -> DataWithMetadata:
        """获取城市间流动数据"""
        raise NotImplementedError
```

**接入方式**：实现这些方法以提供真实数据

---

### 1.2 可接入的数据字段

| 接口方法 | 当前状态 | 接入点 | 数据类型 |
|----------|----------|--------|----------|
| `get_realtime_heatmap()` | 🟢 真实数据 | RealDataService.get_realtime_heatmap | 实时客流 |
| `get_scenic_spot_analysis()` | 🟡 混合数据 | RealDataService.get_scenic_spot_analysis | 景区分析 |
| `get_visitor_forecast()` | 🔴 模拟数据 | EnhancedDataService.get_scenic_spot_forecast | 客流预测 |
| `get_visitor_flow_analysis()` | 🔴 模拟数据 | EnhancedDataService.get_tourist_flow_analysis | 流动分析 |
| `get_visitor_portrait()` | 🟡 混合数据 | EnhancedDataService.get_tourist_portrait | 用户画像 |
| `get_intercity_flow()` | 🔴 模拟数据 | RealDataService.get_tourist_flow_analysis | 城市流动 |

---

## 二、基础服务层

### 2.1 BaseDataService - 数据服务基类

**位置**：`src/data/base_data_service.py`

**继承此类**，获得以下能力：

```python
from src.data.base_data_service import BaseDataService

class MyRealDataSource(BaseDataService):
    def __init__(self):
        super().__init__("我的数据服务")

    def get_my_data(self):
        # 获取真实数据
        real_data = fetch_from_api()

        # 创建元数据
        metadata = DataSourceMetadata(
            source_type=DataSourceType.EXTERNAL_API,
            quality=DataQuality.HIGH,
            description="我的真实数据",
            confidence_score=0.95,
            api_endpoint="https://api.example.com/data",
            notes="来自可靠的第三方API"
        )

        # 包装并返回
        return self.wrap_with_metadata(real_data, "my_field", metadata)
```

**提供的功能**：

| 方法 | 功能 | 用途 |
|------|------|------|
| `wrap_with_metadata()` | 包装数据并添加元数据 | 统一数据返回格式 |
| `log_data_access()` | 记录数据访问 | 自动追踪模拟数据使用 |
| `get_data_warnings()` | 获取警告列表 | 收集所有模拟数据警告 |
| `render_warnings_html()` | 渲染HTML警告 | 用于Web界面显示 |

---

## 三、元数据配置系统

### 3.1 DATA_FIELD_CONFIGS - 全局配置字典

**位置**：`src/data/data_source_config.py`

**用途**：为每个数据字段配置元数据

```python
# 添加新的数据字段配置
DATA_FIELD_CONFIGS["my_new_field"] = DataSourceMetadata(
    source_type=DataSourceType.EXTERNAL_API,     # 数据源类型
    quality=DataQuality.HIGH,                    # 数据质量
    description="新接入的真实数据",              # 描述
    last_updated=datetime.now(),                 # 最后更新时间
    record_count=10000,                          # 记录数
    confidence_score=0.95,                       # 置信度
    api_endpoint="https://api.example.com/data", # API端点
    requires_api_key=True,                       # 是否需要API密钥
    notes="可靠的第三方数据源"                   # 备注
)
```

**已预留的配置字段**：

| 配置项 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| `source_type` | DataSourceType | 数据源类型 | EXTERNAL_API |
| `quality` | DataQuality | 数据质量 | HIGH/MEDIUM/LOW |
| `description` | str | 字段描述 | "景区承载量数据" |
| `last_updated` | datetime | 最后更新时间 | datetime(2025, 1, 1) |
| `record_count` | int | 记录数量 | 10000 |
| `confidence_score` | float | 置信度 0-1 | 0.95 |
| `api_endpoint` | str | API端点 | "https://api..." |
| `requires_api_key` | bool | 是否需要API密钥 | True |
| `data_file` | str | 数据文件路径 | "data/external/..." |
| `notes` | str | 备注说明 | "来自文旅局官方数据" |

---

## 四、具体接入场景

### 场景1：接入基站位置数据

**当前状态**：随机偏移模拟（置信度20%）

**接口位置**：`data_processing_core.py:infer_location_from_code()`

**接入方式**：

```python
# 方式1：直接替换函数
def infer_location_from_code(self, area_code: str, full_code: str) -> Optional[Dict]:
    """基于基站ID推断地理位置 - 接入真实数据"""

    # 尝试从真实数据库查询
    real_location = query_base_station_database(full_code)
    if real_location:
        return {
            'city': real_location['city'],
            'lat': real_location['lat'],
            'lon': real_location['lon'],
            'confidence': 1.0,
            'source': 'operator_database'
        }

    # 回退到原有推断逻辑
    return self._fallback_inference(area_code, full_code)

# 方式2：从外部API获取
def query_base_station_database(base_station_id: str) -> Optional[Dict]:
    """从运营商或第三方API查询基站位置"""
    import requests

    # 使用第三方基站定位API
    response = requests.get(
        f"https://api.bs_location.com/v1/query",
        params={'bs_id': base_station_id},
        headers={'Authorization': f'Bearer {API_KEY}'}
    )

    if response.status_code == 200:
        data = response.json()
        return {
            'city': data['city'],
            'lat': data['latitude'],
            'lon': data['longitude'],
            'accuracy': data['accuracy_meters']
        }
    return None
```

**更新元数据配置**：

```python
# 在 data_source_config.py 中更新
DATA_FIELD_CONFIGS["base_station_location"] = DataSourceMetadata(
    source_type=DataSourceType.EXTERNAL_API,  # 改为外部API
    quality=DataQuality.HIGH,                 # 改为高质量
    description="基站地理位置数据",
    confidence_score=0.95,                    # 置信度提升到95%
    api_endpoint="https://api.bs_location.com/v1/query",
    requires_api_key=True,
    notes="来自运营商基站位置数据库"
)
```

---

### 场景2：接入客流预测模型

**当前状态**：随机数生成（置信度10%）

**接口位置**：`enhanced_data_service_v2.py:get_scenic_spot_forecast()`

**接入方式**：

```python
# 创建预测模型服务
class VisitorForecastModel(BaseDataService):
    """客流预测模型服务"""

    def __init__(self):
        super().__init__("客流预测模型")
        self.model = None
        self.load_model()

    def load_model(self):
        """加载预测模型"""
        from statsmodels.tsa.arima.model import ARIMA
        import joblib

        # 尝试加载已训练的模型
        try:
            self.model = joblib.load('models/visitor_forecast_model.pkl')
            self.is_model_loaded = True
        except:
            self.is_model_loaded = False

    def predict(self, spot_name: str, days: int = 7) -> Dict:
        """执行预测"""
        # 获取历史数据
        historical_data = self._get_historical_data(spot_name, days_lookback=30)

        if self.is_model_loaded:
            # 使用真实模型预测
            forecast = self.model.forecast(steps=days)

            # 创建真实数据元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.REAL_SIGNAL,
                quality=DataQuality.HIGH,
                description=f"{spot_name}客流预测",
                confidence_score=0.85,  # 模型置信度
                notes="基于ARIMA时序模型预测"
            )
        else:
            # 模型未加载，回退到简单预测
            forecast = self._simple_forecast(historical_data, days)

            # 创建估算数据元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.ESTIMATED,
                quality=DataQuality.MEDIUM,
                description=f"{spot_name}客流预测",
                confidence_score=0.6,
                notes="基于历史均值的简单预测（模型未加载）"
            )

        return self.wrap_with_metadata(forecast, "visitor_forecast", metadata)

    def _get_historical_data(self, spot_name: str, days_lookback: int):
        """获取历史数据"""
        # 从真实信令数据中获取
        pass

# 在增强数据服务中使用
class EnhancedDataServiceV2(BaseDataService):
    def __init__(self):
        super().__init__("增强数据服务")
        self.data = None
        self.load_data()

        # 注入预测模型
        self.forecast_model = VisitorForecastModel()

    def get_scenic_spot_forecast(self, spot_name: str, days: int = 7) -> DataWithMetadata:
        """获取景点客流预测 - 使用真实模型"""
        return self.forecast_model.predict(spot_name, days)
```

---

### 场景3：接入游客归属地统计

**当前状态**：固定比例模拟（置信度0%）

**接口位置**：`enhanced_data_service_v2.py:get_tourist_portrait()`

**接入方式**：

```python
class VisitorSourceAnalyzer(BaseDataService):
    """游客来源地分析服务"""

    def __init__(self):
        super().__init__("游客来源地分析")
        self.province_mapping = self._load_province_mapping()

    def _load_province_mapping(self) -> Dict:
        """加载号码前7位到省份的映射"""
        return {
            # 北京
            '130': '北京', '131': '北京', '132': '北京', '133': '北京',
            '134': '北京', '135': '北京', '136': '北京', '137': '北京',
            '138': '北京', '139': '北京', '170': '北京', '171': '北京',
            # 河北
            '150': '河北', '151': '河北', '152': '河北', '153': '河北',
            # ... 更多省份映射
        }

    def analyze_source_distribution(self, phone_numbers: List[str]) -> Dict:
        """分析手机号码的来源地分布"""
        source_count = {}

        for phone in phone_numbers:
            # 获取前7位
            prefix = phone[:7]

            # 查询归属地
            province = self.province_mapping.get(prefix[:3], '其他')

            source_count[province] = source_count.get(province, 0) + 1

        # 计算百分比
        total = len(phone_numbers)
        distribution = {
            province: count / total * 100
            for province, count in source_count.items()
        }

        # 创建真实数据元数据
        metadata = DataSourceMetadata(
            source_type=DataSourceType.REAL_SIGNAL,
            quality=DataQuality.HIGH,
            description="游客来源地分布",
            confidence_score=0.95,
            notes="基于手机号码归属地分析"
        )

        return self.wrap_with_metadata(distribution, "visitor_source_distribution", metadata)

    def calculate_outside_province_ratio(self, phone_numbers: List[str]) -> DataWithMetadata:
        """计算跨省游客比例"""
        shanxi_prefixes = ['134', '135', '136', '137', '138', '139', '150', '151', '152', '170', '171', '172']

        outside_count = 0
        for phone in phone_numbers:
            if phone[:3] not in shanxi_prefixes:
                outside_count += 1

        ratio = outside_count / len(phone_numbers)

        # 创建真实数据元数据
        metadata = DataSourceMetadata(
            source_type=DataSourceType.REAL_SIGNAL,
            quality=DataQuality.HIGH,
            description="跨省游客比例",
            confidence_score=0.98,
            notes="基于号码归属地判断"
        )

        return self.wrap_with_metadata({'ratio': ratio}, "outside_province_ratio", metadata)
```

---

### 场景4：接入景区承载量数据

**当前状态**：按等级估算（置信度50%）

**接口位置**：`real_data_service_v2.py:_estimate_capacity()`

**接入方式**：

```python
# 创建景区配置文件
# config/scenic_capacity.json
{
    "平遥古城": {
        "daily_capacity": 30000,
        "hourly_capacity": 5000,
        "source": "平遥古城官网",
        "last_updated": "2025-01-01"
    },
    "云冈石窟": {
        "daily_capacity": 20000,
        "hourly_capacity": 3000,
        "source": "云冈石窟管委会",
        "last_updated": "2025-01-01"
    },
    "五台山": {
        "daily_capacity": 25000,
        "hourly_capacity": 4000,
        "source": "五台山景区管理局",
        "last_updated": "2025-01-01"
    }
}

# 在服务中使用
class ScenicCapacityService(BaseDataService):
    """景区承载量服务"""

    def __init__(self):
        super().__init__("景区承载量服务")
        self.capacity_data = self._load_capacity_data()

    def _load_capacity_data(self) -> Dict:
        """加载景区承载量配置"""
        import json
        from pathlib import Path

        config_file = Path("config/scenic_capacity.json")
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def get_capacity(self, scenic_name: str) -> DataWithMetadata:
        """获取景区承载量"""
        if scenic_name in self.capacity_data:
            # 使用真实配置数据
            data = self.capacity_data[scenic_name]

            # 创建静态数据库元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.STATIC_DATABASE,
                quality=DataQuality.HIGH,
                description=f"{scenic_name}承载量",
                confidence_score=0.95,
                data_file="config/scenic_capacity.json",
                notes=f"来自{data['source']}的官方数据"
            )

            return self.wrap_with_metadata(data, "scenic_capacity", metadata)
        else:
            # 回退到估算
            estimated = self._estimate_by_level(scenic_name)

            metadata = DataSourceMetadata(
                source_type=DataSourceType.ESTIMATED,
                quality=DataQuality.MEDIUM,
                description=f"{scenic_name}承载量（估算）",
                confidence_score=0.5,
                notes="按景区等级估算，建议补充官方数据"
            )

            return self.wrap_with_metadata(estimated, "scenic_capacity", metadata)
```

---

### 场景5：接入外部API数据

**通用接入方式**：

```python
# 创建外部API适配器
class ExternalAPIAdapter(BaseDataService):
    """外部API通用适配器"""

    def __init__(self, api_config: Dict):
        super().__init__(f"API适配器-{api_config['name']}")
        self.api_endpoint = api_config['endpoint']
        self.api_key = api_config.get('api_key')
        self.headers = api_config.get('headers', {})

    def fetch_data(self, params: Dict = None) -> DataWithMetadata:
        """从API获取数据"""
        import requests
        from datetime import datetime

        try:
            # 发起请求
            response = requests.get(
                self.api_endpoint,
                params=params,
                headers={**self.headers, 'Authorization': f'Bearer {self.api_key}'},
                timeout=30
            )

            if response.status_code == 200:
                data = response.json()

                # 创建真实数据元数据
                metadata = DataSourceMetadata(
                    source_type=DataSourceType.EXTERNAL_API,
                    quality=DataQuality.HIGH,
                    description="外部API数据",
                    last_updated=datetime.now(),
                    confidence_score=0.95,
                    api_endpoint=self.api_endpoint,
                    requires_api_key=True,
                    notes=f"成功从 {self.api_endpoint} 获取数据"
                )

                return self.wrap_with_metadata(data, "external_api_data", metadata)
            else:
                # API请求失败，返回回退数据
                raise Exception(f"API返回错误: {response.status_code}")

        except Exception as e:
            # 创建失败元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.FALLBACK,
                quality=DataQuality.UNKNOWN,
                description="API请求失败",
                notes=f"错误: {str(e)}"
            )

            # 返回空数据
            return self.wrap_with_metadata({}, "external_api_data", metadata)

# 使用示例
weather_api = ExternalAPIAdapter({
    'name': '天气API',
    'endpoint': 'https://api.weather.com/v1/current',
    'api_key': os.getenv('WEATHER_API_KEY')
})

weather_data = weather_api.fetch_data({'city': '太原'})
```

---

## 五、配置化接入

### 5.1 环境变量配置

```python
# config/api_config.py
import os
from typing import Dict, Optional

class APIConfig:
    """API配置管理"""

    # 基站位置API
    BASE_STATION_API_KEY = os.getenv('BASE_STATION_API_KEY')
    BASE_STATION_API_ENDPOINT = os.getenv('BASE_STATION_API_ENDPOINT',
                                           'https://api.bs_location.com/v1')

    # 天气API
    WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
    WEATHER_API_ENDPOINT = os.getenv('WEATHER_API_ENDPOINT',
                                      'https://api.weather.com')

    # 地图API
    MAP_API_KEY = os.getenv('MAP_API_KEY')  # 高德/百度地图
    MAP_API_ENDPOINT = os.getenv('MAP_API_ENDPOINT')

    # 文旅局API
    TOURISM_API_KEY = os.getenv('TOURISM_API_KEY')
    TOURISM_API_ENDPOINT = os.getenv('TOURISM_API_ENDPOINT',
                                      'https://api.sx-tourism.gov.cn')

    @classmethod
    def get_config(cls, api_name: str) -> Dict:
        """获取指定API的配置"""
        config = {
            'base_station': {
                'endpoint': cls.BASE_STATION_API_ENDPOINT,
                'api_key': cls.BASE_STATION_API_KEY,
                'headers': {'User-Agent': 'ShanxiTourism/1.0'}
            },
            'weather': {
                'endpoint': cls.WEATHER_API_ENDPOINT,
                'api_key': cls.WEATHER_API_KEY
            },
            'map': {
                'endpoint': cls.MAP_API_ENDPOINT,
                'api_key': cls.MAP_API_KEY
            },
            'tourism': {
                'endpoint': cls.TOURISM_API_ENDPOINT,
                'api_key': cls.TOURISM_API_KEY
            }
        }
        return config.get(api_name, {})
```

### 5.2 数据源切换配置

```python
# config/data_source_switch.py
from enum import Enum

class DataSourceMode(Enum):
    MOCK = "mock"           # 模拟模式
    REAL = "real"           # 真实数据模式
    HYBRID = "hybrid"       # 混合模式

class DataSourceSwitch:
    """数据源切换管理"""

    def __init__(self):
        # 从环境变量读取模式
        self.mode = DataSourceMode(os.getenv('DATA_SOURCE_MODE', 'hybrid'))

    def should_use_real_data(self, field_name: str) -> bool:
        """判断是否应该使用真实数据"""
        if self.mode == DataSourceMode.REAL:
            return True
        elif self.mode == DataSourceMode.MOCK:
            return False
        else:  # HYBRID
            # 混合模式：只对特定字段使用真实数据
            real_data_fields = ['realtime_heatmap', 'scenic_spot_analysis']
            return field_name in real_data_fields
```

---

## 六、接入检查清单

接入新数据源时，请确保完成以下步骤：

### ✅ 必须完成

- [ ] 实现对应的数据获取方法
- [ ] 创建正确的 `DataSourceMetadata`
- [ ] 在 `DATA_FIELD_CONFIGS` 中注册字段
- [ ] 使用 `wrap_with_metadata()` 包装返回数据
- [ ] 添加错误处理和回退逻辑
- [ ] 更新配置文件（如需要API密钥）

### 🔸 建议完成

- [ ] 编写单元测试
- [ ] 添加数据验证逻辑
- [ ] 实现缓存机制
- [ ] 添加日志记录
- [ ] 更新文档说明

### 🔹 可选完成

- [ ] 实现数据预热
- [ ] 添加性能监控
- [ ] 实现自动重试
- [ ] 添加数据版本控制

---

## 七、接入示例模板

### 完整的接入模板

```python
"""
新数据源接入模板
复制此模板创建新的数据接入服务
"""

from src.data.base_data_service import BaseDataService, DataWithMetadata
from src.data.data_source_config import (
    DataSourceMetadata,
    DataSourceType,
    DataQuality,
    DATA_FIELD_CONFIGS
)
from typing import Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MyRealDataSource(BaseDataService):
    """
    我的真实数据源服务

    功能说明：[描述这个服务的作用]
    数据来源：[说明数据的来源]
    更新频率：[说明数据更新频率]
    """

    def __init__(self):
        super().__init__("我的数据源服务")
        self.config = self._load_config()
        self.cache = {}

    def _load_config(self) -> Dict:
        """加载配置"""
        import os
        return {
            'api_key': os.getenv('MY_API_KEY'),
            'endpoint': os.getenv('MY_API_ENDPOINT', 'https://api.example.com'),
            'timeout': int(os.getenv('MY_API_TIMEOUT', '30'))
        }

    def fetch_data(self, params: Dict = None) -> DataWithMetadata:
        """
        获取数据的主方法

        Args:
            params: 查询参数

        Returns:
            DataWithMetadata: 包装的数据和元数据
        """
        try:
            # 尝试从缓存获取
            cache_key = self._get_cache_key(params)
            if cache_key in self.cache:
                logger.info("从缓存返回数据")
                return self.cache[cache_key]

            # 从真实源获取数据
            data = self._fetch_from_source(params)

            # 创建真实数据元数据
            metadata = DataSourceMetadata(
                source_type=DataSourceType.EXTERNAL_API,
                quality=DataQuality.HIGH,
                description="我的真实数据",
                last_updated=datetime.now(),
                record_count=len(data) if isinstance(data, list) else 1,
                confidence_score=0.95,
                api_endpoint=self.config['endpoint'],
                requires_api_key=bool(self.config['api_key']),
                notes="来自可靠的第三方API"
            )

            # 包装数据
            result = self.wrap_with_metadata(data, "my_field", metadata)

            # 缓存结果
            self.cache[cache_key] = result

            return result

        except Exception as e:
            logger.error(f"获取数据失败: {e}")

            # 返回回退数据
            return self._get_fallback_data(str(e))

    def _fetch_from_source(self, params: Dict = None) -> Any:
        """从真实源获取数据"""
        import requests

        response = requests.get(
            self.config['endpoint'],
            params=params,
            headers={'Authorization': f'Bearer {self.config["api_key"]}'},
            timeout=self.config['timeout']
        )

        response.raise_for_status()
        return response.json()

    def _get_fallback_data(self, error: str) -> DataWithMetadata:
        """获取回退数据"""
        fallback_data = {
            'error': error,
            'timestamp': datetime.now().isoformat()
        }

        metadata = DataSourceMetadata(
            source_type=DataSourceType.FALLBACK,
            quality=DataQuality.UNKNOWN,
            description="回退数据",
            notes=f"数据获取失败: {error}"
        )

        return self.wrap_with_metadata(fallback_data, "my_field", metadata)

    def _get_cache_key(self, params: Dict = None) -> str:
        """生成缓存键"""
        import hashlib
        import json

        param_str = json.dumps(params or {}, sort_keys=True)
        return hashlib.md5(param_str.encode()).hexdigest()


# 在全局配置中注册
# DATA_FIELD_CONFIGS["my_field"] = DataSourceMetadata(...)


# 使用示例
if __name__ == "__main__":
    service = MyRealDataSource()

    # 获取数据
    result = service.fetch_data({'param1': 'value1'})

    # 检查数据质量
    if result.is_real_data():
        print("✅ 获取到真实数据")
        data = result.get_data()
        print(f"数据: {data}")
    else:
        print(f"⚠️ {result.get_warning_message()}")
```

---

## 八、快速接入索引

| 数据字段 | 当前文件 | 当前方法 | 优先级 | 接入难度 |
|----------|----------|----------|--------|----------|
| base_station_location | data_processing_core.py | infer_location_from_code() | 🔴 高 | 🔴 困难 |
| visitor_forecast | enhanced_data_service_v2.py | get_scenic_spot_forecast() | 🔴 高 | 🟡 中等 |
| visitor_source_distribution | enhanced_data_service_v2.py | get_tourist_portrait() | 🔴 高 | 🟢 简单 |
| outside_province_ratio | enhanced_data_service_v2.py | get_tourist_portrait() | 🔴 高 | 🟢 简单 |
| visitor_stay_duration | enhanced_data_service_v2.py | get_tourist_portrait() | 🟡 中 | 🟢 简单 |
| intercity_flow_od | enhanced_data_service_v2.py | get_tourist_flow_analysis() | 🟡 中 | 🟡 中等 |
| scenic_capacity | real_data_service_v2.py | _estimate_capacity() | 🟢 低 | 🟢 简单 |
| ticket_price | data_fetcher.py | _estimate_ticket_price() | 🟢 低 | 🟢 简单 |
| annual_visitors | data_fetcher.py | _estimate_visitors() | 🟢 低 | 🟢 简单 |

---

## 九、联系与支持

如需帮助接入数据，请参考：

1. **技术文档**：`docs/DATA_INTERFACE_GUIDE.md`
2. **使用示例**：`examples/data_interface_demo.py`
3. **配置示例**：`config/` 目录下的配置文件

**常见问题**：

- **Q**: 如何测试新接入的数据？
- **A**: 使用 `service.get_data_warnings()` 检查是否有模拟数据警告

- **Q**: 如何切换到真实数据？
- **A**: 修改 `DATA_FIELD_CONFIGS` 中的元数据配置

- **Q**: 如何添加新的数据字段？
- **A**: 在 `DATA_FIELD_CONFIGS` 中添加新配置，实现对应的获取方法
