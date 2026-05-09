# IT岗位招聘数据分析平台

<p align="center">
  <img src="https://img.shields.io/badge/Vue-3.4-4FC08D?logo=vue.js&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-3.4-06B6D4?logo=tailwindcss&logoColor=white" />
  <img src="https://img.shields.io/badge/ECharts-5-EE6666?logo=apache-echarts&logoColor=white" />
  <img src="https://img.shields.io/badge/TypeScript-5.9-3178C6?logo=typescript&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" />
</p>

<p align="center">
  <b>基于数据可视化的IT招聘市场分析平台</b>
</p>

---

## 📋 项目简介

本项目是一个**IT岗位招聘数据分析全栈平台**，基于拉勾网招聘数据（25,591条），通过数据清洗、分析和可视化展示，帮助用户了解：

- 🏙️ **各城市薪资水平对比**
- 📈 **不同经验年限的薪资增长曲线**
- 🔥 **热门技术栈需求与薪资分析**
- 📊 **IT招聘市场整体趋势**

---

## ✨ 功能特性

### 数据展示
- ✅ **市场概览** - 总职位数、平均薪资、入驻公司数、热门城市等 KPI
- ✅ **城市薪资排行** - Top城市平均薪资对比（横向柱状图）
- ✅ **经验薪资曲线** - 从应届到 10 年+ 的薪资增长趋势（面积图）
- ✅ **技术热度** - 热门技术栈需求量与平均薪资分析
- ✅ **薪资分布** - 直方图展示全市场薪资分布

### 数据挖掘
- 🤖 **K-Means 聚类分析** - 职位类型自动分类
- 📊 **XGBoost 薪资预测** - R² > 0.8 的预测模型
- 🔍 **异常检测** - 基于 IQR 识别异常薪资数据
- 💡 **智能推荐** - 基于 TF-IDF + 余弦相似度的职位推荐

### 高级可视化
- 🗺️ **中国地图热力图** - 全国薪资分布可视化
- 🕸️ **技能关联网络** - NetworkX 力导向图展示技能共现关系

### AI 智能功能（可选）
- 🧠 **BERT 语义匹配** - 智能职位推荐（未安装时降级为 TF-IDF）
- 📈 **Prophet 趋势预测** - 技术需求趋势预测（未安装时降级为线性回归）
- 💰 **薪资谈判建议** - 基于市场数据的薪资建议
- 🎯 **职业路径规划** - 个性化职业发展建议

### 设计亮点
- 🎨 **浅色玻璃拟态 UI** - 多层次玻璃质感（`.glass-thick` / `.glass-float` / `.header-glass`）
- 🌌 **主题色星空背景** - 柔和的 twinkling starfield 与主题色联动
- 🪟 **悬浮胶囊 Header** - 顶部居中悬浮 1400px 大胶囊，内容从下方滚动经过
- 🎭 **8 套主题色** - indigo / teal / amber / violet / rose / cyan / copper / sage，每个页面独立配色
- 🌓 **深色 / 浅色双模式** - 通过 Header 按钮切换，跟随系统并持久化到 localStorage
- ⚡ **动态 ECharts 主题** - 图表色板从 CSS 变量实时生成，主题/暗色切换无需重载

---

## 🛠️ 技术栈

### 前端
| 技术 | 版本 | 说明 |
|------|------|------|
| Vue | 3.4 | 前端框架（Composition API） |
| TypeScript | 5.9 | 严格模式 + `noUnusedLocals` |
| Vite | 5 | 构建工具 |
| Tailwind CSS | 3.4 | 原子化样式 |
| Pinia | 2.1 | 状态管理 |
| Vue Router | 4.3 | 路由（hash 模式 + 路由级主题切换） |
| ECharts | 5.5 | 数据可视化 |
| vue-echarts | 6.7 | Vue ECharts 封装 |
| lucide-vue-next | 0.460 | 图标库 |
| Axios | 1.7 | HTTP 客户端 |

