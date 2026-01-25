# 山西文旅智能体数据处理引擎

> 基于运营商位置信令数据的智慧文旅AI智能体系统

---

## 📖 项目简介

本项目是第五届"梧桐杯"大赛智能体赛道赛题三的解决方案，构建了一个能够处理运营商位置信令数据、融合多源外部数据、生成智能旅游分析的专业级数据处理平台。

### 核心创新

- **基站地理映射算法**：解决基站ID到地理位置的映射问题
- **多源数据融合**：信令数据 + 政府开放数据
- **智能用户分析**：多维用户画像和行为分类
- **数据源管理系统**：完整的数据接口和元数据跟踪

---

## 🚀 快速开始

### 1. 数据处理（首次运行）

```bash
python pipelines/main_data_pipeline.py
```

### 2. 启动Web界面

```bash
# 智能体助手（面向游客）
streamlit run apps/smart_agent_enhanced.py

# 政府决策指挥舱（面向管理者）
streamlit run apps/government_dashboard.py
```

---

## 📁 项目结构

```
├── pipelines/              # 数据管道
│   └── main_data_pipeline.py
├── processors/             # 数据处理器
│   ├── data_processing_core.py
│   └── data_quality_enhancer.py
├── fetchers/                # 数据获取器
│   └── data_fetcher.py
├── apps/                    # Web应用
│   ├── smart_agent_enhanced.py
│   └── government_dashboard.py
├── scripts/                 # 启动脚本
│   └── run_intelligent_agent.py
├── src/                     # 源代码模块（新版数据接口）
│   ├── core/
│   ├── data/
│   └── ui/
├── config/                  # 配置文件
├── data/                    # 数据目录
├── output/                  # 输出目录
└── docs/                    # 文档
```

**详细说明**：[docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)

---

## 📊 数据流程

```
原始信令数据
    ↓
数据处理管道
    ↓
基站地理映射 → 外部数据补充 → 质量增强
    ↓
最终增强数据
    ↓
Web界面展示
```

---

## 🎯 核心功能

### 数据处理

| 模块 | 功能 | 文件 |
|------|------|------|
| 基站地理映射 | 基站ID→地理位置 | `processors/data_processing_core.py` |
| 轨迹重构 | 用户移动轨迹重建 | `processors/data_processing_core.py` |
| 质量增强 | 用户分类、特征工程 | `processors/data_quality_enhancer.py` |
| 外部数据 | 景区、交通等数据 | `fetchers/data_fetcher.py` |

### 用户界面

| 界面 | 用户 | 功能 | 启动方式 |
|------|------|------|----------|
| 智能体助手 | 游客 | 行程规划、景点推荐 | `streamlit run apps/smart_agent_enhanced.py` |
| 决策指挥舱 | 政府管理 | 客流监控、预警 | `streamlit run apps/government_dashboard.py` |

---

## 📖 文档

### 快速入门

- **项目结构**：[docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)
- **数据接口指南**：[docs/DATA_INTERFACE_GUIDE.md](docs/DATA_INTERFACE_GUIDE.md)
- **API快速参考**：[docs/API_QUICK_REFERENCE.md](docs/API_QUICK_REFERENCE.md)

### 数据接口

- **接口说明**：[docs/REAL_DATA_API_REFERENCE.md](docs/REAL_DATA_API_REFERENCE.md)
- **使用示例**：[examples/data_interface_demo.py](examples/data_interface_demo.py)

### 项目文档

- **原项目说明**：[docs/README.md](docs/README.md)
- **智能体说明**：[docs/README_INTELLIGENT_AGENT.md](docs/README_INTELLIGENT_AGENT.md)
- **数据资源**：[docs/DATA_RESOURCES.md](docs/DATA_RESOURCES.md)

---

## 🔧 技术栈

### 后端

- **数据处理**：pandas, numpy
- **地理空间**：geopandas, shapely
- **网络获取**：requests, beautifulsoup4
- **机器学习**：scikit-learn

### 前端

- **Web框架**：streamlit
- **可视化**：plotly, matplotlib, seaborn

### 配置

- **路径管理**：pathlib
- **日志**：logging

---

## 📊 数据状态

| 数据类型 | 状态 | 说明 |
|----------|------|------|
| 原始信令数据 | ✅ 真实 | 67,487条记录 |
| 实时客流 | ✅ 真实 | 基于信令统计 |
| 基站位置 | 🔴 模拟 | 需要运营商数据库 |
| 客流预测 | 🔴 模拟 | 需要时序模型 |
| 游客来源 | 🔴 模拟 | 需要归属地分析 |

**详细状态**：[docs/DATA_INTERFACE_SUMMARY.md](docs/DATA_INTERFACE_SUMMARY.md)

---

## 🎓 使用示例

### 1. 使用新版数据接口

```python
from src.data.real_data_service_v2 import real_data_service_v2

# 获取数据（带元数据）
result = real_data_service_v2.get_realtime_heatmap_with_metadata()

# 检查数据质量
if result.is_simulated_data():
    print(result.get_warning_message())

# 获取实际数据
data = result.get_data()
print(f"游客总数: {data['total_tourists']}")
```

### 2. 查看数据源状态

```python
from src.data.data_source_config import get_data_source_status_summary

summary = get_data_source_status_summary()
print(f"总字段: {summary['total_fields']}")
print(f"真实数据: {summary['real_data_fields']}")
print(f"模拟数据: {summary['simulated_fields']}")
```

### 3. 在Streamlit中显示数据状态

```python
import streamlit as st
from src.ui.data_status_display import display_data_source_banner

# 显示数据状态概览
display_data_source_banner(show_summary=True)
```

---

## 🔗 相关链接

- **赛题说明**：[docs/赛题三.md](docs/赛题三.md)
- **数据来源**：[docs/data_sources/其他数据来源网址.txt](docs/data_sources/其他数据来源网址.txt)

---

## 📝 开发说明

### 项目规范

- **Python版本**：3.8+
- **编码规范**：PEP 8
- **文档风格**：Google Python Style Guide

### 代码结构

- **模块化设计**：每个文件夹专注单一功能
- **依赖注入**：使用 `from xxx import yyy`
- **配置驱动**：配置文件统一管理

---

## 📞 联系与反馈

如有问题或建议，请查看：
- [docs/](docs/) - 完整文档目录
- [examples/](examples/) - 使用示例

---

**最后更新**：2025-12-27
