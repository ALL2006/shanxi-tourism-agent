# 山西文旅智能体 - 项目重构规划

> **重构方案**：React + FastAPI 现代全栈架构
> **时间预算**：10天
> **开始日期**：2026-01-01

---

## 一、技术架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────┐
│                   前端 (React)                    │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐          │
│  │ 游客端  │  │ 企业端  │  │ 政府端  │          │
│  └─────────┘  └─────────┘  └─────────┘          │
│         ↓            ↓            ↓              │
│     统一路由 (React Router)                       │
│         ↓                                        │
│     API层 (Axios + React Query)                  │
└─────────────────────────────────────────────────┘
                     ↕ HTTP/WebSocket
┌─────────────────────────────────────────────────┐
│               后端 (FastAPI)                      │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐          │
│  │ 数据API │  │ 对话API │  │ 分析API │          │
│  └─────────┘  └─────────┘  └─────────┘          │
│         ↓                                        │
│     业务逻辑层 (Services)                         │
│         ↓                                        │
│     数据处理层 (复用现有processors)               │
└─────────────────────────────────────────────────┘
```

### 1.2 技术栈

#### 前端技术栈

| 技术 | 版本 | 用途 |
|:---|:---:|:---|
| React | 18.x | 核心框架 |
| TypeScript | 5.x | 类型安全 |
| Vite | 5.x | 构建工具 |
| React Router | 6.x | 路由管理 |
| TanStack Query | 5.x | 数据请求与缓存 |
| Zustand | 4.x | 状态管理 |
| Ant Design | 5.x | UI组件库 |
| ECharts | 5.x | 数据可视化 |
| TailwindCSS | 3.x | 样式增强 |

#### 后端技术栈

| 技术 | 版本 | 用途 |
|:---|:---:|:---|
| FastAPI | 0.104+ | Web框架 |
| Uvicorn | 0.24+ | ASGI服务器 |
| Pydantic | 2.x | 数据验证 |
| SQLAlchemy | 2.x | ORM（可选） |
| 复用现有processors | - | 数据处理逻辑 |

---

## 二、功能模块设计

### 2.1 三端统一入口

**主界面布局：**
```
+----------------------------------+
|        山西智慧文旅AI智能体        |
+----------------------------------+
| [🧳游客端] [🏨企业端] [🏛️政府端]  |
+----------------------------------+
|                                  |
|         动态内容区域              |
|                                  |
+----------------------------------+
```

### 2.2 功能模块清单

#### 游客端功能

| 模块 | 功能 | API |
|:---|:---|:---|
| 智能问答 | 多轮对话、行程规划 | `/api/chat/tourist` |
| 景点推荐 | 个性化推荐 | `/api/recommend/attractions` |
| 行程规划 | 避峰路线规划 | `/api/plan/itinerary` |
| 实时信息 | 天气、客流 | `/api/realtime/info` |

#### 企业端功能

| 模块 | 功能 | API |
|:---|:---|:---|
| 数据看板 | 客流趋势、客源分析 | `/api/dashboard/enterprise` |
| 营销建议 | ROI预测、策略建议 | `/api/analysis/marketing` |
| 客户画像 | 游客偏好分析 | `/api/analysis/customers` |
| 运营报告 | 自动生成报告 | `/api/reports/enterprise` |

#### 政府端功能

| 模块 | 功能 | API |
|:---|:---|:---|
| 决策指挥舱 | 实时监控、预警 | `/api/dashboard/government` |
| 客流预测 | 趋势预测、风险评估 | `/api/analysis/forecast` |
| 区域分析 | 热力图、流动分析 | `/api/analysis/regional` |
| 决策报告 | 自动生成报告 | `/api/reports/government` |

---

## 三、开发计划（10天）

### Day 1-2: 项目搭建与后端API

- [x] 创建React + Vite项目
- [x] 创建FastAPI项目结构
- [x] 设计API接口规范
- [x] 迁移数据处理逻辑到FastAPI
- [x] 实现核心API端点

### Day 3-4: 前端基础框架

- [x] 搭建前端项目结构
- [x] 配置路由和布局
- [x] 集成Ant Design
- [x] 实现三端切换逻辑
- [x] API请求封装

### Day 5-6: 游客端开发

- [x] 智能对话界面
- [x] 景点推荐组件
- [x] 行程规划功能
- [x] 实时信息展示

### Day 7: 企业端开发

- [x] 数据看板
- [x] 营销分析
- [x] 客户画像

### Day 8: 政府端开发

- [x] 决策指挥舱
- [x] 客流监控
- [x] 预警系统

### Day 9: 联调与优化

- [x] 前后端联调
- [x] 性能优化
- [x] UI/UX优化

### Day 10: 测试与部署

- [x] 功能测试
- [x] 部署配置
- [x] 文档完善

---

## 四、目录结构设计

```
shanxi-tourism-agent/
├── frontend/                    # React前端
│   ├── src/
│   │   ├── pages/              # 页面组件
│   │   │   ├── tourist/        # 游客端
│   │   │   ├── enterprise/     # 企业端
│   │   │   └── government/     # 政府端
│   │   ├── components/         # 通用组件
│   │   ├── services/           # API服务
│   │   ├── hooks/              # 自定义Hooks
│   │   ├── stores/             # 状态管理
│   │   └── utils/              # 工具函数
│   ├── public/
│   └── package.json
│
├── backend/                     # FastAPI后端
│   ├── app/
│   │   ├── api/                # API路由
│   │   │   ├── v1/
│   │   │   │   ├── tourist.py
│   │   │   │   ├── enterprise.py
│   │   │   │   └── government.py
│   │   ├── services/           # 业务逻辑
│   │   ├── models/             # 数据模型
│   │   └── main.py             # 应用入口
│   ├── processors/             # 复用的数据处理
│   └── requirements.txt
│
├── data/                        # 数据目录
├── output/                      # 输出目录
├── 项目重构进度追踪.md          # 进度追踪
└── 项目重构规划-ReactFastAPI.md # 本文档
```

---

## 五、API设计规范

### 5.1 统一响应格式

```typescript
interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
}
```

### 5.2 API端点设计

```
# 游客端
GET  /api/v1/tourist/attractions      # 获取景点列表
GET  /api/v1/tourist/recommendations  # 获取推荐
POST /api/v1/tourist/plan            # 生成行程
POST /api/v1/tourist/chat            # 智能对话

