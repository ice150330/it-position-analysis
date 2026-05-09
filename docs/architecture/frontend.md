# 前端架构设计文档

## 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| **Vue** | 3.4+ | 渐进式前端框架 |
| **TypeScript** | 5.9+ | 类型安全 |
| **Vite** | 5.x | 构建工具与开发服务器 |
| **Tailwind CSS** | 3.4+ | 原子化CSS框架 |
| **Pinia** | 2.1+ | 状态管理 |
| **Vue Router** | 4.x | 客户端路由 |
| **ECharts** | 5.5+ | 图表库 (via `vue-echarts`) |
| **Axios** | 1.7+ | HTTP 客户端 |
| **lucide-vue-next** | 0.46+ | 图标库 |

---

## 设计系统

### 玻璃拟态 UI (Glassmorphism)

全局采用玻璃拟态设计语言，核心视觉特征：

- **毛玻璃背景**: `backdrop-filter: blur(16~32px) saturate(1.6~1.9)`
- **半透明层级**: 5 种玻璃厚度变量 — `glass` / `glass-thick` / `glass-gaussian` / `glass-float` / `glass-strong`
- **微边框高光**: `inset 0 1px 0 rgba(255,255,255,0.9)` 营造玻璃边缘光泽
- **悬浮动效**: hover 时 `translateY(-3px)` + 阴影扩散，使用 `cubic-bezier(0.34, 1.56, 0.64, 1)` 弹性曲线
- **闪烁星空背景**: CSS 径向渐变动画营造科技感氛围

### 8 套主题色

每页面独立主题，通过路由 `meta.theme` 自动切换：

| 主题 | 主色 | 应用页面 |
|------|------|----------|
| **Indigo** | `#4F46E5` | 概览 (Overview) |
| **Teal** | `#0D9488` | 分析 (Analytics) |
| **Amber** | `#D97706` | 挖掘 (Mining) |
| **Violet** | `#7C3AED` | 探索 (Explore) |
| **Rose** | `#BE185D` | 洞察 (Insights) |
| **Cyan** | `#0891B2` | 对比 (Compare) |
| **Copper** | `#B45309` | (预留) |
| **Sage** | `#059669` | (预留) |

每个主题定义统一的设计令牌：`--t-primary` / `--t-light` / `--t-muted` / `--t-medium` / `--t-dark` / `--t-soft` / `--t-primary-rgb`。

### 深浅色模式

- **浅色模式**: 背景 `#E8ECF2`，卡片纯白玻璃，文字 `#0F172A`
- **深色模式**: 背景 `#0B1121`，卡片深色玻璃，文字 `#F1F5F9`
- 切换方式: `themeStore.toggleColorMode()`，持久化到 `localStorage`，同时监听 `prefers-color-scheme`
- CSS 切换: `[data-color-mode="dark"]` 覆盖所有玻璃和文字变量

---

## 页面布局

### 整体结构

```
┌─────────────────────────────────────────────────────────┐
│  Header (玻璃胶囊 · 居中 · 动态标题 + 主题切换)            │  ← fixed top-5
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │                                                  │   │
│  │              Main Content Area                   │   │
│  │              (RouterView + PageTransition)       │   │
│  │                                                  │   │
│  │    ┌────────────┐  ┌────────────┐               │   │
│  │    │  ChartCard │  │  ChartCard │               │   │
│  │    └────────────┘  └────────────┘               │   │
│  │                                                  │   │
│  └──────────────────────────────────────────────────┘   │
│                                                         │
├─────────────────────────────────────────────────────────┤
│  DockNav (底部玻璃Dock · 6个导航项 · 动态主题色指示条)     │  ← fixed bottom-6
└─────────────────────────────────────────────────────────┘
```

### 布局组件

| 组件 | 路径 | 说明 |
|------|------|------|
| **Header** | `layouts/Header.vue` | 顶部玻璃胶囊，显示当前页面标题/副标题，含 Sun/Moon 深浅切换按钮 |
| **DockNav** | `layouts/DockNav.vue` | 底部居中 Dock 导航，6 个页面入口，悬停显示主题色指示条 |

---

## 目录结构 (Feature-Based)

