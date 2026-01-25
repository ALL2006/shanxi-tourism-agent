# 山西文旅智能体 - 项目结构说明

> **版本**：v2.0 (React + FastAPI)
> **更新日期**：2026-01-25

---

## 当前架构（v2.0）

项目采用**前后端分离架构**，后端使用FastAPI，前端使用React。

### 整体目录结构

```
shanxi-tourism-agent/
├── backend/                    # FastAPI 后端服务
│   ├── app/
│   │   ├── main.py            # 后端入口文件
│   │   ├── api/v1/            # API 路由层
│   │   ├── services/          # 业务逻辑层
│   │   ├── integrations/      # 外部服务集成
│   │   ├── config/            # 配置文件
│   │   └── models/            # 数据模型
│   ├── tests/                 # 后端测试
│   └── requirements.txt       # Python 依赖
│
├── frontend/                   # React 前端应用
│   ├── src/
│   │   ├── pages/             # 页面组件
│   │   ├── services/          # API 服务层
│   │   ├── stores/            # 状态管理
│   │   ├── components/        # 通用组件
│   │   └── types/             # TypeScript 类型定义
│   ├── package.json           # Node.js 依赖
│   └── vite.config.ts         # Vite 配置
│
├── data/                       # 数据目录
├── docs/                       # 文档目录
│   ├── history/               # 原版文档归档
│   └── MIGRATION.md           # 架构迁移说明
├── output/                     # 输出目录
├── backup_old/                 # 原版代码备份（仅供参考）
├── docker-compose.yml          # Docker 编排配置
├── start-dev.ps1              # 开发启动脚本
├── README.md                  # 项目说明
└── 部署指南.md                  # 部署文档
```

---

## 后端结构详解

### 目录组织

```
backend/
├── app/
│   ├── main.py                # FastAPI 应用入口
│   ├── api/
│   │   └── v1/
│   │       ├── tourist.py      # 游客端 API 路由
│   │       ├── enterprise.py   # 企业端 API 路由
│   │       └── government.py   # 政府端 API 路由
│   ├── services/
│   │   ├── base_service.py    # 数据服务抽象基类
│   │   ├── mock_service.py    # 模拟数据服务
│   │   ├── real_service.py    # 真实数据服务
│   │   ├── session_manager.py # 会话管理
│   │   └── factory.py         # 服务工厂模式
│   ├── integrations/
│   │   ├── llm_client.py      # LLM 客户端（支持多厂商）
│   │   └── qweather_client.py # 和风天气 API 客户端
│   ├── config/
│   │   ├── settings.py        # 应用配置
│   │   ├── logging_config.py  # 日志配置
│   │   └── ports.py           # 端口配置
│   └── models/
│       └── common.py          # 通用数据模型
├── tests/
│   ├── conftest.py            # 测试配置
│   ├── test_tourist_api.py    # 游客端 API 测试
│   ├── test_enterprise_api.py # 企业端 API 测试
│   └── test_government_api.py # 政府端 API 测试
└── requirements.txt           # Python 依赖列表
```

### 核心文件说明

| 文件 | 作用 | 关键类/函数 |
|------|------|-----------|
| `main.py` | FastAPI 入口 | `app = FastAPI()` |
| `base_service.py` | 数据服务抽象基类 | `DataServiceBase` |
| `factory.py` | 服务工厂模式 | `get_data_service()` |
| `llm_client.py` | LLM 集成 | `LLMClient` |
| `tourist.py` | 游客端路由 | `/api/v1/tourist/*` |

### API 路由结构

```
/api/v1/
├── tourist/                   # 游客端
│   ├── GET  /attractions      # 获取景点列表
│   ├── GET  /attractions/{id} # 景点详情
│   ├── POST /chat             # AI 对话
│   ├── POST /plan             # 行程规划
│   └── GET  /realtime         # 实时信息
│
├── enterprise/                # 企业端
│   ├── GET  /dashboard        # 仪表板数据
│   ├── GET  /analytics        # 客户分析
│   └── GET  /marketing        # 营销分析
│
└── government/                # 政府端
    ├── GET  /dashboard        # 决策指挥舱
    ├── GET  /heatmap          # 热力图数据
    └── GET  /forecasts        # 客流预测
```

---

## 前端结构详解

### 目录组织

```
frontend/
├── src/
│   ├── main.tsx               # React 入口
│   ├── App.tsx                # 根组件
│   ├── pages/                 # 页面组件
│   │   ├── tourist/           # 游客端页面
│   │   │   ├── index.tsx      # 游客端主页
│   │   │   ├── TouristAttractions.tsx  # 景点列表
│   │   │   ├── TouristItinerary.tsx    # 行程规划
│   │   │   └── TouristChat.tsx         # AI 对话
│   │   ├── enterprise/        # 企业端页面
│   │   │   ├── index.tsx
│   │   │   ├── EnterpriseDashboard.tsx
│   │   │   └── EnterpriseAnalytics.tsx
│   │   └── government/        # 政府端页面
│   │       ├── index.tsx
│   │       ├── GovernmentDashboard.tsx
│   │       └── GovernmentHeatmap.tsx
│   ├── services/              # API 服务层
│   │   ├── api.ts            # Axios 配置
│   │   ├── touristApi.ts     # 游客端 API
│   │   ├── enterpriseApi.ts  # 企业端 API
│   │   └── governmentApi.ts  # 政府端 API
│   ├── stores/                # 状态管理 (Zustand)
│   │   ├── appStore.ts       # 全局应用状态
│   │   └── dataSourceStore.ts # 数据源切换状态
│   ├── components/            # 通用组件
│   │   └── DataSourceSwitcher.tsx  # 数据源切换组件
│   ├── types/                 # TypeScript 类型
│   │   └── index.ts
│   └── test/                  # 测试文件
├── package.json               # Node.js 依赖
├── vite.config.ts             # Vite 配置
├── tsconfig.json              # TypeScript 配置
└── index.html                 # HTML 入口
```

