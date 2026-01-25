# 给下一个AI的完整工作提示词

> **更新时间**: 2026-01-01
> **项目状态**: ✅ 会话记忆功能已修复，UI已全面优化，基础功能正常运行
> **工作目录**: E:\工作区\shanxi-tourism-agent
> **当前开发方向**: 🔥 **专注Mock模式数据增强**

---

## ⚠️ 重要：当前开发意图

**用户已明确指示：专注于Mock模式的数据增强开发**

### 为什么专注Mock模式？
1. **稳定可控**: 不依赖第三方API，演示环境稳定
2. **快速迭代**: 数据调整方便，快速响应需求变化
3. **成本低廉**: 无API调用费用
4. **演示友好**: 数据可精确控制，展示效果最佳

### 开发目标
通过数据模拟增强，让Mock模式达到"以假乱真"的演示效果，包括：
- 时间感知数据（小时/周末/季节效应）
- 智能对话场景扩展（14种 → 30+种）
- 预测算法优化（多因素综合）
- 动态预警触发系统

**详细计划**: 请阅读 `MOCK_ENHANCEMENT_PLAN.md` 了解完整的开发计划。

**注意**: 暂时不需要接入真实API（天气/景点等），专注于Mock数据的质量提升。

---

## 📚 文档导航（按优先级阅读）

作为AI助手，接手此项目时请按以下顺序阅读文档：

1. **本文档** (NEXT_AI_PROMPT.md) - 当前状态和快速上手
2. **MOCK_ENHANCEMENT_PLAN.md** - Mock模式增强计划（当前重点）
3. **项目可演示价值深度总结.md** - 项目价值和功能清单
4. **PROGRESS_REPORT.md** - 详细开发进度
5. **项目重构规划-ReactFastAPI.md** - 技术架构说明

---

## 🚀 快速启动（第一步）

### 启动后端服务

```bash
# 进入后端目录
cd E:\工作区\shanxi-tourism-agent\backend

# 清理端口（如需要）
npx -y kill-port 8001

# 启动服务（当前使用8001端口）
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --log-level debug
```

**验证后端**: 访问 http://localhost:8001/api/docs （Swagger文档）

### 启动前端服务

```bash
# 进入前端目录
cd E:\工作区\shanxi-tourism-agent\frontend

# 启动开发服务器
npm run dev
```

**验证前端**: 访问显示的端口（通常是5173-5177之间的可用端口）

### 快速测试

```bash
# 进入后端目录
cd E:\工作区\shanxi-tourism-agent\backend

# 运行测试脚本
python quick_test.py
```

**期望结果**: 全部7项测试通过，包括会话记忆功能。

---

## 📖 项目理解速览

### 项目本质

这是一个**双轨并行**的智慧文旅AI智能体解决方案：

```
┌─────────────────────────────────────────────────────────────┐
│                   完整的智能体解决方案                        │
├─────────────────────────────────────────────────────────────┤
│  线上平台（聚智智能平台）     +     本地应用（React+FastAPI） │
│  • 智能体指令设计            •     三端完整界面             │
│  • 知识库（12个文件）         •     可交互演示              │
│  • MCP工具集成                •     技术实力展示            │
│  【已提交，占10%】             【可演示，占70%】           │
└─────────────────────────────────────────────────────────────┘
```

**核心策略**: "线上保资格，线下拼实力！"

### 技术架构

```
前端: React 18 + TypeScript + Vite + Ant Design + TanStack Query + Zustand
         ↓ HTTP/REST API
后端: FastAPI + Uvicorn + Pydantic + pytest
         ↓
AI:   智谱AI (glm-4-flash) + 会话管理
         ↓
数据: 67,487条真实信令记录处理
```

### 三端功能

| 端 | 用户 | 核心功能 |
|:---|:---|:---|
| **游客端** | 赴晋游客 | 智能对话、行程规划、景点推荐 |
| **企业端** | 景区/酒店/旅行社 | 数据看板、客户分析、营销建议 |
| **政府端** | 文旅主管部门 | 决策指挥舱、客流预测、预警系统 |

---

## ✅ 当前已完成的工作

### 最近修复（2026-01-01）

#### 会话记忆功能 - 已完全修复 ✅

**问题**: 多轮对话无法记住上下文
**根源**: `.env` 配置 `DATA_SOURCE=mock` 导致使用错误的服务
**解决**:
1. 修改 `.env`: `DATA_SOURCE=real`
2. 创建日志系统 (`backend/app/config/logging_config.py`)
3. 添加详细LLM请求日志
4. 配置日志初始化 (`main.py`)

**测试结果**: 全部7项测试通过 ✅
```
[TEST 2] 第一轮: AI记住"张三先生"
[TEST 3] 第二轮: AI完美回答"您刚才告诉我您的名字叫张三"
```

