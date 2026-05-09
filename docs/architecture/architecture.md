# IT岗位招聘数据分析平台 - 架构设计文档

## 项目概述

基于 **Python FastAPI + Vue 3** 的全栈数据可视化分析平台，展示IT岗位招聘数据的薪资分布、地域对比、技术趋势和数据挖掘洞察。

---

## 技术架构

### 后端

| 层级 | 技术/模块 | 说明 |
|------|-----------|------|
| **框架** | FastAPI 3.0 | Python 异步 Web 框架，自动生成 Swagger/OpenAPI 文档 |
| **数据库** | SQLite + 自定义连接池 | 轻量级，线程安全的 `DatabaseManager` 单例管理连接 |
| **数据处理** | Pandas, NumPy | DataFrame 级数据清洗与分析 |
| **机器学习** | scikit-learn, XGBoost (可选), Prophet | 聚类、回归、趋势预测 |
| **NLP** | BERT (sentence-transformers 备选) | 语义匹配、职位推荐 |
| **配置** | Pydantic Settings | 环境变量驱动的配置管理 |

### 前端

| 层级 | 技术/模块 | 说明 |
|------|-----------|------|
| **框架** | Vue 3.4 + TypeScript 5.9 | Composition API + `<script setup>` |
| **样式** | Tailwind CSS 3.4 + SCSS | 原子化 CSS + 玻璃拟态设计系统 |
| **状态** | Pinia 2.1 | 主题、应用、筛选器三个 Store |
| **路由** | Vue Router 4 | Hash 模式，6 个页面，路由守卫自动切换主题 |
| **图表** | ECharts 5.5 + vue-echarts | 响应式图表，自动适配深浅主题 |
| **图标** | lucide-vue-next | 统一图标体系 |

### 部署

- **开发模式**: Vite dev server (前端) + Uvicorn reload (后端)
- **生产模式**: 前端 `vite build` → `frontend/dist/`，由 FastAPI 静态文件服务托管
- **启动脚本**: `scripts/start_all.py` 一键启动前后端

---

## 后端目录结构

```
backend/
├── app/
│   ├── main.py                  # FastAPI 入口，注册路由/中间件/异常处理
│   ├── schemas.py               # Pydantic 请求/响应模型
│   │
│   ├── core/                    # 核心基础设施模块
│   │   ├── config.py            # Pydantic Settings (环境变量配置)
│   │   ├── database.py          # DatabaseManager 单例 (SQLite + 线程本地连接)
│   │   ├── errors.py            # 统一异常层次结构 + 全局异常处理器
│   │   ├── dependencies.py      # FastAPI 通用依赖 (分页参数 PaginationDep)
│   │   └── __init__.py
│   │
│   ├── common/                  # 通用工具模块
│   │   ├── response.py          # 统一 API 响应封装 (success_response / paginated_response)
│   │   ├── cache.py             # 线程安全内存缓存 (SimpleCache with TTL)
│   │   └── __init__.py
│   │
│   ├── api/v1/                  # 统一 API 路由入口
│   │   ├── __init__.py          # 导出 analysis / data / filters / mining
│   │   ├── analysis.py          # 分析接口 (/api/v1/analysis/*, /api/v2/*, /api/v3/analytics/*)
│   │   ├── data.py              # 数据查询接口 (/api/v1/data/*)
│   │   ├── filters.py           # 筛选器选项接口 (/api/v1/filters/*)
│   │   └── mining.py            # 数据挖掘与高级功能 (/api/v1/mining/*, /api/v2-adv/*, /api/v3/*)
│   │
│   ├── routers/                 # 旧版路由 (向后兼容)
│   │   ├── v1_analysis.py
│   │   ├── v1_data.py
│   │   ├── v1_mining.py
│   │   ├── v2_core.py
│   │   ├── v2_advanced.py
│   │   ├── v3_analytics.py
│   │   └── v3_advanced.py
│   │
│   ├── services/                # 业务服务层
│   │   ├── analytics_engine.py     # AnalyticsEngine v3 - 城市/薪资/经验/技术栈多维度分析
│   │   ├── data_mining.py          # DataMiningService - K-Means聚类/薪资预测/职位推荐/异常检测
│   │   ├── salary_predictor_v2.py  # SalaryPredictorV2 - XGBoost/RandomForest 薪资预测模型
│   │   ├── feature_encoder.py      # FeatureEncoder - 统一特征工程 (经验/学历/城市/技术栈编码)
│   │   ├── map_data.py             # MapDataService - 城市热力图/附近城市查询
│   │   ├── skill_network.py        # SkillNetworkService - 技能共现网络/学习路径推荐
│   │   ├── bert_matcher.py         # BERTMatcher - 语义职位匹配/简历推荐
│   │   ├── trend_forecaster.py     # TrendForecaster - Prophet 技术趋势预测
│   │   └── data_processor.py       # DataProcessor - 原始数据清洗与入库
│   │
│   └── training/                # 模型训练脚本
│       ├── train_xgboost.py
│       └── train_prophet.py
│
├── models/
│   └── salary_predictor_v2.pkl  # 训练好的 XGBoost 模型文件
│
├── database/                    # SQLite 数据库文件
└── requirements.txt
```

