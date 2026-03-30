# IT岗位招聘数据分析平台

<p align="center">
  <img src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.109-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/ECharts-5-EE6666?logo=apache-echarts&logoColor=white" />
  <img src="https://img.shields.io/badge/Ant_Design-5-1677FF?logo=ant-design&logoColor=white" />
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
- ✅ **城市薪资排行** - Top城市平均薪资对比（横向柱状图）
- ✅ **经验薪资曲线** - 从应届到10年+的薪资增长趋势（面积图）
- ✅ **技术栈分析** - 热门技术需求量与平均薪资双轴对比
- ✅ **统计概览** - 总职位数、平均薪资、覆盖公司数等关键指标

### 数据挖掘 (Phase 2)
- 🤖 **K-Means聚类分析** - 职位类型自动分类
- 📊 **XGBoost薪资预测** - R² > 0.8的预测模型
- 🔍 **异常检测** - 识别异常薪资数据
- 💡 **智能推荐** - 基于相似度推荐职位

### 高级可视化 (Phase 2)
- 🗺️ **中国地图热力图** - 全国薪资分布可视化
- 🕸️ **技能关联网络** - 力导向图展示技能关联

### AI智能功能 (Phase 3)
- 🧠 **BERT语义匹配** - 智能职位推荐
- 📈 **Prophet趋势预测** - 技术需求趋势预测
- 💰 **薪资谈判建议** - 基于市场数据的薪资建议
- 🎯 **职业路径规划** - 个性化职业发展建议

### 技术特点
- 🎨 **现代化UI设计** - 深色科技风主题，玻璃拟态卡片效果
- 📱 **响应式布局** - 完美适配桌面、平板、手机
- ⚡ **高性能** - SQLite轻量级数据库，快速响应
- 🌓 **主题自适应** - 自动跟随系统深色/浅色模式
- 🚀 **一键启动** - 无需复杂配置，开箱即用

---

## 🛠️ 技术栈

### 前端
| 技术 | 版本 | 说明 |
|------|------|------|
| React | 18.2 | 前端框架 |
| TypeScript | 5.2 | 类型系统 |
| Vite | 5.0 | 构建工具 |
| Ant Design | 5.12 | UI组件库 |
| ECharts | 5.4 | 数据可视化 |
| Axios | 1.6 | HTTP客户端 |

### 后端
| 技术 | 版本 | 说明 |
|------|------|------|
| FastAPI | 0.109 | Web框架 |
| Python | 3.12 | 编程语言 |
| SQLite | 3.x | 数据库 |
| Pandas | 2.1 | 数据处理 |
| Uvicorn | 0.27 | ASGI服务器 |

---

## 📦 安装部署

### 环境要求
- Python 3.10+
- Node.js 18+
- npm 或 yarn

### 方式一：一键启动（推荐）

```bash
# 克隆项目
git clone https://gitee.com/w150330/it-position-analysis.git
cd it-position-analysis

# 一键启动
./start.sh
```

访问 http://localhost:8000 即可查看

### 方式二：手动启动

```bash
# 1. 安装后端依赖
cd backend
pip install -r requirements.txt

# 2. 初始化数据库（首次运行）
cd ..
python3 scripts/init_db.py

# 3. 构建前端
cd frontend
npm install
npm run build
cd ..

# 4. 启动服务
cd backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 📊 数据说明

### 数据来源
- **来源**: 拉勾网招聘平台
- **时间**: 2025年4月
- **数量**: 25,591条有效记录
- **字段**: 职位名称、公司名称、城市、经验要求、学历、薪资范围、福利、发布日期

### 数据清洗
- ✅ 薪资解析："12k-15k" → 最小值、最大值、平均值
- ✅ 经验标准化：统一为「应届/1-3年/3-5年/5-10年/10年+」
- ✅ 职位归类：提取17个技术关键词（Python/Java/大数据等）

---

## 🔌 API 接口

### 分析接口

| 接口 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/analysis/overview` | 统计概览 |
| GET | `/api/v1/analysis/city-salary` | 城市薪资排行 |
| GET | `/api/v1/analysis/exp-salary` | 经验薪资分析 |
| GET | `/api/v1/analysis/tech-trends` | 技术趋势分析 |
| GET | `/api/v1/analysis/salary-distribution` | 薪资分布直方图 |

