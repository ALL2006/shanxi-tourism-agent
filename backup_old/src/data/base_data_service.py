"""
数据服务基类模块
提供统一的数据访问接口和数据源提示功能
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import logging

from .data_source_config import (
    DataSourceType,
    DataQuality,
    DataSourceMetadata,
    get_field_metadata
)

logger = logging.getLogger(__name__)


class DataWithMetadata:
    """带元数据的数据包装器"""

    def __init__(self, data: Any, metadata: DataSourceMetadata):
        self.data = data
        self.metadata = metadata

    def get_data(self) -> Any:
        """获取数据"""
        return self.data

    def get_metadata(self) -> DataSourceMetadata:
        """获取元数据"""
        return self.metadata

    def is_real_data(self) -> bool:
        """是否为真实数据"""
        return self.metadata.is_real_data()

    def is_simulated_data(self) -> bool:
        """是否为模拟数据"""
        return self.metadata.is_simulated_data()

    def get_source_info(self) -> str:
        """获取数据源信息文本"""
        if self.metadata.is_real_data():
            return f"{self.metadata.get_quality_label()} | {self.metadata.get_source_label()}"
        elif self.metadata.is_simulated_data():
            return f"⚠️ 模拟数据 | {self.metadata.notes}"
        elif self.metadata.is_estimated_data():
            return f"📊 估算数据 | 置信度: {self.metadata.confidence_score:.0%}"
        else:
            return self.metadata.get_source_label()

    def get_warning_message(self) -> Optional[str]:
        """获取警告信息"""
        if self.metadata.is_simulated_data():
            return (
                f"⚠️ 注意：当前使用的是{self.metadata.get_source_label()}\n"
                f"   说明：{self.metadata.notes}\n"
                f"   置信度：{self.metadata.confidence_score:.0%}"
            )
        elif self.metadata.is_estimated_data() and self.metadata.confidence_score < 0.7:
            return (
                f"📊 数据估算：当前数据基于算法估算\n"
                f"   置信度：{self.metadata.confidence_score:.0%}\n"
                f"   说明：{self.metadata.notes}"
            )
        return None


class BaseDataService(ABC):
    """数据服务基类"""

    def __init__(self, service_name: str):
        self.service_name = service_name
        self.data_warnings: List[str] = []

    def _create_warning_banner(self, message: str, level: str = "warning") -> str:
        """创建警告横幅"""
        if level == "warning":
            return f"""
            <div style="
                background: linear-gradient(90deg, #FFF3CD, #FFE8A1);
                border-left: 4px solid #FFC107;
                padding: 12px 16px;
                margin: 10px 0;
                border-radius: 4px;
                color: #856404;
            ">
                <strong>⚠️ 数据提醒</strong><br/>
                {message}
            </div>
            """
        elif level == "info":
            return f"""
            <div style="
                background: linear-gradient(90deg, #D1ECF1, #CCE5FF);
                border-left: 4px solid #17A2B8;
                padding: 12px 16px;
                margin: 10px 0;
                border-radius: 4px;
                color: #0C5460;
            ">
                <strong>ℹ️ 数据说明</strong><br/>
                {message}
            </div>
            """
        elif level == "success":
            return f"""
            <div style="
                background: linear-gradient(90deg, #D4EDDA, #C3E6CB);
                border-left: 4px solid #28A745;
                padding: 12px 16px;
                margin: 10px 0;
                border-radius: 4px;
                color: #155724;
            ">
                <strong>✅ 数据状态</strong><br/>
                {message}
            </div>
            """
        return ""

    def log_data_access(self, field_name: str, metadata: DataSourceMetadata):
        """记录数据访问日志"""
        if metadata.is_simulated_data():
            logger.warning(f"[模拟数据] 访问字段: {field_name} - {metadata.notes}")
            self.data_warnings.append(f"[模拟数据] {field_name}: {metadata.notes}")
        elif metadata.is_estimated_data() and metadata.confidence_score < 0.7:
            logger.info(f"[估算数据] 访问字段: {field_name} - 置信度: {metadata.confidence_score:.0%}")

    def wrap_with_metadata(
        self,
        data: Any,
        field_name: str,
        metadata: Optional[DataSourceMetadata] = None
    ) -> DataWithMetadata:
        """包装数据并添加元数据"""
        if metadata is None:
            metadata = get_field_metadata(field_name)

        self.log_data_access(field_name, metadata)
        return DataWithMetadata(data, metadata)

    def get_data_warnings(self) -> List[str]:
        """获取所有数据警告"""
        return self.data_warnings.copy()

    def clear_warnings(self):
        """清空警告记录"""
        self.data_warnings.clear()

    def render_warnings_html(self) -> str:
        """渲染警告为HTML格式（用于Streamlit等）"""
        if not self.data_warnings:
            return ""

        unique_warnings = list(set(self.data_warnings))
        html_parts = []

        for warning in unique_warnings:
            html_parts.append(self._create_warning_banner(warning, "warning"))

        return "\n".join(html_parts)

    def get_data_status_summary(self) -> Dict[str, Any]:
        """获取数据状态摘要"""
        return {
            "service_name": self.service_name,
            "warning_count": len(self.data_warnings),
            "warnings": self.data_warnings.copy(),
            "timestamp": datetime.now().isoformat()
        }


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


# 便捷函数
def create_mock_data_warning(field_name: str) -> str:
    """创建模拟数据警告信息"""
    metadata = get_field_metadata(field_name)
    return (
        f"⚠️ {field_name} 使用的是{metadata.get_source_label()}\n"
        f"当前数据质量：{metadata.get_quality_label()}\n"
        f"说明：{metadata.notes}"
    )


def create_data_info_panel(field_names: List[str]) -> str:
    """创建数据信息面板"""
    info_items = []

    for field_name in field_names:
        metadata = get_field_metadata(field_name)

        if metadata.is_real_data():
            icon = "🟢"
            status = "真实数据"
        elif metadata.is_simulated_data():
            icon = "🔴"
            status = "模拟数据"
        elif metadata.is_estimated_data():
            icon = "🟡"
            status = "估算数据"
        else:
            icon = "⚪"
            status = "未知"

        info_items.append(f"{icon} **{field_name}**: {status} (置信度: {metadata.confidence_score:.0%})")

    return "\n".join(info_items)


# Streamlit 辅助函数
def display_data_source_status(st, field_name: str = None):
    """
    在Streamlit中显示数据源状态

    用法:
        import streamlit as st
        from src.data.base_data_service import display_data_source_status

        # 显示特定字段状态
        display_data_source_status(st, "visitor_forecast")

        # 显示所有字段状态
        display_data_source_status(st)
    """
    from .data_source_config import get_data_source_status_summary, DATA_FIELD_CONFIGS

    if field_name:
        # 显示单个字段状态
        metadata = get_field_metadata(field_name)

        if metadata.is_real_data():
            st.success(f"✅ {field_name}: {metadata.get_source_label()}")
        elif metadata.is_simulated_data():
            st.warning(f"⚠️ {field_name}: 使用模拟数据")
            st.info(f"说明：{metadata.notes}")
            st.caption(f"数据质量: {metadata.get_quality_label()} | 置信度: {metadata.confidence_score:.0%}")
        elif metadata.is_estimated_data():
            st.info(f"📊 {field_name}: 基于算法估算")
            st.caption(f"置信度: {metadata.confidence_score:.0%} | {metadata.notes}")
    else:
        # 显示整体状态摘要
        summary = get_data_source_status_summary()

        st.metric("总数据字段", summary["total_fields"])
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("真实数据", summary["real_data_fields"])
        with col2:
            st.metric("模拟数据", summary["simulated_fields"])
        with col3:
            st.metric("估算数据", summary["estimated_fields"])

        # 质量分布
        st.subheader("数据质量分布")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("高质量", summary["high_quality_fields"])
        with col2:
            st.metric("中等质量", summary["medium_quality_fields"])
        with col3:
            st.metric("低质量", summary["low_quality_fields"])

        # 详细列表
        with st.expander("查看详细字段配置"):
            for field_info in summary["fields"]:
                if field_info["is_simulated"]:
                    st.error(f"🔴 **{field_info['name']}**: {field_info['notes']}")
                elif field_info["is_estimated"]:
                    st.warning(f"🟡 **{field_info['name']}**: {field_info['notes']}")
                elif field_info["is_real"]:
                    st.success(f"🟢 **{field_info['name']}**: {field_info['notes']}")


if __name__ == "__main__":
    # 测试代码
    print("测试数据服务基类")

    # 创建测试服务
    class TestService(BaseDataService):
        def __init__(self):
            super().__init__("测试服务")

        def get_test_data(self):
            # 获取模拟数据并包装
            mock_data = {"count": 1000, "prediction": [100, 120, 110]}
            return self.wrap_with_metadata(
                mock_data,
                "visitor_forecast"
            )

    service = TestService()
    result = service.get_test_data()

    print(f"\n数据: {result.get_data()}")
    print(f"数据源信息: {result.get_source_info()}")
    print(f"警告信息:\n{result.get_warning_message()}")

    print(f"\n服务警告: {service.get_data_warnings()}")
    print(f"\nHTML横幅:\n{service._create_warning_banner('这是测试警告')}")