### 状态管理

使用 **Zustand** 进行状态管理：

```typescript
// appStore.ts - 全局应用状态
interface AppStore {
  currentUser: User | null;
  theme: 'light' | 'dark';
  setUser: (user: User) => void;
  toggleTheme: () => void;
}

// dataSourceStore.ts - 数据源切换
interface DataSourceStore {
  dataSource: 'mock' | 'real';
  setDataSource: (source: 'mock' | 'real') => void;
}
```

### API 服务层

```typescript
// services/api.ts - Axios 基础配置
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
});

// services/touristApi.ts - 游客端 API
export const touristApi = {
  getAttractions: (params) => api.get('/api/v1/tourist/attractions', { params }),
  chat: (data) => api.post('/api/v1/tourist/chat', data),
  // ...
};
```

---

## 数据流架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         前端 (React)                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │   游客端页面   │  │   企业端页面   │  │   政府端页面   │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              ↓ HTTP/REST
┌─────────────────────────────────────────────────────────────────┐
│                    API 路由层 (FastAPI)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │ tourist.py   │  │ enterprise.py│  │ government.py│           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   服务层 (Service Factory)                       │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 DataServiceBase (抽象基类)                │    │
│  │  ┌──────────────────┐        ┌──────────────────┐       │    │
│  │  │  MockService     │        │  RealService     │       │    │
│  │  │  (模拟数据)        │        │  (真实数据)        │       │    │
│  │  └──────────────────┘        └──────────────────┘       │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   集成层 (Integrations)                          │
│  ┌──────────────┐              ┌──────────────┐                │
│  │  LLM Client  │              │ QWeather API │                │
│  │  (多厂商LLM)   │              │  (和风天气)   │                │
│  └──────────────┘              └──────────────┘                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 配置文件说明

### 后端配置

| 文件 | 作用 |
|------|------|
| `app/config/settings.py` | 应用配置（数据源、LLM等） |
| `app/config/logging_config.py` | 日志配置 |
| `app/config/ports.py` | 端口配置 |
| `requirements.txt` | Python 依赖列表 |

### 前端配置

| 文件 | 作用 |
|------|------|
| `vite.config.ts` | Vite 构建配置 |
| `tsconfig.json` | TypeScript 配置 |
| `package.json` | NPM 依赖列表 |
| `.env` | 环境变量 |

---

## 与原版架构的差异

| 维度 | v1.0 (原版) | v2.0 (当前) |
|------|------------|------------|
| **前端框架** | Streamlit | React + Vite |
| **后端框架** | 无独立后端 | FastAPI |
| **架构模式** | 单体应用 | 前后端分离 |
| **状态管理** | Streamlit Session State | Zustand |
| **数据请求** | 直接Python函数 | RESTful API |
| **部署方式** | Streamlit服务器 | Nginx + Uvicorn |
| **容器化** | 无 | Docker Compose |

### 文件映射关系

| v1.0 路径 | v2.0 路径 |
|----------|----------|
| `apps/smart_agent_enhanced.py` | `frontend/src/pages/tourist/` |
| `apps/government_dashboard.py` | `frontend/src/pages/government/` |
| `src/data/real_data_service.py` | `backend/app/services/real_service.py` |
| `pipelines/` | `backup_old/pipelines/` |
| `processors/` | `backup_old/processors/` |

---

## 开发指南

### 添加新的 API 端点

1. 在 `backend/app/api/v1/` 创建或编辑路由文件
2. 在 `backend/app/services/base_service.py` 添加抽象方法
3. 在 `backend/app/services/mock_service.py` 和 `real_service.py` 实现方法

### 添加新的前端页面

1. 在 `frontend/src/pages/` 创建新页面组件
2. 在 `frontend/src/services/` 添加对应的 API 服务
3. 在 `App.tsx` 添加路由配置

### 添加新的 LLM 厂商

1. 在 `backend/app/integrations/llm_client.py` 添加新的 `LLMProvider` 枚举
2. 配置对应的 API 端点和认证方式

---

## 部署说明

详细部署指南请参考：[部署指南.md](../部署指南.md)

### 开发环境

```bash
.\start-dev.ps1
```

### Docker 部署

```bash
docker-compose up -d
```

---

**文档维护**：随项目进展持续更新
**最后更新**：2026-01-25
