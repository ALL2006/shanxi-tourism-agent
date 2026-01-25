"""
数据源配置模块
定义项目中所有数据来源的类型和状态
"""

from enum import Enum
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime


class DataSourceType(Enum):
    """数据源类型"""
    REAL_SIGNAL = "real_signal"           # 真实信令数据
    EXTERNAL_API = "external_api"         # 外部API数据
    CRAWLED_DATA = "crawled_data"         # 爬虫获取数据
    STATIC_DATABASE = "static_database"   # 静态数据库
    ESTIMATED = "estimated"               # 基于算法估算
    MOCK_RANDOM = "mock_random"           # 随机模拟数据
    MOCK_FIXED = "mock_fixed"             # 固定模拟数据
    FALLBACK = "fallback"                 # 回退空数据


class DataQuality(Enum):
    """数据质量等级"""
    HIGH = "high"           # 高质量：真实、完整、准确
    MEDIUM = "medium"       # 中等质量：部分真实或估算
    LOW = "low"             # 低质量：模拟或临时数据
    UNKNOWN = "unknown"     # 未知质量


@dataclass
class DataSourceMetadata:
    """数据源元数据"""
    source_type: DataSourceType
    quality: DataQuality
    description: str
    last_updated: Optional[datetime] = None
    record_count: int = 0
    confidence_score: float = 0.0  # 置信度 0-1
    api_endpoint: Optional[str] = None
    requires_api_key: bool = False
    data_file: Optional[str] = None
    notes: str = ""

    def is_real_data(self) -> bool:
        """判断是否为真实数据"""
        return self.source_type in [
            DataSourceType.REAL_SIGNAL,
            DataSourceType.EXTERNAL_API,
            DataSourceType.CRAWLED_DATA,
            DataSourceType.STATIC_DATABASE
        ]

    def is_simulated_data(self) -> bool:
        """判断是否为模拟数据"""
        return self.source_type in [
            DataSourceType.MOCK_RANDOM,
            DataSourceType.MOCK_FIXED
        ]

    def is_estimated_data(self) -> bool:
        """判断是否为估算数据"""
        return self.source_type == DataSourceType.ESTIMATED

    def get_quality_label(self) -> str:
        """获取质量标签文本"""
        labels = {
            DataQuality.HIGH: "✅ 高质量",
            DataQuality.MEDIUM: "⚠️ 中等质量",
            DataQuality.LOW: "❌ 低质量",
            DataQuality.UNKNOWN: "❓ 未知质量"
        }
        return labels.get(self.quality, "❓ 未知质量")

    def get_source_label(self) -> str:
        """获取数据源标签文本"""
        labels = {
            DataSourceType.REAL_SIGNAL: "真实信令数据",
            DataSourceType.EXTERNAL_API: "外部API数据",
            DataSourceType.CRAWLED_DATA: "爬虫获取数据",
            DataSourceType.STATIC_DATABASE: "静态数据库",
            DataSourceType.ESTIMATED: "算法估算数据",
            DataSourceType.MOCK_RANDOM: "随机模拟数据",
            DataSourceType.MOCK_FIXED: "固定模拟数据",
            DataSourceType.FALLBACK: "回退空数据"
        }
        return labels.get(self.source_type, "未知数据源")