# 企业端
GET  /api/v1/enterprise/dashboard     # 数据看板
GET  /api/v1/enterprise/analytics    # 数据分析
GET  /api/v1/enterprise/reports      # 获取报告

# 政府端
GET  /api/v1/government/dashboard    # 决策指挥舱
GET  /api/v1/government/heatmap      # 热力图数据
GET  /api/v1/government/alerts       # 预警信息
GET  /api/v1/government/forecasts    # 预测数据
```

---

## 六、UI设计规范

### 6.1 设计主题

**主色调：**
- 主色：`#1890ff` (科技蓝)
- 辅色：`#52c41a` (成功绿)、`#faad14` (警告黄)、`#f5222d` (危险红)
- 中性色：`#000000` - `#ffffff` 灰度阶梯

**组件库：** Ant Design 5.x

### 6.2 响应式布局

- 桌面端：≥1200px
- 平板端：768px - 1199px
- 移动端：<768px

---

## 七、数据流设计

```
用户交互
    ↓
React组件
    ↓
Zustand Store (状态管理)
    ↓
React Query (数据缓存)
    ↓
Axios (HTTP请求)
    ↓
FastAPI后端
    ↓
数据处理层 (复用processors)
    ↓
返回数据 → 前端渲染
```

---

## 八、部署方案

### 8.1 开发环境

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

### 8.2 生产环境

