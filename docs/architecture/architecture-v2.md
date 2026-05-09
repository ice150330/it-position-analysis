# 架构演进文档 V3.0

## 重构概述

本项目经历了从 **V1 (React单页)** → **V2 (React多页)** → **V3 (Vue 3 全栈重构)** 的完整技术演进。

本文档记录从 V2 到 V3 的重大架构变更。

---

## 前端重构

### 框架迁移: React → Vue 3

| 维度 | V2 (旧架构) | V3 (新架构) |
|------|------------|------------|
| **框架** | React 18 + Hooks | Vue 3.4 + Composition API + `<script setup>` |
| **语言** | JavaScript | TypeScript 5.9 (严格类型) |
| **构建** | Vite | Vite 5 (保持一致) |
| **UI库** | Ant Design 5.x | **移除** — 改为自定义 Tailwind 组件 |
| **CSS** | CSS Modules + Ant Design 主题 | Tailwind CSS 3.4 + SCSS + 玻璃拟态设计系统 |
| **状态** | React Hooks (useState/useEffect) | Pinia 2.1 ( Composition API 风格 Store ) |
| **路由** | react-router-dom | Vue Router 4 (hash 模式) |
| **图表** | echarts-for-react | vue-echarts |
| **图标** | Ant Design Icons | lucide-vue-next |

### 设计系统重构

**V2**: 浅色平面风格，Ant Design 组件为主，主色 `#2563eb`

**V3**: 玻璃拟态 (Glassmorphism) 设计语言：
- 5 级玻璃厚度 (`glass` / `glass-thick` / `glass-gaussian` / `glass-float` / `glass-strong`)
- 毛玻璃背景 + 微边框高光 + 悬浮弹性动效
- 闪烁星空背景营造科技感
- 8 套动态主题色（每页面独立主题）
- 深浅色模式一键切换，持久化到 localStorage

### 目录结构重构

**V2 — 类型式分层 (Type-Based)**
```
src/
├── components/        # 全局组件
│   ├── Layout/
│   ├── common/
│   ├── city/
│   ├── experience/
│   ├── tech/
│   └── mining/
├── pages/             # 页面
├── hooks/             # 自定义 Hooks
├── services/          # API
├── utils/
└── theme.ts
```

**V3 — 功能式分层 (Feature-Based)**
```
src/
├── app/               # 应用入口 (main.ts / App.vue / router / providers)
├── features/          # 按页面划分的功能模块
│   ├── overview/
│   ├── analytics/
│   ├── mining/
│   ├── explore/
│   ├── insights/
│   └── compare/
├── layouts/           # 布局组件
├── shared/            # 共享层
│   ├── api/           # Axios 客户端
│   ├── ui/            # 设计系统 (GlassCard / GlassButton / ChartCard)
│   ├── composables/   # 通用组合式函数
│   ├── types/
│   └── utils/
├── stores/            # Pinia Store
└── styles/            # 全局样式
```

优势：
- 功能内聚：每个 Feature 包含自己的页面、API、类型、组合式函数
- 共享层显式隔离：`shared/` 目录明确标注可复用代码
- 设计系统独立：`shared/ui/` 形成内部组件库

### 状态管理重构

**V2**: 分散的 React Hooks 状态
```typescript
const [theme, setTheme] = useState('light')
const [filters, setFilters] = useState({...})
const [overview, setOverview] = useState(null)
// ... 每个组件各自管理状态
```

**V3**: Pinia 集中式 Store
```typescript
// themeStore — 主题与深浅色模式
themeStore.currentTheme   // 8套主题切换
themeStore.colorMode      // light | dark
themeStore.toggleColorMode()

// appStore — 全局应用状态
appStore.isLoading        // 全局加载指示器
appStore.kpiData          // 跨页面共享的 KPI 数据

// filtersStore — 筛选条件
```

---

## 后端演进

### 架构升级

| 维度 | V2 (旧架构) | V3 (新架构) |
|------|------------|------------|
| **框架** | FastAPI (基本用法) | FastAPI 3.0 + 结构化工程 |
| **数据库** | 简单 sqlite3 连接 | `DatabaseManager` 线程安全单例 + 连接池 |
| **配置** | 硬编码 | Pydantic Settings (`core/config.py`) |
| **异常** | 无统一处理 | 异常层次结构 + 全局异常处理器 (`core/errors.py`) |
| **响应** | 直接返回 dict | 统一响应封装 (`common/response.py`) |
| **缓存** | 无 | 线程安全内存缓存 (`common/cache.py`) |
| **路由** | 分散在多个文件 | `api/v1/` 统一入口，向后兼容旧路由 |

### 核心模块新增