#### UI全面优化 - 已完成 ✅

**问题**: 原UI丑陋、杂乱无章、缺乏可用性

**优化内容**:

1. **主布局 (App.tsx)**:
   - 侧边栏渐变背景 (#001529 → #002140)
   - 添加阴影效果增强层次感
   - Logo区域优化，折叠时显示图标
   - 顶部栏高度增加到72px
   - 页面标题添加彩色Badge标识
   - 菜单背景透明化，选中态更明显
   - 整体背景改为浅灰色 (#f0f2f5)

2. **数据源切换器 (DataSourceSwitcher.tsx)**:
   - 添加图标增强视觉效果
   - 状态标签添加颜色区分
   - 添加Tooltip提示说明
   - 组件尺寸调整为large

3. **游客端对话界面 (TouristChat.tsx)**:
   - 消息气泡圆角增大（12px）
   - 添加阴影和淡入动画
   - 头像尺寸增大到40px
   - 建议问题采用彩色标签
   - 实时信息卡片采用水平布局
   - 聊天区域添加标题栏显示助手状态
   - 输入区域添加视觉分隔

**修改的文件**:
- `frontend/src/App.tsx`
- `frontend/src/components/DataSourceSwitcher.tsx`
- `frontend/src/pages/tourist/TouristChat.tsx`

#### 前端导入错误修复 - 已完成 ✅

**问题**: 多个组件导入错误导致白屏

**修复**:
1. `ApiResponse` 类型导入改为 `import type`
2. 删除 `types/index.ts` 中重复的 `ApiResponse` 定义
3. `AnalysisOutlined` → `BarChartOutlined`
4. `HeatMapOutlined` → `FireOutlined`

### 基础架构（100%完成）

#### 后端完成度

| 模块 | 功能 | 状态 |
|:---|:---|:---:|
| **游客端API** | 智能对话、景点推荐、行程规划、实时信息 | ✅ 100% |
| **企业端API** | 数据看板、客户分析、营销分析 | ✅ 100% |
| **政府端API** | 决策指挥舱、热力图、预警、预测 | ✅ 100% |
| **会话管理** | 多轮对话上下文记忆 | ✅ 100% |
| **LLM集成** | 智谱AI等6家厂商支持 | ✅ 100% |
| **数据服务层** | Mock/Real数据源切换 | ✅ 100% |
| **日志系统** | 完整的调试支持 | ✅ 100% |
| **CORS配置** | 支持5173-5177端口 | ✅ 100% |

#### 前端完成度

| 页面 | 功能 | 状态 |
|:---|:---|:---:|
| **TouristChat** | 智能对话、多轮对话、建议问题 | ✅ 100% |
| **TouristAttractions** | 景点列表、筛选、搜索、收藏 | ✅ 100% |
| **TouristItinerary** | 行程规划、时间轴展示 | ✅ 100% |
| **EnterpriseDashboard** | 数据看板、客流趋势 | ✅ 100% |
| **EnterpriseAnalytics** | 客户画像、营销分析 | ✅ 100% |
| **GovernmentDashboard** | 预警、预测、决策报告 | ✅ 100% |
| **GovernmentHeatmap** | 热力图、区域排名 | ✅ 100% |

#### 测试覆盖

| 类型 | 用例数 | 覆盖率 | 状态 |
|:---|:---:|:---:|:---:|
| **后端测试** | 30个 | 96%+ | ✅ 全部通过 |
| **前端测试** | 16个 | N/A | ✅ 全部通过 |

---

## 📋 下一步待办事项（按优先级）

### 🎯 当前重点：Mock模式数据增强

**详细计划**: 参考 `MOCK_ENHANCEMENT_PLAN.md`

#### 阶段一：时间感知数据（优先级：🔥 最高）
- **文件**: `backend/app/services/mock_service.py`
- **内容**: 小时系数、周末效应、季节变化
- **预计时间**: 1-2小时

#### 阶段二：智能对话场景扩展（优先级：🔥 最高）
- **文件**: `backend/app/services/mock_service.py` (chat方法)
- **内容**: 14种规则 → 30+种场景
- **预计时间**: 2-3小时

#### 阶段三：预测算法优化（优先级：⭐ 高）
- **文件**: `backend/app/services/mock_service.py` (get_forecasts)
- **内容**: 多因素综合预测
- **预计时间**: 2-3小时

#### 阶段四：动态预警触发（优先级：⭐ 高）
- **文件**: `backend/app/services/mock_service.py`
- **内容**: 基于数据的动态预警
- **预计时间**: 1-2小时

---

### 📌 之前规划的待办（暂时搁置）

#### 优先级1: 接入真实API（1-2周）
**状态**: 暂时搁置，专注Mock模式增强

#### 优先级2: 前端功能增强
**状态**: UI已优化，暂无新需求

#### 优先级3: 答辩准备
**状态**: Mock数据增强完成后再考虑

---

### 📌 原待办事项（保留参考）

#### 天气API（搁置中）
- **选择**: 和风天气 / 高德天气
- **实现位置**: `backend/app/services/real_service.py` 的 `get_realtime_info` 方法
- **配置**: 在 `.env` 中添加 `WEATHER_API_KEY`
- **参考文档**: https://dev.qweather.com/

#### 景点API（搁置中）
- **选择**: 高德地图POI搜索 / 百度地图POI
- **实现位置**: `backend/app/services/real_service.py` 的 `get_attractions` 方法
- **功能**: 实时搜索、动态数据
- **参考文档**: https://lbs.amap.com/

#### 前端功能增强（暂无新需求）
1. **添加流式响应（SSE）**
   - 实现Server-Sent Events
   - 前端逐字显示AI回复
   - 参考代码: `backend/app/api/v1/tourist.py`

2. **优化加载状态**
   - 添加骨架屏组件
   - 错误边界处理
   - 重试机制

3. **建议问题交互**
   - 当前已实现点击功能
   - 可添加发送动画

### 优先级3: 答辩准备（如需要）

1. **制作答辩PPT**（12页结构已提供）
2. **录制演示视频**
3. **准备Q&A话术**
4. **测试演示流程**

---

## 📁 关键文件位置

### 配置文件

| 文件 | 路径 | 说明 |
|:---|:---|:---|
| **环境配置** | `backend/.env` | DATA_SOURCE=real ✅ |
| **日志配置** | `backend/app/config/logging_config.py` | 新建 ✅ |
| **应用入口** | `backend/app/main.py` | FastAPI应用 + CORS配置 |
| **前端配置** | `frontend/.env` | VITE_API_BASE_URL=http://localhost:8001 |
| **Vite配置** | `frontend/vite.config.ts` | 构建配置 |

### 核心代码

| 类型 | 路径 | 说明 |
|:---|:---|:---|
| **会话管理** | `backend/app/services/session_manager.py` | 多轮对话核心 |
| **真实服务** | `backend/app/services/real_service.py` | LLM调用 |
| **LLM客户端** | `backend/app/integrations/llm_client.py` | 智谱AI等 |
| **游客API** | `backend/app/api/v1/tourist.py` | 游客端路由 |
| **企业API** | `backend/app/api/v1/enterprise.py` | 企业端路由 |
| **政府API** | `backend/app/api/v1/government.py` | 政府端路由 |
| **前端状态** | `frontend/src/stores/appStore.ts` | 会话状态管理 |
| **数据源状态** | `frontend/src/stores/dataSourceStore.ts` | 数据源切换 |
| **主布局** | `frontend/src/App.tsx` | 应用主框架 |
| **聊天组件** | `frontend/src/pages/tourist/TouristChat.tsx` | 对话界面 |

### 测试文件

| 类型 | 路径 | 说明 |
|:---|:---|:---|
| **快速测试** | `backend/quick_test.py` | API功能测试（7项） |
| **后端测试** | `backend/tests/` | pytest测试用例（30个） |
| **前端测试** | `frontend/src/*.test.ts` | Vitest测试用例（16个） |

### 文档文件

| 文档 | 路径 | 用途 |
|:---|:---|:---|
| **交接提示** | `NEXT_AI_PROMPT.md` | 给AI的提示词（本文档） |
| **可演示总结** | `项目可演示价值深度总结.md` | 演示价值分析 |
| **进度报告** | `PROGRESS_REPORT.md` | 项目进度 |
| **重构规划** | `项目重构规划-ReactFastAPI.md` | 技术方案 |

---

## 🔧 常见问题与解决方案

### Q1: 后端启动失败 - 端口被占用

**错误信息**:
```
ERROR: [Errno 10048] error while attempting to bind on address ('0.0.0.0', 8000)
```

**解决方案**:
```bash
# 方式一：使用kill-port
npx -y kill-port 8000
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 方式二：使用其他端口
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Q2: 会话记忆不工作

**检查清单**:
1. `.env` 文件中 `DATA_SOURCE=real` ✅
2. 后端启动时看到日志输出
3. API调用时传递了 `session_id` 参数

**调试方法**:
```bash
# 查看后端日志
# 应该看到类似输出：
# [app.services.real_service] INFO: [DEBUG] Session ID: xxx
# [app.services.real_service] INFO: [DEBUG] History length: 2
# [app.integrations.llm_client] INFO: [DEBUG] LLM Request - Total messages: 4
```

### Q3: 前端无法连接后端

**检查清单**:
1. 后端服务是否启动（http://localhost:8001/api/docs）
2. 前端环境变量配置（`frontend/.env`）
3. API代理配置是否正确

**解决方案**:
```typescript
// frontend/.env
VITE_API_BASE_URL=http://localhost:8001  // 确保端口一致
```

### Q4: 测试失败

**后端测试**:
```bash
cd backend
pytest -v  # 查看详细错误
pytest --cov=app --cov-report=html  # 生成覆盖率报告
```

**前端测试**:
```bash
cd frontend
npm run test  # 运行测试
```

### Q5: LLM API调用失败

**检查清单**:
1. `.env` 文件中 `LLM_API_KEY` 是否配置
2. API Key 是否有效（智谱AI）
3. 网络连接是否正常

---

## 🎯 核心技术栈速查

### 后端依赖

```bash
# 核心框架
fastapi==0.104.0
uvicorn[standard]==0.24.0
pydantic==2.5.2

# LLM集成
httpx==0.28.1

# 测试
pytest==7.4.3
pytest-cov==4.1.0
```

### 前端依赖

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "typescript": "^5.3.3",
    "antd": "^5.12.0",
    "@tanstack/react-query": "^5.17.0",
    "zustand": "^4.4.7",
    "axios": "^1.6.2",
    "echarts": "^5.4.3",
    "react-router-dom": "^6.21.0"
  }
}
```

---

## 📊 数据状态速查

### 当前数据来源

| 数据类型 | 来源 | 状态 |
|:---|:---:|:---:|
| **对话响应** | 智谱AI LLM | ✅ 真实 |
| **景点数据** | 固定列表 | 🔴 Mock |
| **天气数据** | 模拟生成 | 🔴 Mock |
| **客流数据** | 算法生成 | 🔴 Mock |
| **统计数据** | 模拟生成 | 🔴 Mock |

### 真实数据

| 数据类型 | 数量 | 说明 |
|:---|:---:|:---|
| **信令记录** | 67,487条 | 运营商真实数据（用于算法开发） |

---

## 🎓 项目背景速查

### 比赛信息

- **比赛**: 第五届"梧桐杯"数智创新大赛
- **赛道**: 智能体赛道 赛题三
- **题目**: 基于运营商位置信令数据的山西智慧文旅AI智能体助手
- **成绩**: 山西省第5名（本科生组，共10强队伍）
- **状态**: ✅ 晋级省级决赛

### 赛题要求

1. **数据汇聚与知识构建**: 多源数据融合、文旅知识图谱
2. **文旅态势智能分析**: 客流感知、行为洞察、体验监测
3. **智能交互与服务推荐**: 政府/企业/游客三方服务

**关键要求**: "需提供可演示的原型系统"

---

## 💡 开发建议

### 代码规范

- **Python**: PEP 8，使用black格式化
- **TypeScript**: ESLint + Prettier
- **Git**: 提交前运行测试

### 调试技巧

1. **查看日志**: 后端控制台会输出详细的DEBUG日志
2. **Swagger文档**: http://localhost:8001/api/docs
3. **浏览器控制台**: F12查看网络请求
4. **测试驱动**: 先写测试，再写功能

### 性能优化

1. **React组件**: 使用useMemo、useCallback
2. **API请求**: 使用TanStack Query缓存
3. **图表渲染**: 按需加载ECharts组件

---

## 🚀 给AI的工作流程建议

### 第一步：阅读文档
```bash
# 按顺序阅读
1. NEXT_AI_PROMPT.md（本文档）
2. 项目可演示价值深度总结.md
3. PROGRESS_REPORT.md
4. 项目重构规划-ReactFastAPI.md
```

### 第二步：启动服务
```bash
# 启动后端
cd E:\工作区\shanxi-tourism-agent\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --log-level debug

# 启动前端
cd E:\工作区\shanxi-tourism-agent\frontend
npm run dev
```

### 第三步：验证功能
```bash
# 运行测试
cd E:\工作区\shanxi-tourism-agent\backend
python quick_test.py
```

### 第四步：开始工作
根据待办事项优先级开始工作：
1. 接入真实API
2. 前端功能增强
3. 答辩准备

---

## ✅ 工作检查清单

在开始工作前，请确认：

- [ ] 后端服务已启动（http://localhost:8001/api/docs可访问）
- [ ] 前端服务已启动（http://localhost:5173-5177可访问）
- [ ] 运行过 `quick_test.py`，全部测试通过
- [ ] 已阅读所有关键文档
- [ ] 理解当前项目状态和待办事项

---

## 🎯 一句话总结

> 这是一个完整的、可演示的、UI已优化的**山西智慧文旅AI智能体**项目，基于React + FastAPI + 智谱AI，面向政府、企业、游客三类用户提供智能化服务，当前已完成基础架构和UI优化，待接入真实API数据。

---

**祝你工作顺利！** 🚀

**有问题随时查阅文档或查看日志输出。**
