# 山西文旅智能体

> 基于运营商位置信令数据的智慧文旅AI智能体系统

---

## 项目简介

本项目是**第五届"梧桐杯"大赛智能体赛道赛题三**的解决方案，构建了一个融合多源数据、支持智能对话分析的智慧旅游服务平台。

**核心特性**：
- **三端应用**：游客端、企业端、政府端
- **AI对话**：集成多厂商LLM（智谱AI、OpenAI等）
- **数据融合**：运营商位置信令 + 外部开放数据
- **前后端分离**：React + FastAPI 现代化架构

---

## 技术架构

### 前端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| React | 19.2.0 | 用户界面框架 |
| Vite | 7.2.4 | 构建工具 |
| Ant Design | 6.1.3 | UI组件库 |
| Zustand | 5.0.9 | 状态管理 |
| TanStack Query | 5.90.16 | 服务端状态管理 |
| ECharts | 6.0.0 | 数据可视化 |

### 后端技术栈
| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.104.1 | Web框架 |
| Python | 3.11+ | 运行环境 |
| Uvicorn | 0.24.0 | ASGI服务器 |
| httpx | - | 异步HTTP客户端 |

### AI集成
- **智谱AI** (GLM-4)
- **OpenAI** (GPT-3.5/4)
- **阿里灵积** (通义千问)
- **百度千帆** (文心一言)
- **腾讯混元**
- **字节豆包**

---

## 快速开始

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
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

前端：
```bash
cd frontend
npm install
npm run dev
```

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
├── backend/                    # FastAPI 后端服务
│   ├── app/
│   │   ├── main.py            # 后端入口
│   │   ├── api/v1/            # API 路由
│   │   │   ├── tourist.py      # 游客端API
│   │   │   ├── enterprise.py   # 企业端API
│   │   │   └── government.py   # 政府端API
│   │   ├── services/          # 业务逻辑层
│   │   │   ├── base_service.py # 抽象基类
│   │   │   ├── mock_service.py # 模拟数据服务
│   │   │   ├── real_service.py # 真实数据服务
│   │   │   └── factory.py     # 服务工厂
│   │   ├── integrations/      # 外部集成
│   │   │   ├── llm_client.py  # LLM 客户端
│   │   │   └── qweather_client.py # 天气API
│   │   ├── config/            # 配置文件
│   │   └── models/            # 数据模型
│   └── tests/                 # 后端测试
│
├── frontend/                   # React 前端应用
│   ├── src/
│   │   ├── pages/             # 页面组件
│   │   │   ├── tourist/        # 游客端页面
│   │   │   ├── enterprise/     # 企业端页面
│   │   │   └── government/     # 政府端页面
│   │   ├── services/          # API 服务层
│   │   ├── stores/            # 状态管理
│   │   └── components/        # 通用组件
│   └── vite.config.ts         # Vite 配置
│
├── data/                       # 数据目录
├── docs/                       # 项目文档
│   ├── history/               # 历版文档归档
│   └── MIGRATION.md           # 架构迁移说明
├── output/                     # 输出目录
├── backup_old/                 # 原版代码备份（仅供参考）
├── docker-compose.yml          # Docker 编排配置
├── start-dev.ps1              # 开发启动脚本
└── 部署指南.md                  # 详细部署文档
```

---

## 核心功能

### 游客端
- **景点查询**：搜索山西各地景点信息
- **智能对话**：AI旅游助手，回答旅游相关问题
- **行程规划**：根据偏好生成个性化旅游行程
- **实时信息**：天气、客流等实时数据

### 企业端
- **数据分析**：游客行为数据分析
- **营销洞察**：客户来源、偏好分析
- **运营报告**：定期生成运营分析报告

### 政府端
- **客流监控**：实时客流量监控与预警
- **热力图**：游客分布热力图展示
- **客流预测**：基于历史数据的客流预测
- **决策支持**：数据驱动的旅游管理决策

---

## API 接口

### 游客端 API (`/api/v1/tourist`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/attractions` | GET | 获取景点列表 |
| `/attractions/{id}` | GET | 获取景点详情 |
| `/chat` | POST | AI智能对话 |
| `/plan` | POST | 行程规划 |
| `/recommendations` | GET | 个性化推荐 |
| `/realtime` | GET | 实时旅游信息 |

### 企业端 API (`/api/v1/enterprise`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/dashboard` | GET | 仪表板数据 |
| `/analytics` | GET | 客户分析 |
| `/marketing` | GET | 营销分析 |
| `/reports` | GET | 运营报告 |

### 政府端 API (`/api/v1/government`)
| 端点 | 方法 | 功能 |
|------|------|------|
| `/dashboard` | GET | 决策指挥舱数据 |
| `/heatmap` | GET | 热力图数据 |
| `/forecasts` | GET | 客流预测 |
| `/alerts` | GET | 预警信息 |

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

**前端测试**：
```bash
cd frontend
npm run test
```

---

## 版本历史

### v2.0 (当前)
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

**最后更新**：2026-01-25
**当前版本**：v2.0
**项目状态**：开发中（95%完成）
