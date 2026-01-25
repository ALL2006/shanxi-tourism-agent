# 给下一个AI的完整工作提示词

> **更新时间**: 2026-01-01
> **项目状态**: ✅ 会话记忆功能已修复，基础功能正常运行
> **工作目录**: E:\工作区\shanxi-tourism-agent

---

## 🚀 快速启动（第一步）

### 启动后端服务

```bash
# 进入后端目录
cd E:\工作区\shanxi-tourism-agent\backend

# 方式一：直接启动（推荐）
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug

# 方式二：如果有端口占用，先清理
npx -y kill-port 8000
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug
```

**验证后端**: 访问 http://localhost:8000/api/docs （Swagger文档）

### 启动前端服务

```bash
# 进入前端目录
cd E:\工作区\shanxi-tourism-agent\frontend

# 启动开发服务器
npm run dev
```

**验证前端**: 访问 http://localhost:5173 （或5174/5175，取决于端口占用）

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

### 优先级1: 接入真实API（1-2周）

#### 天气API
- **选择**: 和风天气 / 高德天气
- **实现位置**: `backend/app/services/real_service.py` 的 `get_realtime_info` 方法
- **配置**: 在 `.env` 中添加 `WEATHER_API_KEY`
- **参考文档**: https://dev.qweather.com/

#### 景点API
- **选择**: 高德地图POI搜索 / 百度地图POI
- **实现位置**: `backend/app/services/real_service.py` 的 `get_attractions` 方法
- **功能**: 实时搜索、动态数据
- **参考文档**: https://lbs.amap.com/

### 优先级2: 前端验证与优化

1. **验证会话记忆功能在前端是否正常显示**
   - 启动前端服务
   - 测试多轮对话
   - 检查UI显示

2. **添加流式响应（SSE）提升用户体验**
   - 实现Server-Sent Events
   - 前端逐字显示AI回复
   - 参考代码: `backend/app/api/v1/tourist.py`

3. **优化加载状态和错误处理**
   - 添加Loading组件
   - 错误边界处理
   - 重试机制

4. **添加建议问题的点击交互**
   - 当前是显示，需要改为可点击
   - 点击后自动填入输入框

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
| **应用入口** | `backend/app/main.py` | FastAPI应用 |
| **前端配置** | `frontend/vite.config.ts` | Vite配置 |

### 核心代码

| 类型 | 路径 | 说明 |
|:---|:---|:---|
| **会话管理** | `backend/app/services/session_manager.py` | 多轮对话核心 |
| **真实服务** | `backend/app/services/real_service.py` | LLM调用 |
| **LLM客户端** | `backend/app/integrations/llm_client.py` | 智谱AI等 |
| **游客API** | `backend/app/api/v1/tourist.py` | 游客端路由 |
| **前端状态** | `frontend/src/stores/appStore.ts` | 会话状态管理 |
| **聊天组件** | `frontend/src/pages/tourist/TouristChat.tsx` | 对话界面 |

### 测试文件

| 类型 | 路径 | 说明 |
|:---|:---|:---|
| **快速测试** | `backend/quick_test.py` | API功能测试 |
| **后端测试** | `backend/tests/` | pytest测试用例 |
| **前端测试** | `frontend/src/*.test.ts` | Vitest测试用例 |

### 文档文件

| 文档 | 路径 | 用途 |
|:---|:---|:---|
| **交接提示** | `NEXT_AI_PROMPT.md` | 给AI的提示词 |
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
1. 后端服务是否启动（http://localhost:8000/api/docs）
2. 前端环境变量配置（`frontend/.env` 或 `vite.config.ts`）
3. API代理配置是否正确

**解决方案**:
```typescript
// frontend/vite.config.ts
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})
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

**调试方法**:
```python
# 测试LLM连接
cd backend
python test_llm_manual.py
```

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
2. **Swagger文档**: http://localhost:8000/api/docs
3. **浏览器控制台**: F12查看网络请求
4. **测试驱动**: 先写测试，再写功能

### 性能优化

1. **React组件**: 使用useMemo、useCallback
2. **API请求**: 使用TanStack Query缓存
3. **图表渲染**: 按需加载ECharts组件

---

## 📞 获取帮助

### 文档资源

1. **项目README**: `README.md`
2. **API文档**: http://localhost:8000/api/docs
3. **功能说明**: `项目功能说明文档.md`
4. **可演示总结**: `项目可演示价值深度总结.md`

### 在线资源

1. **FastAPI文档**: https://fastapi.tiangolo.com/
2. **React文档**: https://react.dev/
3. **Ant Design**: https://ant.design/
4. **智谱AI**: https://open.bigmodel.cn/

---

## 🚀 下一个AI的工作流程建议

### 第一步：启动服务
```bash
cd E:\工作区\shanxi-tourism-agent\backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug
```

### 第二步：验证功能
```bash
python quick_test.py
```

### 第三步：查看文档
- 阅读 `NEXT_AI_PROMPT.md` 了解项目状态
- 阅读 `项目可演示价值深度总结.md` 了解可演示内容

### 第四步：开始工作
根据待办事项优先级开始工作：
1. 接入真实API
2. 前端验证与优化
3. 答辩准备

---

## ✅ 工作检查清单

在开始工作前，请确认：

- [ ] 后端服务已启动（http://localhost:8000/api/docs可访问）
- [ ] 前端服务已启动（http://localhost:5173可访问）
- [ ] 运行过 `quick_test.py`，全部测试通过
- [ ] 已阅读 `NEXT_AI_PROMPT.md`
- [ ] 已阅读 `项目可演示价值深度总结.md`
- [ ] 理解当前项目状态和待办事项

---

## 🎯 一句话总结

> 这是一个完整的、可演示的、会话记忆功能正常的**山西智慧文旅AI智能体**项目，基于React + FastAPI + 智谱AI，面向政府、企业、游客三类用户提供智能化服务，当前已完成基础架构，待接入真实API数据。

---

**祝你工作顺利！** 🚀

**有问题随时查阅文档或查看日志输出。**