# 项目中所有数据字段的配置
DATA_FIELD_CONFIGS: Dict[str, DataSourceMetadata] = {
    # 原始信令数据
    "raw_signals": DataSourceMetadata(
        source_type=DataSourceType.REAL_SIGNAL,
        quality=DataQuality.HIGH,
        description="运营商原始位置信令数据",
        record_count=67487,
        confidence_score=1.0,
        data_file="data/raw/",
        notes="已脱敏的真实用户位置数据"
    ),

    # 基站位置数据
    "base_station_location": DataSourceMetadata(
        source_type=DataSourceType.MOCK_RANDOM,
        quality=DataQuality.LOW,
        description="基站地理位置数据",
        confidence_score=0.2,
        notes="当前：基于编码推断+随机偏移；需要：运营商基站位置数据库"
    ),

    # 景区承载量
    "scenic_capacity": DataSourceMetadata(
        source_type=DataSourceType.ESTIMATED,
        quality=DataQuality.MEDIUM,
        description="景区承载能力数据",
        confidence_score=0.5,
        notes="当前：按景区等级估算；需要：各景区实际承载量报告"
    ),

    # 客流预测
    "visitor_forecast": DataSourceMetadata(
        source_type=DataSourceType.MOCK_RANDOM,
        quality=DataQuality.LOW,
        description="未来客流预测数据",
        confidence_score=0.1,
        notes="当前：随机数+周末系数；需要：历史数据+时序预测模型(ARIMA/LSTM)"
    ),

    # 游客来源地分布
    "visitor_source_distribution": DataSourceMetadata(
        source_type=DataSourceType.MOCK_FIXED,
        quality=DataQuality.LOW,
        description="游客来源地分布数据",
        confidence_score=0.0,
        notes="当前：固定比例(山西45%, 河北15%...)；需要：基于用户归属地统计"
    ),

    # 跨省游客比例
    "outside_province_ratio": DataSourceMetadata(
        source_type=DataSourceType.MOCK_FIXED,
        quality=DataQuality.LOW,
        description="跨省游客比例",
        confidence_score=0.0,
        notes="当前：固定35%；需要：基于号码归属地字段计算"
    ),

    # 用户停留时长
    "visitor_stay_duration": DataSourceMetadata(
        source_type=DataSourceType.MOCK_FIXED,
        quality=DataQuality.LOW,
        description="游客停留时长分布",
        confidence_score=0.0,
        notes="当前：固定分布；需要：基于信令时间戳差值计算"
    ),

    # 城市间流动OD矩阵
    "intercity_flow_od": DataSourceMetadata(
        source_type=DataSourceType.MOCK_RANDOM,
        quality=DataQuality.LOW,
        description="城市间游客流动数据",
        confidence_score=0.1,
        notes="当前：随机生成；需要：基于用户移动轨迹分析"
    ),

    # 景区门票价格
    "ticket_price": DataSourceMetadata(
        source_type=DataSourceType.ESTIMATED,
        quality=DataQuality.MEDIUM,
        description="景区门票价格",
        confidence_score=0.6,
        notes="当前：按等级估算；需要：景区官方价格数据"
    ),

    # 景区开放时间
    "opening_hours": DataSourceMetadata(
        source_type=DataSourceType.ESTIMATED,
        quality=DataQuality.MEDIUM,
        description="景区开放时间",
        confidence_score=0.5,
        notes="当前：未使用；需要：景区官方开放时间"
    ),

    # 景区年游客量
    "annual_visitors": DataSourceMetadata(
        source_type=DataSourceType.MOCK_RANDOM,
        quality=DataQuality.LOW,
        description="景区年游客量统计",
        confidence_score=0.3,
        notes="当前：随机范围取值；需要：文旅局年度统计数据"
    ),

    # 景区边界数据
    "scenic_boundary": DataSourceMetadata(
        source_type=DataSourceType.ESTIMATED,
        quality=DataQuality.MEDIUM,
        description="景区地理边界",
        confidence_score=0.4,
        notes="当前：使用中心点+3km半径；需要：文旅局景区边界数据"
    ),

    # 实时客流
    "realtime_visitors": DataSourceMetadata(
        source_type=DataSourceType.REAL_SIGNAL,
        quality=DataQuality.HIGH,
        description="实时客流数据",
        confidence_score=0.9,
        notes="基于信令数据实时统计"
    ),

    # 景区关联分析
    "scenic_association": DataSourceMetadata(
        source_type=DataSourceType.ESTIMATED,
        quality=DataQuality.MEDIUM,
        description="用户与景区的关联关系",
        confidence_score=0.6,
        notes="基于距离判断，需要实际景区边界数据提升精度"
    ),
}


def get_field_metadata(field_name: str) -> DataSourceMetadata:
    """获取数据字段的元数据"""
    return DATA_FIELD_CONFIGS.get(field_name, DataSourceMetadata(
        source_type=DataSourceType.UNKNOWN,
        quality=DataQuality.UNKNOWN,
        description=f"未知数据字段: {field_name}",
        notes="未配置此数据字段的元数据"
    ))


def get_data_source_status_summary() -> Dict[str, Any]:
    """获取数据源状态摘要"""
    summary = {
        "total_fields": len(DATA_FIELD_CONFIGS),
        "real_data_fields": 0,
        "simulated_fields": 0,
        "estimated_fields": 0,
        "high_quality_fields": 0,
        "medium_quality_fields": 0,
        "low_quality_fields": 0,
        "fields": []
    }

    for field_name, metadata in DATA_FIELD_CONFIGS.items():
        field_info = {
            "name": field_name,
            "source_type": metadata.source_type.value,
            "quality": metadata.quality.value,
            "is_real": metadata.is_real_data(),
            "is_simulated": metadata.is_simulated_data(),
            "is_estimated": metadata.is_estimated_data(),
            "confidence": metadata.confidence_score,
            "notes": metadata.notes
        }

        summary["fields"].append(field_info)

        if metadata.is_real_data():
            summary["real_data_fields"] += 1
        elif metadata.is_simulated_data():
            summary["simulated_fields"] += 1
        elif metadata.is_estimated_data():
            summary["estimated_fields"] += 1

        if metadata.quality == DataQuality.HIGH:
            summary["high_quality_fields"] += 1
        elif metadata.quality == DataQuality.MEDIUM:
            summary["medium_quality_fields"] += 1
        elif metadata.quality == DataQuality.LOW:
            summary["low_quality_fields"] += 1

    return summary


if __name__ == "__main__":
    # 打印数据源状态摘要
    import json

    summary = get_data_source_status_summary()

    print("=" * 80)
    print("数据源状态摘要")
    print("=" * 80)
    print(f"总数据字段数: {summary['total_fields']}")
    print(f"  - 真实数据字段: {summary['real_data_fields']}")
    print(f"  - 模拟数据字段: {summary['simulated_fields']}")
    print(f"  - 估算数据字段: {summary['estimated_fields']}")
    print(f"\n数据质量分布:")
    print(f"  - 高质量: {summary['high_quality_fields']}")
    print(f"  - 中等质量: {summary['medium_quality_fields']}")
    print(f"  - 低质量: {summary['low_quality_fields']}")

    print("\n" + "=" * 80)
    print("详细字段配置")
    print("=" * 80)

    for field in summary["fields"]:
        if field["is_simulated"]:
            print(f"\n🔴 {field['name']}")
        elif field["is_estimated"]:
            print(f"\n🟡 {field['name']}")
        elif field["is_real"]:
            print(f"\n🟢 {field['name']}")
        else:
            print(f"\n⚪ {field['name']}")

        print(f"  数据源: {field['source_type']}")
        print(f"  质量: {field['quality']}")
        print(f"  置信度: {field['confidence']}")
        print(f"  说明: {field['notes']}")
