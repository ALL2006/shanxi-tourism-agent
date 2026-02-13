# 中英文双语切换功能开发计划

## 项目概述

**目标**: 为山西旅游智能代理项目添加中英文双语切换功能，提升国际游客体验

**当前版本**: v3.0
**预计工作量**: 10-13 周
**优先级**: 中-高（提升国际用户体验）

---

## 技术方案

### 选型: i18next

**推荐理由**:
- 成熟稳定的 React 国际化方案
- 优秀的 TypeScript 支持
- 灵活的命名空间和插值
- 支持动态加载和缓存

**依赖安装**:
```bash
npm install i18next react-i18next i18next-browser-languagedetector
```

---

## 实现阶段划分

### 阶段 1: 基础设施搭建 (1-2 周)

#### 前端配置

**新增文件**:
```
frontend/
├── src/
│   ├── i18n/
│   │   ├── config.ts           # i18next 配置
│   │   └── locales/
│   │       ├── zh/
│   │   │   └── translation.json
│   │       └── en/
│   │           └── translation.json
│   └── components/
│       └── LanguageSwitcher.tsx  # 语言切换组件
```

**配置示例**:
```typescript
// src/i18n/config.ts
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import LanguageDetector from 'i18next-browser-languagedetector'

const resources = {
  zh: {
    translation: { /* 中文翻译 */ }
  },
  en: {
    translation: { /* 英文翻译 */ }
  }
}

i18n
  .use(initReactI18next)
  .use(LanguageDetector)
  .init({
    resources,
    fallbackLng: 'zh',
    interpolation: { escapeValue: false },
    react: { useSuspense: false }
  })

export default i18n
```

#### 状态管理扩展

**修改文件**: `frontend/src/stores/appStore.ts`

**新增状态**:
```typescript
interface AppState {
  // ... 现有状态
  language: 'zh' | 'en'
  setLanguage: (lang: 'zh' | 'en') => void
}
```

---

### 阶段 2: 前端 UI 翻译 (2-3 周)

#### 需要翻译的组件

| 组件 | 文件路径 | 翻译内容 |
|------|----------|----------|
| 主应用 | `frontend/src/App.tsx` | 标题、菜单、按钮 |
| 游客端标签页 | `frontend/src/pages/tourist/index.tsx` | 标签名称 |
| 景点推荐 | `frontend/src/pages/tourist/TouristAttractions.tsx` | 筛选、标签 |
| 酒店推荐 | `frontend/src/pages/tourist/TouristHotels.tsx` | 设施、服务 |
| 行程规划 | `frontend/src/pages/tourist/TouristItinerary.tsx` | 天数、标签 |
| 个性化推荐 | `frontend/src/pages/tourist/TouristRecommendations.tsx` | 偏好、标签 |
| AI 聊天 | `frontend/src/pages/tourist/TouristChat.tsx` | 提示、按钮 |
| 企业端 | `frontend/src/pages/enterprise/` | 看板、标题 |
| 政府端 | `frontend/src/pages/government/` | 指挥舱、标签 |

#### 实现模式

**替换前**:
```tsx
<Button>发送</Button>
```

**替换后**:
```tsx
<Button>{t('chat.send')}</Button>
```

---

### 阶段 3: 后端国际化 (2 周)

#### API 响应翻译

**修改文件**: `backend/app/api/v1/` 所有路由

**实现方案**:
- 接受 `Accept-Language` 请求头
- 根据语言参数返回对应内容
- 使用翻译字典映射

**示例**:
```python
@router.get("/attractions")
async def get_attractions(
    lang: str = Header(None, description="Language preference"),
    ...
):
    messages = {
        "zh": {"success": True, "message": "获取到20个景点"},
        "en": {"success": True, "message": "Found 20 attractions"}
    }
    return messages.get(lang, messages["zh"])
```

#### 数据库内容翻译

**策略**: 保留原文 + 添加英文字段

**修改表结构示例**:
```sql
ALTER TABLE attractions
  ADD COLUMN name_en VARCHAR(255),
  ADD COLUMN description_en TEXT,
  ADD COLUMN tags_en JSON;
```

---

### 阶段 4: 动态内容处理 (3-4 周)

#### AI 聊天翻译

**挑战**: AI 生成内容的实时翻译

**方案**:
1. **轻量级方案**: 后端调用翻译 API
2. **完整方案**: 接入翻译服务（如 Google Translate API）

#### 热力图/图表翻译

**文件**: `frontend/src/components/3d/`, ECharts 配置

**内容**: 地图标签、图表轴标签、图例

---

## 关键文件清单

### 新增文件
```
frontend/src/i18n/config.ts
frontend/src/i18n/locales/zh/translation.json
frontend/src/i18n/locales/en/translation.json
frontend/src/components/LanguageSwitcher.tsx
```

### 需要修改的主要文件
```
frontend/src/App.tsx
frontend/src/stores/appStore.ts
frontend/src/pages/tourist/index.tsx
frontend/src/pages/tourist/*.tsx (所有子页面)
frontend/src/pages/enterprise/*.tsx
frontend/src/pages/government/*.tsx
frontend/src/components/**/*.tsx (所有组件)
backend/app/api/v1/*.py
```

---

## 技术挑战与解决方案

| 挑战 | 解决方案 |
|------|----------|
| 文化术语翻译 | 中文名称保留，提供音译+解释 |
| AI 回复翻译 | 调用翻译 API，缓存结果 |
| 性能优化 | 按需加载翻译文件 |
| 数据迁移 | 双语字段并存，逐步迁移 |

---

## 验收标准

### 功能验收
- [ ] 语言切换器在导航栏可见
- [ ] 切换后界面文本立即更新
- [ ] 语言偏好被持久化存储
- [ ] 所有页面支持双语显示

### 质量验收
- [ ] 翻译准确、专业（旅游领域）
- [ ] 中英文界面显示正常
- [ ] 没有遗漏的硬编码中文
- [ ] 性能影响最小化

---

## 时间线

| 阶段 | 任务 | 周期 |
|------|------|------|
| 1 | 基础设施搭建 | 1-2 周 |
| 2 | 前端 UI 翻译 | 2-3 周 |
| 3 | 后端 API 翻译 | 2 周 |
| 4 | 动态内容翻译 | 3-4 周 |
| 5 | 测试与优化 | 2 周 |

---

## 快速开始 (开发环境)

1. 安装依赖:
```bash
npm install i18next react-i18next i18next-browser-languagedetector
```

2. 创建配置和翻译文件

3. 在 App.tsx 中集成 i18next

4. 运行 `npm run dev` 测试

---

## 注意事项

1. **文化差异**: 山西特有词汇（平遥古城、乔家大院等）的翻译需要谨慎处理
2. **测试覆盖**: 双语功能需要充分测试
3. **性能监控**: 翻译加载不应明显影响应用启动速度
4. **可维护性**: 翻译结构要清晰，便于后续扩展
