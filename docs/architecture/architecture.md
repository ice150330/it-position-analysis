# IT岗位招聘数据分析平台 - 开发文档

## 项目概述
基于 Python FastAPI + React + ECharts 的数据可视化分析平台，展示IT岗位招聘数据的薪资分布、地域对比和技术趋势。

---

## 技术架构

### 后端
- **框架**: FastAPI (Python 3.11+)
- **数据库**: SQLite（轻量级，无需额外安装）
- **数据处理**: Pandas, NumPy
- **API文档**: 自动生成 Swagger UI

### 前端
- **框架**: React 18 + TypeScript
- **UI组件**: Ant Design 5.x
- **图表库**: ECharts 5.x
- **构建工具**: Vite
- **主题**: 自动切换（跟随系统偏好）

### 部署
- **方式**: 本地运行，一键启动
- **容器化**: Docker（可选）
- **服务**: 后端API + 前端静态文件

---

## 目录结构

```
it-position-analysis/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI入口
│   │   ├── database.py        # 数据库连接
│   │   ├── models.py          # 数据模型
│   │   ├── schemas.py         # Pydantic模型
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── analysis.py    # 分析API
│   │   │   └── data.py        # 数据管理API
│   │   └── services/
│   │       ├── __init__.py
│   │       └── data_processor.py  # 数据处理服务
│   ├── data/                  # 原始数据
│   │   └── it_jobs.csv
│   ├── database/              # SQLite数据库
│   │   └── jobs.db
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                  # 前端代码
│   ├── src/
│   │   ├── components/        # 组件
│   │   │   ├── Layout.tsx
│   │   │   ├── SalaryChart.tsx
│   │   │   ├── CityRankChart.tsx
│   │   │   ├── TrendChart.tsx
│   │   │   └── FilterPanel.tsx
│   │   ├── pages/             # 页面
│   │   │   └── Dashboard.tsx
│   │   ├── services/          # API调用
│   │   │   └── api.ts
│   │   ├── types/             # TypeScript类型
│   │   │   └── index.ts
│   │   ├── theme/             # 主题配置
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
├── data/                      # 原始数据（已有）
│   └── 招聘信息1.csv
├── docs/                      # 文档
│   ├── architecture.md        # 本文件
│   ├── database.md            # 数据库设计
│   ├── api.md                 # API设计
│   └── frontend.md            # 前端设计
├── scripts/                   # 脚本
│   ├── init_db.py             # 数据库初始化
│   └── import_data.py         # 数据导入
├── docker-compose.yml
├── README.md
└── scripts/start.sh           # 一键启动脚本
```

---

## 核心功能模块

### 1. 数据导入与清洗
- 解析CSV原始数据
- 薪资字段处理（"12k-15k" → 最小值12000, 最大值15000, 平均值13500）
- 职位名称标准化（合并大小写差异）
- 数据入库

### 2. 分析维度
- **城市薪资对比**: 各城市平均薪资排名、薪资分布箱线图
- **经验薪资曲线**: 按经验年限(应届/1-3年/3-5年/5-10年/10年+)分组统计
- **技术趋势**: 职位关键词提取，技术栈需求排行

### 3. 可视化展示
- 响应式布局，适配桌面和移动设备
- 自动深色/浅色主题切换
- 交互式图表（悬停提示、点击筛选）
- 数据筛选器（城市、经验、职位类型多选）

---

## 开发阶段

### Phase 1: 后端基础 (Day 1)
1. 项目初始化，依赖安装
2. 数据库模型设计
3. 数据清洗脚本
4. 基础API框架

### Phase 2: 后端API (Day 2)
1. 城市薪资分析API
2. 经验薪资分析API
3. 技术趋势分析API
4. 筛选器数据API

### Phase 3: 前端开发 (Day 3-4)
1. React项目初始化
2. 布局和主题配置
3. 图表组件开发
4. 筛选器面板
5. Dashboard整合

### Phase 4: 集成与优化 (Day 5)
1. 前后端联调
2. 响应式适配
3. 性能优化
4. 错误处理

### Phase 5: 交付 (Day 6)
1. 一键启动脚本
2. Docker配置（可选）
3. 使用文档

---

## 启动方式

### 方式一：开发模式
```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 前端（新终端）
cd frontend
npm install
npm run dev
```

### 方式二：生产模式
```bash
./scripts/start.sh
# 自动启动后端和前端的构建版本
# 访问 http://localhost:8000
```

### 方式三：Docker
```bash
docker-compose up -d
# 访问 http://localhost:8000
```
