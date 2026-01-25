# AI启动指令 - 山西文旅智能体

> 🤖 供AI使用的快速启动指令

---

## 项目信息
- **名称**：山西文旅智能体数据处理引擎
- **架构**：React + FastAPI
- **工作目录**：`E:\工作区\shanxi-tourism-agent`

---

## 🚀 AI自动启动指令

### 准备工作
```bash
# 停止现有进程
taskkill /F /IM node.exe 2>nul & taskkill /F /IM python.exe 2>nul & echo DONE
```

### 启动后端（后台运行）
```bash
cd E:\工作区\shanxi-tourism-agent\backend && start /B cmd /c "python -m uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload"
```

### 启动前端（后台运行）
```bash
cd E:\工作区\shanxi-tourism-agent\frontend && start /B cmd /c "npm run dev"
```

---

## 📊 端口信息

| 服务 | 端口 | 地址 |
|------|------|------|
| 后端 API | 8004 | http://localhost:8004 |
| 前端 | 5178 | http://localhost:5178 |
| API文档 | 8004 | http://localhost:8004/api/docs |

---

## ✅ 启动验证

### 检查后端日志
```
✅ Uvicorn running on http://0.0.0.0:8004
✅ Application startup complete
```

### 检查前端日志
```
✅ VITE ready in xxx ms
✅ ➜  Local:   http://localhost:5178/
```

### 访问测试
```
✅ 浏览器打开: http://localhost:5178
✅ 看到三个tab：游客端、企业端、政府端
✅ 右上角有数据源切换器
✅ 天气面板能显示所有城市天气
✅ 推荐景点能正常显示
```

---

## 🔧 端口变更处理

### 后端换端口
修改 `frontend/vite.config.ts` 第12行：
```ts
target: 'http://localhost:新端口'
```

### 前端换端口
```bash
npm run dev -- --port 新端口
```

---

## 🐛 快速故障排查

| 问题 | 解决方案 |
|------|----------|
| CORS错误 | 检查 vite.config.ts 的 target 是否等于后端端口 |
| 404推荐错误 | 检查后端日志，应该用 /recommendations（复数） |
| 天气不显示 | 检查后端日志是否有天气API调用，切换到"真实数据" |
| 页面空白 | 检查浏览器Console和Network标签的错误信息 |

---

## 📁 关键配置文件

| 文件 | 作用 |
|------|------|
| [backend/app/main.py](backend/app/main.py) | 后端入口，CORS配置 |
| [frontend/src/services/api.ts](frontend/src/services/api.ts) | API服务层，BASE_URL配置 |
| [frontend/vite.config.ts](frontend/vite.config.ts) | Vite配置，proxy配置 |

---

## 📝 重要提示

- ⚠️ 后端需要Python 3.8+
- ⚠️ 前端需要Node.js 14+
- ⚠️ 天气API需要外网连接
- ✅ 开发环境CORS已配置，允许所有localhost端口
- ✅ 代码修改后会自动热更新（无需手动重启）

---

**如果遇到问题，查看完整文档**：[启动指南.md](启动指南.md)
