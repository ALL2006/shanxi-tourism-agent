# 架构迁移说明

> **v1.0 (Streamlit) → v2.0 (React + FastAPI)**

本文档说明项目从原版 Streamlit 单体应用迁移到前后端分离架构的变更内容。

---

## 架构变更概览

### v1.0 (原版 - Streamlit 单体)

```
┌─────────────────────────────────────────────────────────────────┐
│                     Streamlit 单体应用                          │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │ smart_agent_     │  │ government_      │                    │
│  │ enhanced.py      │  │ dashboard.py     │                    │
│  │ (游客端)          │  │ (政府端)          │                    │
│  └──────────────────┘  └──────────────────┘                    │
│           ↓                      ↓                               │
│  ┌──────────────────────────────────────────────────┐           │
│  │         数据处理模块 (src/data/)                   │           │
│  └──────────────────────────────────────────────────┘           │
│           ↓                                                      │
│  ┌──────────────────────────────────────────────────┐           │
│  │         原始数据处理管道 (pipelines/)              │           │
│  └──────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### v2.0 (当前 - React + FastAPI)

```
┌─────────────────────────────────────────────────────────────────┐
│                    前端 (React + Vite)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │  游客端页面    │  │  企业端页面   │  │  政府端页面   │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              ↓ HTTP/REST API
┌─────────────────────────────────────────────────────────────────┐
│                    后端 (FastAPI)                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │ /api/v1/     │  │ /api/v1/     │  │ /api/v1/     │           │
│  │ tourist      │  │ enterprise   │  │ government   │           │
│  └──────────────┘  └──────────────┘  └──────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 技术栈对比

| 维度 | v1.0 (原版) | v2.0 (当前) |
|------|------------|------------|
| **前端框架** | Streamlit | React 19.2.0 |
| **构建工具** | 无 | Vite 7.2.4 |
| **UI组件库** | Streamlit Components | Ant Design 6.1.3 |
| **状态管理** | Streamlit Session State | Zustand 5.0.9 |
| **后端框架** | 无独立后端 | FastAPI 0.104.1 |
| **API风格** | Python 函数调用 | RESTful API |
| **数据请求** | 直接 Python 函数 | Axios + React Query |
| **服务器** | Streamlit Server | Uvicorn (ASGI) |
| **容器化** | 无 | Docker Compose |
| **端口** | 8501 | 前端:5173 后端:8000 |

---

## 文件映射关系

### 前端文件映射

| v1.0 路径 | v2.0 路径 | 说明 |
|----------|----------|------|
| `apps/smart_agent_enhanced.py` | `frontend/src/pages/tourist/` | 游客端应用 |
| `apps/government_dashboard.py` | `frontend/src/pages/government/` | 政府端应用 |
| (无企业端) | `frontend/src/pages/enterprise/` | 新增企业端 |
| `src/ui/` | `frontend/src/components/` | UI组件 |

### 后端文件映射

| v1.0 路径 | v2.0 路径 | 说明 |
|----------|----------|------|
| `src/data/real_data_service.py` | `backend/app/services/real_service.py` | 真实数据服务 |
| `src/data/base_data_service.py` | `backend/app/services/base_service.py` | 基础服务类 |
| `src/core/dialogue_engine.py` | `backend/app/integrations/llm_client.py` | LLM 对话引擎 |

### 已废弃模块

| v1.0 路径 | v2.0 位置 | 状态 |
|----------|----------|------|
| `pipelines/` | `backup_old/pipelines/` | 已废弃，仅供参考 |
| `processors/` | `backup_old/processors/` | 已废弃，仅供参考 |
| `fetchers/` | `backup_old/fetchers/` | 已废弃，仅供参考 |
| `config/paths.py` | `backend/app/config/` | 功能已迁移 |
| `scripts/` | `start-dev.ps1` | 替换为 PowerShell 脚本 |

---

## API 变更对照

### 游客端 API

| v1.0 (Python 函数) | v2.0 (REST API) | 说明 |
|-------------------|----------------|------|
| `get_attractions()` | `GET /api/v1/tourist/attractions` | 获取景点列表 |
| `get_attraction_detail(id)` | `GET /api/v1/tourist/attractions/{id}` | 景点详情 |
| `chat(message)` | `POST /api/v1/tourist/chat` | AI 对话 |
| `plan_itinerary(days, city)` | `POST /api/v1/tourist/plan` | 行程规划 |

### 政府端 API

| v1.0 (Python 函数) | v2.0 (REST API) | 说明 |
|-------------------|----------------|------|
| `get_heatmap_data()` | `GET /api/v1/government/heatmap` | 热力图数据 |
| `get_forecasts()` | `GET /api/v1/government/forecasts` | 客流预测 |
| `get_alerts()` | `GET /api/v1/government/alerts` | 预警信息 |

---

## 代码迁移示例

### 前端调用示例