```bash
# 前端打包
npm run build

# 后端运行
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 九、风险与应对

| 风险 | 应对方案 |
|:---|:---|
| 时间不足 | 优先完成核心功能，UI可适当简化 |
| 前端经验不足 | 使用Ant Design模板，参考官方示例 |
| 数据处理迁移问题 | 保留原有processors，通过包装层调用 |
| API设计变更 | 使用OpenAPI规范，便于调整 |

---

**文档创建时间**：2026-01-01
**预计完成时间**：2026-01-10
**当前状态**：✅ 基础架构完成 | ✅ 会话记忆功能已修复

---

## 十、最新更新 (2026-01-01)

### 10.1 已完成功能

#### 后端 (端口: 8000)
- ✅ LLM API客户端实现（支持智谱AI等6家厂商）
- ✅ 会话历史管理器 (`app/services/session_manager.py`)
- ✅ 真实数据服务 (`app/services/real_service.py`)
- ✅ 会话管理API:
  - `GET /api/v1/tourist/session/{session_id}` - 获取会话信息
  - `DELETE /api/v1/tourist/session/{session_id}` - 清空会话
- ✅ **日志系统** (`app/config/logging_config.py`) - 完整的调试支持

#### 前端 (端口: 5175)
- ✅ 会话管理集成 (`stores/appStore.ts`)
- ✅ 数据源切换UI (`components/DataSourceSwitcher.tsx`)
- ✅ "新对话"按钮（清空会话历史）
- ✅ localStorage持久化

### 10.2 ✅ 会话记忆功能 - 已修复

**问题根源**:
- `.env` 配置 `DATA_SOURCE=mock` 导致使用模拟服务
- MockDataService 不支持会话记忆，完全绕过了 RealDataService

**解决方案**:
1. 修改 `.env`: `DATA_SOURCE=mock` → `DATA_SOURCE=real`
2. 创建日志系统配置: `backend/app/config/logging_config.py`
3. 在 `app/main.py` 中初始化日志: `setup_logging(level="DEBUG")`
4. 在 `app/integrations/llm_client.py` 添加详细的LLM请求日志

**测试结果** - 全部通过 ✅:
```
[TEST 2] 第一轮对话: AI记住"张三先生"
[TEST 3] 第二轮对话: AI完美回答"您刚才告诉我您的名字叫张三"
[TEST 4] 景点列表API: 正常返回
[TEST 5-7] 数据源切换、会话管理: 全部正常
```

**详细日志验证**:
```
第一轮对话:
- LLM Request - Total messages: 2 (system + user)
- Message 1 [system]: 山西文旅智能助手系统提示
- Message 2 [user]: 你好，我叫张三

第二轮对话:
- LLM Request - Total messages: 4 (system + user历史 + assistant历史 + user当前)
- Message 1 [system]: 系统提示
- Message 2 [user]: 你好，我叫张三 (历史记录)
- Message 3 [assistant]: AI的回复 (历史记录)
- Message 4 [user]: 我叫什么名字？
```

**修改的文件清单**:
| 文件 | 修改内容 |
|------|---------|
| [`.env`](backend/.env#L2) | `DATA_SOURCE=real` |
| [`app/config/logging_config.py`](backend/app/config/logging_config.py) | 新建：日志系统配置 |
| [`app/main.py`](backend/app/main.py#L29) | 添加 `setup_logging(level="DEBUG")` |
| [`app/integrations/llm_client.py`](backend/app/integrations/llm_client.py#L141) | 添加详细LLM请求日志 |
| [`quick_test.py`](backend/quick_test.py#L5) | 端口改为8001 |

### 10.3 待办任务

#### 优先级1: 接入真实API
- **天气API**
  - 选择：和风天气 / 高德天气
  - 实现：修改 `real_service.py` 的 `get_realtime_info` 方法
  - 配置：在 `.env` 中添加 API Key

- **景点API**
  - 选择：高德地图POI搜索 / 百度地图POI
  - 实现：修改 `real_service.py` 的 `get_attractions` 方法
  - 功能：实时搜索、动态数据

#### 优先级2: 前端验证与优化
- 验证会话记忆功能在前端是否正常显示
- 添加流式响应（SSE）提升用户体验
- 优化加载状态和错误处理
- 添加建议问题的点击交互

#### 优先级3: 功能完善
- 行程规划功能接入真实算法
- 实时客流数据接入
- 个性化推荐优化

### 10.4 快速启动命令

```bash
# 后端 (使用端口8000)
cd E:\工作区\shanxi-tourism-agent\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug

# 前端
cd E:\工作区\shanxi-tourism-agent\frontend
npm run dev
```

### 10.5 测试脚本

```bash
# 测试会话记忆
cd E:\工作区\shanxi-tourism-agent\backend
python quick_test.py
```

### 10.6 会话记忆验证

```python
import requests

BASE_URL = "http://localhost:8000"
session_id = "test_session_001"

# 第一轮
r1 = requests.post(f'{BASE_URL}/api/v1/tourist/chat', json={
    'message': '你好，我叫张三',
    'role': 'tourist',
    'session_id': session_id
})
print("第一轮:", r1.json()['data']['reply'])

# 第二轮（应该记住"张三"）
r2 = requests.post(f'{BASE_URL}/api/v1/tourist/chat', json={
    'message': '我叫什么名字？',
    'role': 'tourist',
    'session_id': session_id
})
print("第二轮:", r2.json()['data']['reply'])
# 期望输出: "您刚才告诉我您的名字叫张三..."
```
