# 真实数据接入接口 - 快速参考

## 📋 接口速查表

### 核心接口

| 接口 | 位置 | 用途 | 状态 |
|------|------|------|------|
| `BaseDataService` | base_data_service.py | 数据服务基类 | ✅ 可用 |
| `DataSourceInterface` | base_data_service.py | 标准数据接口 | ✅ 可用 |
| `DATA_FIELD_CONFIGS` | data_source_config.py | 元数据配置 | ✅ 可用 |
| `DataWithMetadata` | base_data_service.py | 数据包装器 | ✅ 可用 |

---

## 🔌 接入方式速查

### 方式1：继承基类（推荐）

```python
from src.data.base_data_service import BaseDataService

class MyService(BaseDataService):
    def get_data(self):
        real_data = fetch_from_api()
        metadata = DataSourceMetadata(...)
        return self.wrap_with_metadata(real_data, "field_name", metadata)
```

### 方式2：直接替换方法

```python
# 在现有服务中替换方法实现
def get_visitor_forecast(self, spot_name, days):
    # 真实预测逻辑
    forecast = my_model.predict(...)
    return self.wrap_with_metadata(forecast, "visitor_forecast", metadata)
```

### 方式3：外部API适配器

```python
from src.data.base_data_service import ExternalAPIAdapter

api = ExternalAPIAdapter({
    'endpoint': 'https://api.example.com',
    'api_key': 'xxx'
})
result = api.fetch_data()
```

---

## 📊 数据字段接入清单

### 🔴 高优先级（建议优先接入）

| 字段 | 当前方法 | 目标方法 | 数据类型 |
|------|----------|----------|----------|
| visitor_forecast | 随机数 | ARIMA模型 | 时序预测 |
| visitor_source_distribution | 固定值 | 归属地分析 | 统计数据 |
| outside_province_ratio | 固定35% | 号码归属地 | 计算值 |
| base_station_location | 编码推断+随机偏移 | 运营商数据库 | 地理数据 |

**接入难度**：🟢 简单 (归属地) | 🟡 中等 (预测) | 🔴 困难 (基站)

---

### 🟡 中优先级

| 字段 | 当前方法 | 目标方法 | 数据类型 |
|------|----------|----------|----------|
| visitor_stay_duration | 固定分布 | 时间差计算 | 统计数据 |
| intercity_flow_od | 随机OD矩阵 | 轨迹分析 | 网络数据 |
| scenic_capacity | 等级估算 | 官方数据 | 配置数据 |

**接入难度**：🟢 简单 (承载量) | 🟡 中等 (流动)

---

### 🟢 低优先级

| 字段 | 当前方法 | 目标方法 | 数据类型 |
|------|----------|----------|----------|
| ticket_price | 等级估算 | 景区官网 | 配置数据 |
| annual_visitors | 随机范围 | 文旅局统计 | 统计数据 |
| opening_hours | 未使用 | 景区官网 | 配置数据 |

**接入难度**：🟢 简单

---

## 🎯 最简单的3个接入点

### 1. 景区承载量（最简单）

```python
# 1. 创建配置文件 config/scenic_capacity.json
{
    "平遥古城": {"daily_capacity": 30000},
    "云冈石窟": {"daily_capacity": 20000}
}

# 2. 修改 real_data_service_v2.py
def _estimate_capacity(self, scenic_name):
    # 从配置文件读取
    with open('config/scenic_capacity.json') as f:
        config = json.load(f)
    if scenic_name in config:
        return config[scenic_name]["daily_capacity"]
    # 回退到原逻辑
    return original_estimate(scenic_name)
```

### 2. 游客归属地（简单）

```python
# 1. 创建号码归属地映射
PROVINCE_MAPPING = {
    '130': '北京', '131': '北京', ...
}

# 2. 修改 enhanced_data_service_v2.py
def get_tourist_portrait(self):
    # 统计归属地
    source_count = {}
    for phone in self.data['phone_number']:
        prefix = phone[:3]
        province = PROVINCE_MAPPING.get(prefix, '其他')
        source_count[province] = source_count.get(province, 0) + 1

    # 计算比例
    total = len(self.data)
    distribution = {k: v/total*100 for k, v in source_count.items()}

    return distribution
```

### 3. 停留时长（简单）

```python
# 修改 enhanced_data_service_v2.py
def get_tourist_portrait(self):
    # 计算每个用户的停留时长
    user_stays = self.data.groupby('subs_id').apply(
        lambda x: (x['statis_ymd'].max() - x['statis_ymd'].min()).days
    )

    # 分组统计
    stay_groups = pd.cut(user_stays, bins=[0,1,3,7,100],
                         labels=['1日游','2-3日游','4-7日游','7日以上'])
    distribution = stay_groups.value_counts(normalize=True) * 100

    return distribution.to_dict()
```

---

## 📝 元数据配置模板

```python
# 在 data_source_config.py 中添加或修改

DATA_FIELD_CONFIGS["my_field"] = DataSourceMetadata(
    source_type=DataSourceType.EXTERNAL_API,  # 或 REAL_SIGNAL, CRAWLED_DATA 等
    quality=DataQuality.HIGH,                 # HIGH, MEDIUM, LOW
    description="我的数据字段",
    confidence_score=0.95,                    # 0.0 - 1.0
    api_endpoint="https://api.example.com",  # 可选
    requires_api_key=True,                    # 可选
    data_file="data/external/my_data.json",  # 可选
    notes="数据来源说明"
)
```

---

## 🔄 数据源类型选择

```python
# 选择合适的数据源类型
DataSourceType.REAL_SIGNAL       # 运营商真实信令数据
DataSourceType.EXTERNAL_API      # 外部API数据
DataSourceType.CRAWLED_DATA      # 爬虫获取的数据
DataSourceType.STATIC_DATABASE   # 静态数据库/配置文件
DataSourceType.ESTIMATED         # 算法估算数据
```

---

## ⚡ 快速接入步骤

1. **选择接入方式**（继承基类 / 替换方法 / 适配器）
2. **实现数据获取逻辑**
3. **创建元数据对象**
4. **包装并返回数据**
5. **更新配置字典**
6. **测试验证**

---

## 🧪 测试模板

```python
# 测试新接入的数据
from src.data.my_service import my_service

result = my_service.get_data()

# 检查
assert result.is_real_data() == True, "应该返回真实数据"
assert result.get_metadata().confidence_score > 0.7, "置信度应该>70%"

# 检查警告
warnings = my_service.get_data_warnings()
assert len(warnings) == 0, f"不应该有警告: {warnings}"
```

---

## 📞 需要帮助？

- **完整文档**：`docs/REAL_DATA_API_REFERENCE.md`
- **使用指南**：`docs/DATA_INTERFACE_GUIDE.md`
- **示例代码**：`examples/data_interface_demo.py`