---

## 核心模块详解

### 1. core/config — 配置管理

```python
class Settings(BaseSettings):
    app_name: str = "IT岗位招聘数据分析平台"
    app_version: str = "3.1.0"
    database_url: str = "sqlite:///data/jobs.db"
    cache_ttl_seconds: int = 300
    # ... 自动从 .env 文件加载
```

### 2. core/database — 数据库连接管理

```python
class DatabaseManager:
    # 线程安全单例模式
    # 线程本地连接缓存 (threading.local)
    # 上下文管理器自动 commit/rollback
    def execute(query, params) -> list[sqlite3.Row]
    def execute_one(query, params) -> sqlite3.Row | None
```

### 3. core/errors — 统一异常体系

| 异常类 | HTTP状态码 | 用途 |
|--------|-----------|------|
| `AppException` | 500 | 基础应用异常 |
| `NotFoundException` | 404 | 资源未找到 |
| `ValidationException` | 400 | 请求参数无效 |
| `DatabaseException` | 500 | 数据库操作失败 |
| `ServiceUnavailableException` | 503 | 外部服务/模型不可用 |

全局异常处理器将任意异常转换为统一 JSON 格式：`{ code, message, details }`。

### 4. core/dependencies — 通用依赖

```python
class CommonQueryParams:
    page: int = 1
    page_size: int = 20
    sort_by: str | None = None
    sort_order: str = "desc"  # asc | desc
```

### 5. common/response — 统一响应格式

```python
def success_response(data, message="success") -> dict
def error_response(message, code=500, details=None) -> dict
def paginated_response(items, total, page, page_size) -> dict
```

### 6. common/cache — 内存缓存

```python
class SimpleCache:
    def get(key) -> Any | None   # 自动过期检查
    def set(key, value, ttl=300) # TTL 秒
    def delete(key)
    def clear()
```

---

## 服务层

### AnalyticsEngine (`services/analytics_engine.py`)

v3 深度数据分析引擎，提供：
- `get_overview()` — 综合数据概览
- `get_city_analytics(limit)` — 城市多维度分析
- `get_salary_analytics()` — 薪资深度分析 (分布/分位/箱线)
- `get_experience_analytics()` — 经验与薪资关系
- `get_tech_analytics(limit)` — 技术栈热度与薪资矩阵
- `get_correlation_matrix()` — 特征相关性矩阵

内部使用 Pandas DataFrame 处理，5 分钟缓存。

### DataMiningService (`services/data_mining.py`)

数据挖掘算法服务：
- `perform_clustering(n_clusters)` — K-Means 聚类，自动分类职位
- `predict_salary(...)` — 线性回归薪资预测
- `recommend_jobs(query, top_k)` — TF-IDF + 余弦相似度职位推荐
- `detect_anomalies(threshold)` — IQR 箱线法异常检测
- `generate_insights()` — 自动数据洞察生成

### SalaryPredictorV2 (`services/salary_predictor_v2.py`)

