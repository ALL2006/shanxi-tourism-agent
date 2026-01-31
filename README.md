# 山西文旅智能体

> 国赛级智慧文旅AI智能体系统 - RAG + Agent + Knowledge Graph + 3D可视化

![项目状态](https://img.shields.io/badge/状态-已完成-success)
![完成度](https://img.shields.io/badge/完成度-100%25-brightgreen)
![版本](https://img.shields.io/badge/版本-v3.0-blue)

---

## 项目简介

本项目是**第五届"梧桐杯"大赛智能体赛道赛题三**的**国赛级优化方案**，构建了一个融合多源数据、支持智能对话分析的智慧旅游服务平台。

**核心亮点**：
- 🤖 **AI智能体架构**：RAG系统 + 知识图谱 + Agent工具调用
- 📊 **3D可视化**：react-three-fiber 地图和热力图
- 📡 **实时数据大屏**：WebSocket 5秒实时推送
- 🎯 **智能推荐引擎**：基于用户偏好的个性化推荐
- 📈 **预测分析系统**：客流量/收入预测、异常检测
- 🏛️ **三端应用**：游客端、企业端、政府端差异化服务

**完成度**：**100%** ✅ - 五个阶段全部完成

---

## 技术架构

### 前端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| React | 19.2.0 | 用户界面框架 |
| TypeScript | 5.9.3 | 类型安全 |
| Vite | 7.2.4 | 构建工具 |
| Ant Design | 6.1.3 | UI组件库 |
| Zustand | 5.0.9 | 状态管理 |
| TanStack Query | 5.90.16 | 服务端状态管理 |
| ECharts | 6.0.0 | 数据可视化 |
| **Three.js** | 0.158.0 | 3D可视化 |
| **react-three/fiber** | 8.15.0 | React 3D渲染 |
| **react-three/drei** | 9.90.0 | 3D辅助工具 |

### 后端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.104.1 | Web框架 |
| Python | 3.10+ | 运行环境 |
| Uvicorn | 0.24.0 | ASGI服务器 |
| SQLAlchemy | 2.0.23 | ORM框架 |
| Alembic | 1.12.1 | 数据库迁移 |
| **ChromaDB** | 0.4.18 | 向量数据库 |
| **sentence-transformers** | 2.2.2 | Embedding模型 |
| **NetworkX** | 3.2.1 | 知识图谱 |
| scikit-learn | 1.3.2 | 机器学习 |
| XGBoost | 2.0.2 | 预测模型 |

### AI集成
- **智谱AI** (GLM-4)
- **OpenAI** (GPT-3.5/4)
- **阿里灵积** (通义千问)
- **百度千帆** (文心一言)
- **腾讯混元**
- **字节豆包**

## 快速开始

### 前置要求
- Python 3.10+
- Node.js 18+
- Git

### 开发环境启动

**一键启动（推荐）**：
```bash
.\start-dev.ps1
```

**手动启动**：

后端：
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

前端：
```bash
cd frontend
npm install --legacy-peer-deps  # 注意：需要 --legacy-peer-deps 参数
npm run dev
```

> ⚠️ **重要提示**：前端由于React 19与3D包的版本兼容性问题，安装时必须使用 `--legacy-peer-deps` 参数。详见[已知问题](#已知问题)。

访问地址：
- 前端：http://localhost:5173
- 后端API文档：http://localhost:8000/api/docs

### Docker 部署

```bash
# 构建并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

---

## 项目结构

```
shanxi-tourism-agent/
├── backend/                         # FastAPI 后端服务
│   ├── app/
│   │   ├── main.py                  # 应用入口（生命周期管理）
│   │   ├── api/v1/                  # API 路由
│   │   │   ├── tourist.py           # 游客端API（对话/推荐/酒店）
│   │   │   ├── enterprise.py        # 企业端API（分析/洞察）
│   │   │   ├── government.py        # 政府端API（预测/大屏）
│   │   │   ├── knowledge.py         # 知识库管理API
│   │   │   └── websocket.py         # WebSocket实时推送
│   │   ├── agents/                  # Agent智能体系统
│   │   │   ├── tools/               # 6个工具（天气/景点/路线等）
│   │   │   ├── planner.py           # 任务规划器
│   │   │   └── agent_executor.py    # 执行器
│   │   ├── services/                # 业务逻辑层
│   │   │   ├── rag_service.py      # RAG检索增强生成
│   │   │   ├── knowledge_graph_service.py  # 知识图谱
│   │   │   ├── recommendation_service.py   # 智能推荐
│   │   │   ├── prediction_service.py        # 预测分析
│   │   │   ├── weather_alert_service.py     # 天气预警
│   │   │   ├── realtime_service.py          # 实时数据
│   │   │   ├── base_service.py       # 抽象基类
│   │   │   ├── mock_service.py       # 模拟数据服务
│   │   │   └── real_service.py       # 真实数据服务
│   │   ├── database/                # 数据持久化层
│   │   │   ├── models.py            # 6个数据表模型
│   │   │   ├── database.py          # 数据库连接
│   │   │   └── repositories/        # 仓储模式
│   │   ├── integrations/            # 外部集成
│   │   │   ├── vector_db.py         # ChromaDB向量数据库
│   │   │   ├── amap_client.py       # 高德地图API
│   │   │   ├── booking_client.py    # 酒店预订API
│   │   │   └── llm_client.py        # 多厂商LLM客户端
│   │   ├── prompts/                 # Prompt工程
│   │   │   └── templates/           # Few-Shot模板
│   │   ├── middleware/              # 中间件
│   │   │   └── performance.py       # 性能监控
│   │   ├── config/                  # 配置管理
│   │   ├── exceptions.py            # 统一异常处理
│   │   └── models/                  # Pydantic数据模型
│   ├── alembic/                     # 数据库迁移
│   ├── tests/                       # 后端测试
│   └── requirements.txt             # Python依赖
│
├── frontend/                        # React 前端应用
│   ├── src/
│   │   ├── pages/                   # 页面组件
│   │   │   ├── tourist/              # 游客端
│   │   │   │   ├── TouristChat.tsx              # 智能对话
│   │   │   │   ├── TouristAttractions.tsx      # 景点查询
│   │   │   │   ├── TouristItinerary.tsx       # 行程规划
│   │   │   │   ├── TouristHotels.tsx          # 酒店预订
│   │   │   │   └── TouristRecommendations.tsx  # 智能推荐
│   │   │   ├── enterprise/           # 企业端
│   │   │   │   ├── EnterpriseDashboard.tsx     # 数据看板
│   │   │   │   └── EnterpriseAnalytics.tsx    # 客户分析
│   │   │   └── government/           # 政府端
│   │   │       ├── GovernmentDashboard.tsx    # 决策指挥舱
│   │   │       ├── GovernmentHeatmap.tsx       # 热力图分析
│   │   │       ├── GovernmentPrediction.tsx   # 预测分析
│   │   │       └── GovernmentDataScreen.tsx   # 实时数据大屏
│   │   ├── components/              # 通用组件
│   │   │   ├── 3d/                  # 3D可视化
│   │   │   │   ├── Map3DViewer.tsx       # 3D地图查看器
│   │   │   │   └── Heatmap3D.tsx         # 3D热力图
│   │   │   ├── WeatherAlertCard.tsx   # 天气预警卡片
│   │   │   └── PerformanceMonitor.tsx # 性能监控面板
│   │   ├── services/                # API服务层
│   │   ├── stores/                  # Zustand状态管理
│   │   ├── hooks/                   # React Hooks
│   │   └── types/                   # TypeScript类型定义
│   ├── package.json                # 前端依赖
│   └── vite.config.ts               # Vite配置
│
├── PROJECT_PROGRESS.md             # 项目进度文档（详细）
├── README.md                       # 项目说明（本文件）
├── docker-compose.yml              # Docker编排
├── start-dev.ps1                   # 开发启动脚本
└── 部署指南.md                      # 部署文档
```

---

## 核心功能

### 🤖 AI智能体系统

**RAG系统**（Retrieval-Augmented Generation）：
- ChromaDB 向量数据库
- sentence-transformers 中文Embedding
- 知识库管理API（增删改查）
- 检索增强生成，提升AI回答准确性

**知识图谱**：
- NetworkX 图数据库
- 60+ 实体（城市、景点、美食、酒店等）
- 80+ 关系（地理位置、特色、路线等）
- 支持路径查询、邻居查询、子图提取

**Agent工具调用**：
- 6个智能工具（天气、景点、路线、酒店、知识、推荐）
- LLM驱动的任务规划
- 顺序执行与结果综合
- Few-Shot Prompt模板

**智能推荐引擎**：
- 基于内容的推荐（Content-based Filtering）
- 用户画像管理（UserProfile）
- 偏好权重动态更新
- 反馈学习机制

**预测分析系统**：
- 时间序列模型（MovingAverage、LinearTrend）
- 客流量预测（7/30/90天）
- 收入预测分析
- Z-score异常检测

### 📊 前端功能

**游客端**：
- **智能对话**：AI旅游助手，支持实时对话和建议问题
- **景点推荐**：基于标签、城市、关键词筛选
- **行程规划**：AI生成个性化旅游行程
- **酒店预订**：完整的搜索、详情查看、预订流程
- **智能推荐**：景点/美食/酒店个性化推荐

**企业端**：
- **数据看板**：经营数据统计、客流量分析
- **客户分析**：用户画像、消费偏好、市场份额

**政府端**：
- **决策指挥舱**：全省旅游数据概览
- **热力图分析**：游客分布可视化
- **预测分析**：客流/收入预测、趋势分析
- **实时数据大屏**：WebSocket 5秒实时推送、3D地图

### 🎨 3D可视化

**3D地图查看器**：
- react-three-fiber 渲染
- 山西省地形展示（12个城市）
- 城市柱状图（高度=客流量）
- 景点标注（等级颜色区分）
- OrbitControls交互控制

**3D热力图**：
- InstancedMesh 粒子系统
- 时间轴控制（365天历史回放）
- 颜色映射（蓝→黄→红）

### ⚠️ 已知问题

详见 [PROJECT_PROGRESS.md](./PROJECT_PROGRESS.md#技术债务追踪)

**前端依赖问题**：
- React 19 与 @react-three/fiber 存在版本兼容性问题
- 解决方案：安装时使用 `npm install --legacy-peer-deps`
- 影响：核心功能不受影响，3D可视化正常工作

---

## API 接口

### 游客端 API (`/api/v1/tourist`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/attractions` | GET | 获取景点列表 |
| `/attractions/{id}` | GET | 获取景点详情 |
| `/chat` | POST | AI智能对话（支持Agent工具调用） |
| `/plan` | POST | 智能行程规划 |
| `/itinerary` | POST | 生成旅游行程 |
| `/hotels` | GET | 酒店搜索 |
| `/hotels/{id}` | GET | 酒店详情 |
| `/hotels/{id}/check` | POST | 检查可用性 |
| `/hotels/{id}/book` | POST | 预订酒店 |
| `/recommendations/attractions` | POST | 景点推荐 |
| `/recommendations/food` | POST | 美食推荐 |
| `/recommendations/hotels` | POST | 酒店推荐 |
| `/recommendations/feedback` | POST | 提交反馈 |
| `/recommendations/history` | GET | 推荐历史 |
| `/realtime` | GET | 实时旅游信息 |

### 企业端 API (`/api/v1/enterprise`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/dashboard` | GET | 仪表板数据 |
| `/analytics` | GET | 客户分析 |
| `/reports` | GET | 运营报告 |

### 政府端 API (`/api/v1/government`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/dashboard` | GET | 决策指挥舱数据 |
| `/heatmap` | GET | 热力图数据 |
| `/predictions/traffic` | GET | 客流量预测 |
| `/predictions/revenue` | GET | 收入预测 |
| `/predictions/trends` | GET | 趋势分析 |
| `/predictions/anomalies` | GET | 异常检测 |
| `/predictions/metrics` | GET | 模型指标 |

### 知识库 API (`/api/v1/knowledge`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/init` | POST | 初始化知识库 |
| `/stats` | GET | 获取统计信息 |
| `/add` | POST | 添加文档 |
| `/search` | POST | 检索文档 |
| `/delete` | DELETE | 删除文档 |
| `/update` | PUT | 更新文档 |
| `/reset` | POST | 重置知识库 |
| `/categories` | GET | 获取分类列表 |

### WebSocket
| 端点 | 功能 |
|------|------|
| `WS /api/v1/ws/dashboard` | 仪表板实时数据推送 |
| `WS /api/v1/ws/heatmap` | 热力图实时数据推送 |

详细API文档请访问：`http://localhost:8000/api/docs`

---

## 配置说明

### 环境变量

**后端配置** (`backend/.env`)：
```env
# 数据源选择
DATA_SOURCE=mock  # mock | real

# LLM 配置
LLM_PROVIDER=zhipu
LLM_API_KEY=your_api_key
LLM_MODEL=glm-4-flash

# 天气API（可选）
QWEATHER_API_KEY=your_api_key
```

**前端配置** (`frontend/.env`)：
```env
VITE_API_BASE_URL=http://localhost:8000
```

### 数据源切换

项目支持 **Mock** 和 **Real** 两种数据源：

1. **Mock 数据**：模拟数据，用于演示和开发
2. **Real 数据**：真实信令数据（需要配置）

切换方式：
- 修改 `backend/.env` 中的 `DATA_SOURCE`
- 或在API请求中添加 `?source=mock/real` 参数

---

## 文档

| 文档 | 说明 |
|------|------|
| [部署指南.md](./部署指南.md) | 详细部署说明 |
| [docs/MIGRATION.md](./docs/MIGRATION.md) | 架构迁移说明 (v1 → v2) |
| [docs/history/](./docs/history/) | 原版架构文档 |

---

## 开发指南

### 添加新功能

1. **后端**：在 `backend/app/api/v1/` 添加新路由
2. **前端**：在 `frontend/src/pages/` 添加新页面
3. **服务层**：在 `backend/app/services/` 添加业务逻辑

### 测试

**后端测试**：
```bash
cd backend
pytest
```

**测试文件结构**：
```
backend/tests/
├── conftest.py                          # pytest配置和fixtures
├── test_main.py                         # 主应用测试
├── test_tourist_api.py                  # 游客端API测试
├── test_enterprise_api.py               # 企业端API测试
├── test_government_api.py               # 政府端API测试
├── test_llm_client.py                   # LLM客户端测试
├── test_api_integration.py              # API集成测试
├── test_mock_service_comprehensive.py   # Mock服务综合测试
├── test_qweather.py                     # 和风天气API测试
├── test_session_async.py                # 异步会话API测试
└── test_session_integration.py          # 会话集成测试
```

**前端测试**：
```bash
cd frontend
npm run test
```

---

## 版本历史

### v3.0 (当前) - 国赛级优化 ✅
**完成度**：100%
**发布日期**：2026-01-26

**五大阶段全部完成**：

**阶段一：数据层强化**
- ✅ 向量数据库 + RAG系统（ChromaDB + sentence-transformers）
- ✅ 数据库持久化层（SQLAlchemy 2.0 + Alembic）
- ✅ 真实数据接入（高德地图API、酒店预订API、天气预警服务）

**阶段二：AI能力深化**
- ✅ 知识图谱构建（NetworkX，60+实体、80+关系）
- ✅ Agent工具调用系统（6个工具、规划器、执行器）
- ✅ Prompt工程优化（3个模板、Few-Shot示例）

**阶段三：智能功能增强**
- ✅ 智能推荐引擎（基于内容推荐、用户画像、反馈学习）
- ✅ 预测分析系统（客流量/收入预测、异常检测）
- ✅ 智能客服增强（LLM建议生成）

**阶段四：视觉优化**
- ✅ 3D地图查看器（react-three-fiber）
- ✅ 3D热力图组件（粒子系统、时间轴控制）
- ✅ 实时数据大屏（WebSocket 5秒推送）

**阶段五：工程化提升**
- ✅ 性能监控（前端FPS/内存、后端请求时间/内存）
- ✅ 统一错误处理（7种异常类、4种处理器）
- ✅ API文档完善（Swagger/OpenAPI增强）
- ✅ 日志规范（结构化日志）

**新增文件**：44个（前端23个，后端21个）
**总代码量**：约12,400行

### v2.0
- ✅ 前后端分离架构（React + FastAPI）
- ✅ 三端应用（游客、企业、政府）
- ✅ 多厂商LLM集成
- ✅ Docker容器化部署

### v1.0 (原版)
- Streamlit 单体应用
- 数据处理管道
- 代码位于 `backup_old/` 目录

---

## 许可证

第五届"梧桐杯"大赛智能体赛道作品

---

**最后更新**：2026-01-31
**当前版本**：v3.0
**项目状态**：✅ 已完成（100%）
**国赛就绪度**：✅ 可直接用于国赛展示

## 项目链接

- **Gitee仓库**：https://gitee.com/haobinjun/shanxi-tourism-agent
- **项目进度文档**：[PROJECT_PROGRESS.md](./PROJECT_PROGRESS.md)
- **部署指南**：[部署指南.md](./部署指南.md)