### 后端
| 技术 | 版本 | 说明 |
|------|------|------|
| FastAPI | 0.109 | Web 框架 |
| Python | 3.12 | 编程语言 |
| SQLite | 3.x | 数据库（线程缓存） |
| Pandas | 2.1 | 数据处理 |
| Pydantic | 2.5 | 数据校验 |
| scikit-learn | 1.3 | K-Means / TF-IDF |
| XGBoost | 2.0 | 薪资预测模型 |
| NetworkX | 3.2 | 技能关联图 |
| Uvicorn | 0.27 | ASGI 服务器 |

---

## 📦 安装部署

### 环境要求
- Python 3.10+
- Node.js 18+
- npm

### 方式一：跨平台一键启动（推荐开发使用）

```bash
git clone https://gitee.com/w150330/it-position-analysis.git
cd it-position-analysis

# 同时启动后端（生产模式）和前端 dev server
python scripts/start_all.py
```

- 后端：http://localhost:8000
- 前端：http://localhost:5173（dev server，支持热更新，自动代理 /api 到后端）

### 方式二：生产部署（Linux/macOS）

```bash
# Linux/macOS 一键启动脚本
./scripts/start.sh
```

访问 http://localhost:8000 即可（后端直接托管 `frontend/dist/`）

### 方式三：手动启动

```bash
# 1. 安装后端依赖
cd backend
pip install -r requirements.txt
cd ..

# 2. 初始化数据库（首次运行，需要 data/招聘信息1.csv）
python scripts/init_db.py

# 3.（可选）训练 ML 模型
python scripts/train_models.py

# 4. 安装前端依赖并构建
cd frontend
npm install
npm run build       # 生产构建（输出到 frontend/dist/）
# 或者 npm run dev  # 开发模式
cd ..

# 5. 启动后端
python scripts/run.py --reload     # 开发模式（热重载）
# 或者 python scripts/run.py --no-reload  # 生产模式
```

### 可选：启用 AI 智能功能

`backend/requirements.txt` 中默认注释了体积较大的 AI 依赖。如需启用 BERT 与 Prophet：

```bash
pip install sentence-transformers==2.2.2 prophet==1.1.5
```

未安装时代码会自动降级为 TF-IDF 与线性回归实现，功能不会中断。

---

## 📊 数据说明

### 数据来源
- **来源**: 拉勾网招聘平台
- **数量**: 25,591 条有效记录
- **字段**: 职位名称、公司名称、城市、经验要求、学历、薪资范围、福利、发布日期

### 数据清洗
- ✅ 薪资解析："12k-15k" → 最小值、最大值、平均值
- ✅ 经验标准化：统一为「应届/1-3年/3-5年/5-10年/10年+」
- ✅ 技术关键词提取：17 个主流技术（Python/Java/大数据 等）
- ✅ 城市分级：CITY_TIER 一线 / 新一线 / 二线 / 三线

> **特征编码**统一收口于 `backend/app/services/feature_encoder.py`（`EXP_MAP`、`EDU_MAP`、`CITY_TIER`、`TECH_KEYWORDS`），数据挖掘、模型训练、预测服务共用同一份编码逻辑。

---

## 🔌 API 接口

后端 7 个 router 模块挂载在版本化前缀下，由 `backend/app/main.py` 统一注册。

### v1 — 基础接口

| 接口 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/analysis/overview` | 统计概览 |
| GET | `/api/v1/analysis/city-salary` | 城市薪资排行 |
| GET | `/api/v1/analysis/exp-salary` | 经验薪资分析 |
| GET | `/api/v1/analysis/tech-trends` | 技术趋势分析 |
| GET | `/api/v1/analysis/salary-distribution` | 薪资分布直方图 |
| GET | `/api/v1/data/filters` | 筛选器选项 |
| GET | `/api/v1/data/jobs` | 职位列表（分页+筛选） |

### v1 — 数据挖掘

| 接口 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/mining/cluster` | K-Means 聚类分析 |
| POST | `/api/v1/mining/predict` | 薪资预测 |
| GET | `/api/v1/mining/model-info` | 模型信息 |
| POST | `/api/v1/mining/recommend` | 职位推荐 |
| POST | `/api/v1/mining/anomalies` | 异常检测 |
| GET | `/api/v1/mining/insights` | 数据洞察 |

### v2 — 扩展功能