v2.0 XGBoost 集成学习薪资预测（XGBoost 不可用时自动降级 RandomForest）：
- `predict(experience, education, city, tech_stack)` — 预测薪资区间 + 置信度
- `train(force_retrain)` — 模型训练/重新训练
- `get_feature_importance()` — 特征重要性分析

### FeatureEncoder (`services/feature_encoder.py`)

统一特征工程工具类：
- `encode_experience(exp)` — 经验年限 → 0~4
- `encode_education(edu)` — 学历 → 1~4
- `get_city_tier(city)` — 城市 → 1~3 线
- `extract_tech_features(text)` — 技术栈 one-hot
- `extract_tech_keywords(text)` — 关键词提取

### 其他服务

| 服务 | 说明 |
|------|------|
| `MapDataService` | 城市地理坐标热力图、城市详情、附近城市查询 |
| `SkillNetworkService` | 技能共现网络分析、热门组合、学习路径推荐 |
| `BERTMatcher` | BERT 语义匹配职位、简历智能推荐、候选人匹配 |
| `TrendForecaster` | Prophet 模型技术趋势预测、多技能对比 |

---

## API 路由

### 统一前缀结构

```
/api/v1/          # v1.0 基础分析
/api/v2/          # v2.0 核心概览
/api/v2-adv/      # v2.0 高级功能 (XGBoost/地图/技能网络)
/api/v3/          # v3.0 智能功能 (BERT/Prophet/职业路径)
```

### 主要端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/v1/analysis/overview` | GET | 统计概览 |
| `/api/v1/analysis/city-salary` | GET | 城市薪资排名 |
| `/api/v1/analysis/exp-salary` | GET | 经验薪资曲线 |
| `/api/v1/analysis/tech-trends` | GET | 技术趋势 |
| `/api/v1/mining/cluster` | GET | K-Means 聚类 |
| `/api/v1/mining/predict` | POST | 薪资预测 |
| `/api/v1/mining/recommend` | POST | 职位推荐 |
| `/api/v1/mining/anomalies` | GET | 异常检测 |
| `/api/v2-adv/predict/salary-v2` | POST | XGBoost 薪资预测 |
| `/api/v2-adv/map/heatmap` | GET | 城市热力图 |
| `/api/v2-adv/skills/network` | GET | 技能关联网络 |
| `/api/v3/match/jobs` | POST | BERT 语义匹配 |
| `/api/v3/trends/forecast` | GET | 技术趋势预测 |
| `/api/v3/recommend/career-path` | GET | 职业发展路径推荐 |

---

## 前端目录结构 (Feature-Based)

```
frontend/
├── src/
│   ├── app/                     # 应用入口层
│   │   ├── App.vue
│   │   ├── main.ts
│   │   ├── router/index.ts
│   │   └── providers/EchartsProvider.ts
│   │
│   ├── features/                # 按页面划分的功能模块
│   │   ├── overview/
│   │   ├── analytics/
│   │   ├── mining/
│   │   ├── explore/
│   │   ├── insights/
│   │   └── compare/
│   │
│   ├── layouts/                 # 布局组件
│   │   ├── Header.vue
│   │   └── DockNav.vue
│   │
│   ├── shared/                  # 共享层
│   │   ├── api/client.ts        # Axios 封装 (apiV1 / apiV2 / apiV3)
│   │   ├── ui/                  # 设计系统 (GlassCard / GlassButton / ChartCard)
│   │   ├── composables/
│   │   ├── types/
│   │   └── utils/
│   │
│   ├── stores/                  # Pinia Store
│   │   ├── theme.ts             # 主题与深浅色模式
│   │   ├── app.ts               # 全局加载与 KPI
│   │   └── filters.ts           # 筛选条件
│   │
│   └── styles/                  # 全局样式
│       ├── theme.css            # 8套主题色 + 深色模式变量
│       ├── global.scss          # Tailwind + 玻璃组件 + 动画
│       └── card-theme.css
```

---

## 启动方式

### 开发模式

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端 (新终端)
cd frontend
npm install
npm run dev
```

### 生产模式

```bash
python scripts/start_all.py
# 自动构建前端 + 启动后端，访问 http://localhost:8000
```