### 数据接口

| 接口 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/data/filters` | 筛选器选项 |
| GET | `/api/v1/data/jobs` | 职位列表（分页+筛选） |

### 数据挖掘接口 (Phase 2)

| 接口 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/mining/cluster` | K-Means聚类分析 |
| POST | `/api/v1/mining/predict` | 薪资预测 |
| GET | `/api/v1/mining/model-info` | 模型信息 |
| POST | `/api/v1/mining/recommend` | 职位推荐 |
| POST | `/api/v1/mining/anomalies` | 异常检测 |
| GET | `/api/v1/mining/insights` | 数据洞察 |

### V2.0高级功能接口 (Phase 2)

| 接口 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v2/overview` | 统计概览v2 |
| GET | `/api/v2/companies` | 公司列表 |
| GET | `/api/v2/skills` | 技能列表 |
| POST | `/api/v2/jobs/filter` | 职位筛选 |
| GET | `/api/v2/map/heatmap` | 中国地图热力图数据 |
| POST | `/api/v2/predict/salary-v2` | XGBoost薪资预测 |
| GET | `/api/v2/skills/network` | 技能关联网络 |

### V3.0智能功能接口 (Phase 3)

| 接口 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v3/match/jobs` | BERT语义匹配职位 |
| POST | `/api/v3/recommend/for-resume` | 简历职位推荐 |
| GET | `/api/v3/trends/forecast` | Prophet趋势预测 |
| GET | `/api/v3/trends/insights` | 技术趋势洞察 |
| GET | `/api/v3/recommend/salary-negotiation` | 薪资谈判建议 |
| GET | `/api/v3/recommend/career-path` | 职业路径推荐 |

📖 **完整API文档**: http://localhost:8000/docs

---

## 📁 项目结构

```
it-position-analysis/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── main.py            # FastAPI入口
│   │   ├── database.py        # 数据库配置
│   │   ├── schemas.py         # 数据模型
│   │   ├── routers/           # API路由
│   │   │   ├── analysis.py    # 分析接口
│   │   │   └── data.py        # 数据接口
│   │   └── services/          # 业务逻辑
│   │       └── data_processor.py
│   ├── database/              # SQLite数据库
│   ├── data/                  # 原始数据
│   └── requirements.txt
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── App.tsx            # 主应用
│   │   ├── pages/
│   │   │   └── Dashboard.tsx  # 数据看板
│   │   ├── services/
│   │   │   └── api.ts         # API封装
│   │   └── index.css          # 样式
│   ├── dist/                  # 构建产物
│   └── package.json
├── data/                       # 原始CSV数据
├── docs/                       # 开发文档
├── scripts/                    # 脚本工具
│   └── init_db.py             # 数据库初始化
├── start.sh                    # 一键启动脚本
└── README.md
```

---

## 📈 分析结果示例

### 城市薪资Top5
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
| Python | 4,507次 | ¥14,873 |
| Java | 4,474次 | ¥20,160 |
| 大数据 | 1,934次 | ¥21,914 |
| 测试 | 1,824次 | ¥17,216 |
| 自动化测试 | 646次 | ¥21,958 |

---

## 📝 开发文档

- [架构设计](docs/architecture.md)
- [数据库设计](docs/database.md)
- [API设计](docs/api.md)
- [前端设计](docs/frontend.md)
- [设计灵感](docs/frontend-inspiration.md)

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- [ECharts](https://echarts.apache.org/) - 数据可视化库
- [Ant Design](https://ant.design/) - UI组件库
- [FastAPI](https://fastapi.tiangolo.com/) - Web框架
- [DataV](https://github.com/DataV-Team/DataV) - 大屏设计灵感

---

<p align="center">
  Made with ❤️ by Kimi Claw
</p>