| 接口 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v2/overview` | 统计概览 v2 |
| GET | `/api/v2/companies` | 公司列表 |
| GET | `/api/v2/skills` | 技能列表 |
| POST | `/api/v2/jobs/filter` | 职位筛选 |
| GET | `/api/v2-adv/map/heatmap` | 中国地图热力图 |
| POST | `/api/v2-adv/predict/salary-v2` | XGBoost 薪资预测 |
| GET | `/api/v2-adv/skills/network` | 技能关联网络 |

### v3 — 智能功能

| 接口 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v3/match/jobs` | BERT 语义匹配 |
| POST | `/api/v3/recommend/for-resume` | 简历职位推荐 |
| GET | `/api/v3/trends/forecast` | Prophet 趋势预测 |
| GET | `/api/v3/trends/insights` | 技术趋势洞察 |
| GET | `/api/v3/recommend/salary-negotiation` | 薪资谈判建议 |
| GET | `/api/v3/recommend/career-path` | 职业路径推荐 |
| GET | `/api/v3/analytics/...` | 城市分析、趋势对比等 |

📖 **完整 API 文档**: http://localhost:8000/docs（Swagger UI，由 FastAPI 自动生成）

---

## 📁 项目结构

```
it-position-analysis/
├── backend/                    # 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 入口（挂载 7 个 router + 静态托管）
│   │   ├── database.py         # SQLite 连接缓存 + 表初始化
│   │   ├── schemas.py          # Pydantic 数据模型
│   │   ├── routers/            # API 路由
│   │   │   ├── v1_analysis.py  v1_data.py  v1_mining.py
│   │   │   ├── v2_core.py      v2_advanced.py
│   │   │   └── v3_advanced.py  v3_analytics.py
│   │   ├── services/           # 业务逻辑
│   │   │   ├── data_processor.py     # CSV 导入与清洗
│   │   │   ├── feature_encoder.py    # 特征编码（单一可信源）
│   │   │   ├── data_mining.py        # K-Means / TF-IDF / IQR
│   │   │   ├── salary_predictor_v2.py # XGBoost 包装
│   │   │   ├── skill_network.py      # 技能共现图
│   │   │   ├── map_data.py           # 地图数据
│   │   │   ├── analytics_engine.py   # 高级聚合
│   │   │   ├── trend_forecaster.py   # Prophet（含降级）
│   │   │   └── bert_matcher.py       # BERT（含降级）
│   │   └── training/           # 模型训练
│   │       ├── train_xgboost.py
│   │       └── train_prophet.py
│   ├── database/               # SQLite 数据库（gitignored）
│   ├── models/                 # 训练好的 .pkl 模型
│   └── requirements.txt
│
├── frontend/                   # 前端 (Vue 3 + Tailwind)
│   ├── src/
│   │   ├── app/                # 应用入口
│   │   │   ├── main.ts         # Vue 入口
│   │   │   ├── App.vue         # 根组件（Header / DockNav / RouterView）
│   │   │   └── router/         # 6 路由 + 路由级主题切换
│   │   ├── features/           # Feature-Based 页面模块
│   │   │   ├── overview/       # 市场概览
│   │   │   ├── analytics/      # 多维分析
│   │   │   ├── mining/         # 数据挖掘
│   │   │   ├── explore/        # 数据探索
│   │   │   ├── insights/       # 智能洞察
│   │   │   └── compare/        # 多维对比
│   │   ├── shared/             # 共享资源
│   │   │   ├── ui/             # GlassCard / ChartCard / DockNav / GlassButton
│   │   │   ├── api/            # axios API 封装
│   │   │   ├── composables/    # useEchartsTheme / useAutoScale
│   │   │   ├── types/          # TypeScript 类型
│   │   │   └── utils/          # 工具函数
│   │   ├── layouts/            # Header.vue / DockNav.vue
│   │   ├── stores/             # Pinia (theme, filters)
│   │   ├── assets/             # 静态资源
│   │   └── styles/             # theme.css / global.scss / card-theme.css
│   ├── tailwind.config.ts
│   ├── vite.config.ts          # /api 代理到 :8000，echarts 单独打包
│   └── package.json
│
├── data/                       # 原始 CSV 数据
├── docs/                       # 开发文档
│   ├── architecture/           # 架构设计 / 数据库设计 / 前端设计
│   ├── api/                    # API 文档
│   ├── plans/                  # 开发计划 / 设计灵感
│   └── reports/                # 测试报告
├── scripts/                    # 脚本工具
│   ├── init_db.py              # 数据库初始化
│   ├── train_models.py         # 模型训练
│   ├── run.py                  # 后端启动器（--reload / --no-reload）
│   ├── start.sh                # Linux/macOS 一键启动
│   ├── start_all.py            # 跨平台前后端并行启动
│   └── test_runner.py          # 接口测试
├── CLAUDE.md                   # Claude Code 工作指南
└── README.md
```