```
frontend/
├── src/
│   ├── app/                     # 应用层 (入口、路由、全局Provider)
│   │   ├── App.vue              # 根组件 (starfield背景 + Header + RouterView + DockNav)
│   │   ├── main.ts              # 应用启动 (createApp → Pinia → Router → ECharts注册)
│   │   ├── router/
│   │   │   └── index.ts         # Vue Router 配置 (hash模式 + 路由守卫自动切换主题)
│   │   └── providers/
│   │       └── EchartsProvider.ts  # 全局 ECharts 注册与主题适配
│   │
│   ├── features/                # 功能模块 (按页面划分)
│   │   ├── overview/            # 概览页
│   │   │   ├── pages/OverviewPage.vue
│   │   │   ├── composables/useOverview.ts
│   │   │   ├── api.ts
│   │   │   └── types.ts
│   │   ├── analytics/           # 分析页
│   │   │   └── pages/AnalyticsPage.vue
│   │   ├── mining/              # 数据挖掘页
│   │   │   └── pages/MiningPage.vue
│   │   ├── explore/             # 探索页
│   │   │   └── pages/ExplorePage.vue
│   │   ├── insights/            # 洞察页
│   │   │   └── pages/InsightsPage.vue
│   │   └── compare/             # 对比页
│   │       └── pages/ComparePage.vue
│   │
│   ├── layouts/                 # 布局组件
│   │   ├── Header.vue
│   │   └── DockNav.vue
│   │
│   ├── shared/                  # 共享层 (跨Feature复用)
│   │   ├── api/                 # API客户端
│   │   │   ├── client.ts        # Axios封装 (apiClient / apiV1 / apiV2 / apiV2Adv / apiV3)
│   │   │   └── index.ts
│   │   ├── ui/                  # 设计系统组件
│   │   │   ├── glass/
│   │   │   │   ├── GlassCard.vue    # 玻璃卡片 (variant: default/strong/thick/float/kpi)
│   │   │   │   └── GlassButton.vue  # 玻璃按钮 (variant: primary/secondary/ghost)
│   │   │   ├── chart/
│   │   │   │   └── ChartCard.vue    # 图表容器卡片
│   │   │   └── tab/
│   │   │       └── TabBar.vue
│   │   ├── composables/         # 共享组合式函数
│   │   │   ├── useAutoScale.ts
│   │   │   └── useEchartsTheme.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   └── utils/
│   │
│   ├── stores/                  # Pinia 状态管理
│   │   ├── theme.ts             # 主题Store (currentTheme / colorMode / toggleColorMode)
│   │   ├── app.ts               # 应用Store (isLoading / kpiData)
│   │   └── filters.ts           # 筛选器Store
│   │
│   ├── styles/                  # 全局样式
│   │   ├── theme.css            # CSS变量主题定义 (8主题 + 深色模式)
│   │   ├── global.scss          # Tailwind指令 + 玻璃组件类 + 动画 + 滚动条
│   │   └── card-theme.css       # 卡片主题渐变
│   │
│   └── assets/                  # 静态资源
│
├── index.html
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.js
└── postcss.config.js
```

---

## 组件体系 (shared/ui)

### GlassCard

```vue
<GlassCard variant="thick" :hover-effect="true">
  <!-- 内容 -->
</GlassCard>
```

- `variant`: `default` | `strong` | `thick` | `float` | `kpi`
- `hoverEffect`: 悬浮时上移 + 阴影扩散

### GlassButton

```vue
<GlassButton variant="primary" size="md">提交</GlassButton>
```

- `variant`: `primary` (高斯模糊白字) | `secondary` | `ghost`
- `size`: `sm` | `md` | `lg`

### ChartCard

封装 ECharts 实例的玻璃容器，自动响应主题变化和尺寸变化。

---

## 状态管理

### themeStore (`stores/theme.ts`)

```typescript
const themeStore = useThemeStore()
// state
 themeStore.currentTheme   // 'indigo' | 'teal' | 'amber' | ...
 themeStore.colorMode      // 'light' | 'dark'
// actions
 themeStore.setTheme('teal')      // 设置主题色
 themeStore.toggleColorMode()     // 切换深浅色模式
```

路由守卫自动根据 `route.meta.theme` 调用 `setTheme()`。

### appStore (`stores/app.ts`)

```typescript
const appStore = useAppStore()
// state
 appStore.isLoading        // 全局加载状态
 appStore.kpiData          // { totalJobs, avgSalary, cityCount }
// actions
 appStore.setLoading(true)
 appStore.setKpi({ totalJobs: 1000 })
```

---

## API 层

### 统一 Axios 客户端 (`shared/api/client.ts`)

```typescript
import { apiClient, apiV1, apiV2, apiV2Adv, apiV3 } from '@/shared/api/client'

// 通用客户端 (baseURL = '')
apiClient.get<T>('/api/v1/analysis/overview')

// 版本化客户端
apiV1.get('/analysis/overview')        // baseURL = /api/v1
apiV2.get('/overview')                  // baseURL = /api/v2
apiV2Adv.post('/predict/salary-v2', data)  // baseURL = /api/v2-adv
apiV3.get('/analytics/cities')          // baseURL = /api/v3
```

特性：
- 统一错误处理：网络错误 / 服务端错误 / 超时 均转换为 `ApiError` 对象
- 请求/响应拦截器（预留认证 Token 注入位）
- `createCancelToken()` 支持请求取消 (AbortController)
- 超时: 30s

---

## 依赖列表

```json
{
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.3.0",
    "pinia": "^2.1.0",
    "axios": "^1.7.0",
    "echarts": "^5.5.0",
    "vue-echarts": "^6.7.0",
    "lucide-vue-next": "^0.460.0"
  },
  "devDependencies": {
    "typescript": "~5.9.0",
    "vite": "^5.0.0",
    "@vitejs/plugin-vue": "^5.2.4",
    "vue-tsc": "^2.0.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "sass": "^1.77.0",
    "vitest": "^4.1.5",
    "@vue/test-utils": "^2.4.10",
    "jsdom": "^29.1.1",
    "eslint": "^10.3.0",
    "eslint-plugin-vue": "^10.9.1",
    "eslint-config-prettier": "^10.1.8",
    "prettier": "^3.8.3"
  }
}
```