**v1.0 (Streamlit)**:
```python
import streamlit as st
from src.data.real_data_service import real_data_service

# 直接调用 Python 函数
attractions = real_data_service.get_attractions()
st.write(attractions)
```

**v2.0 (React)**:
```typescript
import { touristApi } from '@/services/touristApi';
import { useQuery } from '@tanstack/react-query';

// 通过 API 调用
const { data: attractions } = useQuery({
  queryKey: ['attractions'],
  queryFn: () => touristApi.getAttractions()
});
```

### 后端服务示例

**v1.0 (直接调用)**:
```python
from src.data.real_data_service import real_data_service

data = real_data_service.get_attractions()
```

**v2.0 (API 路由)**:
```python
from app.services.factory import get_data_service

@router.get("/attractions")
async def get_attractions():
    service = get_data_service()
    return await service.get_attractions()
```

---

## 启动方式变更

### v1.0 启动方式

```bash
# 启动游客端
streamlit run apps/smart_agent_enhanced.py

# 启动政府端
streamlit run apps/government_dashboard.py

# 数据处理
python pipelines/main_data_pipeline.py
```

### v2.0 启动方式

```bash
# 一键启动（推荐）
.\start-dev.ps1

# Docker 部署
docker-compose up -d

# 手动启动
# 后端
cd backend && uvicorn app.main:app --reload

# 前端
cd frontend && npm run dev
```

---

## 数据流变更

### v1.0 数据流

```
用户操作
   ↓
Streamlit 组件
   ↓
Python 函数调用
   ↓
数据处理模块
   ↓
返回结果
   ↓
Streamlit 显示
```

### v2.0 数据流

```
用户操作
   ↓
React 组件
   ↓
API 请求 (Axios)
   ↓
FastAPI 路由
   ↓
服务层 (Factory)
   ↓
数据处理模块
   ↓
JSON 响应
   ↓
React Query 缓存
   ↓
组件显示
```

---

## 状态管理变更

### v1.0 (Streamlit Session State)

```python
import streamlit as st

# 设置状态
if 'user_id' not in st.session_state:
    st.session_state.user_id = generate_id()

# 读取状态
user_id = st.session_state.user_id
```

### v2.0 (Zustand)

```typescript
import { useAppStore } from '@/stores/appStore';

// 设置状态
const setUser = useAppStore(state => state.setUser);
setUser({ id: '123', name: '张三' });

// 读取状态
const user = useAppStore(state => state.currentUser);
```

---

## 配置文件变更

### v1.0 配置

```python
# config/paths.py
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
```

### v2.0 配置

```python
# backend/app/config/settings.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATA_SOURCE: Literal["mock", "real"] = "mock"
    LLM_PROVIDER: str = "zhipu"
    API_PORT: int = 8000
```

```typescript
// frontend/.env
VITE_API_BASE_URL=http://localhost:8000
```

---

## 迁移建议

### 从 v1.0 迁移到 v2.0

1. **备份数据**
   ```bash
   cp -r data/ data_backup/
   ```

2. **安装依赖**
   ```bash
   # 后端
   cd backend && pip install -r requirements.txt

   # 前端
   cd frontend && npm install
   ```

3. **配置环境变量**
   - 复制 `backend/.env.example` 到 `backend/.env`
   - 配置 LLM API 密钥

4. **启动服务**
   ```bash
   .\start-dev.ps1
   ```

5. **验证功能**
   - 访问 http://localhost:5173
   - 测试核心功能

---

## 原版代码位置

原版代码已移至 `backup_old/` 目录，仅供存档参考：

```
backup_old/
├── pipelines/          # 数据处理管道
├── processors/         # 数据处理器
├── fetchers/           # 数据获取器
├── apps/               # Streamlit 应用
├── src/                # 数据服务模块
├── config/             # 配置文件
└── examples/           # 示例代码
```

---

## 常见问题

### Q: 为什么从 Streamlit 迁移到 React？

**A**: 主要原因：
- **更好的用户体验**：React 提供更流畅的交互
- **前后端分离**：便于独立开发和部署
- **现代化技术栈**：更好的可维护性和扩展性
- **企业级应用**：更适合生产环境

### Q: 原版数据处理管道是否还能使用？

**A**: 原版管道代码已移至 `backup_old/pipelines/`。当前架构下，数据处理逻辑已集成到后端服务中。

### Q: 如何访问原版应用？

**A**: 原版代码位于 `backup_old/` 目录。如需运行，需切换到该目录并安装原版依赖。

### Q: 数据格式是否兼容？

**A**: 数据目录 `data/` 保持不变，两个版本使用相同的数据格式。

---

## 获取帮助

如有迁移相关问题，请参考：
- [部署指南.md](../部署指南.md) - 详细部署说明
- [PROJECT_STRUCTURE.md](./PROJECT_STRUCTURE.md) - 项目结构说明
- [README.md](../README.md) - 项目概述

---

**文档维护**：随项目进展持续更新
**最后更新**：2026-01-25