---

## 🌐 路由与主题映射

每个前端页面绑定一套独立主题色，路由切换时自动应用：

| 路由 | 视图 | 主题色 | 内容 |
|------|------|--------|------|
| `/` | OverviewView | indigo 靛蓝 | 市场概览 KPI + 城市/技术 TOP |
| `/analytics` | AnalyticsView | teal 蓝绿 | 多维分析（城市/薪资/经验/技术） |
| `/mining` | MiningView | amber 琥珀 | AI 薪资预测 / 聚类 / 异常检测 |
| `/explore` | ExploreView | violet 紫罗兰 | 公司画像 / 福利 / 远程趋势 |
| `/insights` | InsightsView | rose 玫红 | 技术预测 / 职业路径 / 智能匹配 |
| `/compare` | CompareView | cyan 青色 | 城市/技术/公司多维对比 |

---

## 📈 分析结果示例

### 城市薪资 Top5
| 排名 | 城市 | 平均薪资 | 职位数 |
|------|------|---------|--------|
| 1 | 福州 | ¥23,706 | 150 |
| 2 | 北京 | ¥23,366 | 5,705 |
| 3 | 大连 | ¥22,500 | 29 |
| 4 | 深圳 | ¥18,750 | 4,947 |
| 5 | 厦门 | ¥18,000 | 49 |

### 经验薪资曲线
| 经验 | 平均薪资 | 职位数 |
|------|---------|--------|
| 应届 | ¥9,642 | 9,676 |
| 1-3年 | ¥16,007 | 4,093 |
| 3-5年 | ¥21,233 | 8,172 |
| 5-10年 | ¥27,103 | 2,950 |
| 10年+ | ¥28,642 | 477 |

### 热门技术栈
| 技术 | 需求量 | 平均薪资 |
|------|--------|---------|
| Python | 4,507 次 | ¥14,873 |
| Java | 4,474 次 | ¥20,160 |
| 大数据 | 1,934 次 | ¥21,914 |
| 测试 | 1,824 次 | ¥17,216 |
| 自动化测试 | 646 次 | ¥21,958 |

---

## 📝 开发文档

- [架构设计](docs/architecture/architecture.md)
- [架构设计 v2](docs/architecture/architecture-v2.md)
- [数据库设计](docs/architecture/database.md)
- [前端设计](docs/architecture/frontend.md)
- [API 设计](docs/api/api.md)
- [设计灵感](docs/plans/frontend-inspiration.md)
- [Phase 2 开发计划](docs/plans/phase2-development.md)
- [Claude Code 工作指南](CLAUDE.md)

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

代码约定：
- 前端 `tsconfig.app.json` 启用 `noUnusedLocals` 与 `noUnusedParameters`，未使用的 import / 变量会构建失败
- 单个 `.vue` 文件保持在 300 行以内
- 颜色统一通过 CSS 变量或 `theme-*` Tailwind 类，禁止硬编码 hex
- 图表色板必须使用 `useEchartsTheme()` 提供的 `theme.value.color[i]`
- 图标统一使用 `lucide-vue-next`

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- [Vue.js](https://vuejs.org/) - 前端框架
- [Tailwind CSS](https://tailwindcss.com/) - 原子化 CSS
- [ECharts](https://echarts.apache.org/) - 数据可视化库
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [lucide](https://lucide.dev/) - 图标库
- [DataV](https://github.com/DataV-Team/DataV) - 大屏设计灵感

---

<p align="center">
  Made with ❤️ by Kimi Claw
</p>