```
backend/app/
├── core/                # ← 新增：基础设施层
│   ├── config.py        # Pydantic Settings 配置管理
│   ├── database.py      # DatabaseManager 线程安全连接池
│   ├── errors.py        # 统一异常体系 + 全局处理器
│   └── dependencies.py  # 通用 FastAPI 依赖 (分页等)
│
├── common/              # ← 新增：通用工具层
│   ├── response.py      # 统一 API 响应格式
│   └── cache.py         # TTL 内存缓存
│
└── api/v1/              # ← 新增：统一路由入口
    ├── analysis.py      # 合并 v1/v2/v3 分析接口
    ├── data.py
    ├── filters.py
    └── mining.py        # 合并 v1/v2-adv/v3 挖掘接口
```

### 服务层扩展

| 服务 | V2 | V3 |
|------|-----|-----|
| `data_processor.py` | ✅ CSV清洗入库 | ✅ 保留 |
| `data_mining.py` | ✅ K-Means/回归/推荐 | ✅ 保留 + 优化 |
| `analytics_engine.py` | ❌ | ✅ **新增** v3 深度分析引擎 |
| `salary_predictor_v2.py` | ❌ | ✅ **新增** XGBoost/RandomForest 模型 |
| `feature_encoder.py` | ❌ | ✅ **新增** 统一特征工程 |
| `map_data.py` | ❌ | ✅ **新增** 城市热力图 |
| `skill_network.py` | ❌ | ✅ **新增** 技能共现网络 |
| `bert_matcher.py` | ❌ | ✅ **新增** BERT 语义匹配 |
| `trend_forecaster.py` | ❌ | ✅ **新增** Prophet 趋势预测 |

### API 版本演进

```
V1: /api/v1/analysis/*, /api/v1/mining/*          — 基础分析 + 数据挖掘
V2: /api/v2/*, /api/v2-adv/*                      — 扩展概览 + XGBoost + 地图
V3: /api/v3/analytics/*, /api/v3/*                — 深度分析 + BERT + Prophet
```

V3 后端保持向后兼容：旧版路由文件 (`routers/v1_*.py`, `v2_*.py`, `v3_*.py`) 仍然保留，但新统一入口通过 `api/v1/` 的 `analysis.py` 和 `mining.py` 集中管理。

---

## 关键设计决策

### 1. 为什么选择 Vue 3 替代 React？

- **Composition API** 与 React Hooks 理念相通，但逻辑复用更自然 (Composables vs 自定义 Hooks + 闭包陷阱)
- **单文件组件 (SFC)** 模板 + 脚本 + 样式天然内聚，更适合玻璃拟态这种重视觉设计的组件开发
- **Pinia** 比 Redux/Zustand 在 Vue 生态中更轻量、类型更友好
- **Vue Router 4** 的导航守卫与 Pinia 配合更紧密

### 2. 为什么自研设计系统替代 Ant Design？

- 玻璃拟态设计无法通过 Ant Design 的主题配置完全实现
- 自定义组件库体积更小，无未使用组件的打包开销
- 完全掌控动画曲线、层级系统和响应式行为

### 3. 为什么采用 Feature-Based 目录？

- 6 个页面功能相对独立，Feature 内聚减少跨目录引用
- 每个 Feature 可独立演进，未来易于拆分为微前端
- `shared/` 层明确隔离真正通用的代码，避免隐式依赖

### 4. 后端为什么增加 core/common 分层？

- 解决 V2 时代配置硬编码、异常处理不一致、响应格式混乱的问题
- `core/` 是框架级基础设施，不依赖业务代码
- `common/` 是业务级通用工具，可被 services 和 routers 共享
- 为后续可能的微服务拆分奠定边界

---

## 技术债务与未来规划

### 已解决的技术债务

- [x] React → Vue 3 框架迁移
- [x] 状态管理从分散 Hooks 集中到 Pinia
- [x] 后端异常处理统一化
- [x] API 响应格式统一化
- [x] 数据库连接线程安全问题
- [x] 前端主题系统重构 (CSS 变量驱动)

### 未来可能的演进方向

- **前端**: 考虑引入 Nuxt 3 实现 SSR，改善首屏加载和 SEO
- **后端**: SQLite → PostgreSQL，支持更高并发
- **AI 模型**: 当前 BERT 为可选降级到 TF-IDF，未来可接入本地 embedding 模型
- **部署**: Docker Compose / K8s 编排
- **测试**: 补充 E2E 测试 (Playwright) 和 API 集成测试

---

## 文档清单

- [x] `architecture.md` — 整体架构
- [x] `frontend.md` — 前端架构
- [x] `architecture-v2.md` — 架构演进 (本文档)
- [ ] `api.md` — API 详细设计 (待更新)
- [ ] `database.md` — 数据库设计 (待更新)
