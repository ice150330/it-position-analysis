# 多页面架构设计文档 V2.0

## 架构升级说明

从单页Dashboard升级为**多页面数据平台**，新增数据挖掘算法模块，主题切换为浅色系。

---

## 页面规划 (5页)

### 1. 首页 (Overview)
**定位**: 数据总览与快速入口
**路由**: `/`
**功能**:
- 4个核心指标卡片 (带动画数字)
- 热门职位滚动列表 (Top 10)
- 数据更新时间提示
- 快捷导航入口 (4个页面入口)
- 系统公告/提示

**组件**:
- `StatCard` - 统计卡片
- `HotJobsTicker` - 热门职位滚动
- `QuickNav` - 快捷导航

---

### 2. 城市分析 (City Analysis)
**定位**: 地域维度深度分析
**路由**: `/city`
**功能**:
- **中国地图热力图** - ECharts Map 展示薪资分布
- **城市对比器** - 选择2-3个城市多维度对比
- **薪资排名表** - 可排序表格 (城市/平均薪资/职位数/生活成本指数)
- **城市详情弹窗** - 点击地图城市显示详细数据

**新增API**:
- `GET /api/v1/analysis/city-map` - 地图数据
- `GET /api/v1/analysis/city-compare` - 城市对比

**组件**:
- `ChinaMap` - 中国地图
- `CityCompareTool` - 城市对比工具
- `CityRankingTable` - 城市排名表格

---

### 3. 经验分析 (Experience Analysis)
**定位**: 职业成长路径分析
**路由**: `/experience`
**功能**:
- **薪资增长曲线** - 各阶段薪资趋势 (面积图)
- **技能成长树** - 从初级到高级的技能路径图
- **晋升时间线** - 各阶段平均年限统计
- **学历薪资对比** - 不同学历薪资差异 (分组柱状图)
- **经验分布饼图** - 各经验段占比

**新增API**:
- `GET /api/v1/analysis/edu-salary` - 学历薪资对比
- `GET /api/v1/analysis/exp-distribution` - 经验分布

**组件**:
- `SalaryGrowthChart` - 薪资增长曲线
- `SkillTree` - 技能树
- `EduComparison` - 学历对比

---

### 4. 技术栈 (Tech Stack)
**定位**: 技能维度与市场趋势
**路由**: `/tech`
**功能**:
- **技能词云** - 职位关键词可视化 (ECharts WordCloud)
- **技术趋势图** - 近2年技术热度变化 (折线图)
- **技能关联网络** - 哪些技术常一起出现 (关系图)
- **技术薪资矩阵** - 技术 × 经验 = 薪资 (热力图)
- **热门技术Top20** - 排行榜

**新增API**:
- `GET /api/v1/analysis/tech-timeline` - 技术趋势时间线
- `GET /api/v1/analysis/tech-correlation` - 技能关联
- `GET /api/v1/analysis/tech-salary-matrix` - 薪资矩阵

**组件**:
- `TechWordCloud` - 词云
- `TechTrendLine` - 趋势图
- `TechNetwork` - 技能网络
- `SalaryMatrix` - 薪资矩阵

---

### 5. 数据挖掘 (Data Mining) ⭐ 核心新增
**定位**: 算法驱动的智能分析
**路由**: `/mining`
**功能**:

#### A. 智能聚类 (K-Means)
- 自动将职位分为5-8个类别
- 展示每个类别的特征标签
- 可视化聚类结果 (散点图)

#### B. 薪资预测模型
- 输入: 技术栈/经验/学历/城市
- 输出: 预测薪资范围 + 置信度
- 基于线性回归/决策树

#### C. 相似职位推荐
- 输入: 职位ID或技能描述
- 输出: 最相似的5个职位
- 基于余弦相似度

#### D. 异常检测
- 识别薪资异常高的职位
- 识别技能要求不合理的职位
- 箱线图展示异常点

#### E. 数据洞察卡片
- 自动发现的有趣数据规律
- "Python+大数据平均薪资高出30%"
- "3-5年经验跳槽涨幅最大"

**新增API**:
- `POST /api/v1/mining/cluster` - 聚类分析
- `POST /api/v1/mining/predict` - 薪资预测
- `POST /api/v1/mining/recommend` - 职位推荐
- `GET /api/v1/mining/anomalies` - 异常检测
- `GET /api/v1/mining/insights` - 数据洞察

**组件**:
- `ClusterScatter` - 聚类散点图
- `SalaryPredictor` - 薪资预测器 (表单+结果)
- `JobRecommender` - 职位推荐器
- `AnomalyChart` - 异常检测图
- `InsightCards` - 洞察卡片

---

## 路由配置

```typescript
// 路由结构
/
├── /                 # 首页
├── /city             # 城市分析
├── /experience       # 经验分析
├── /tech             # 技术栈
└── /mining           # 数据挖掘
```

---

## 浅色系主题设计

### 配色方案
```css
/* 主色 */
--color-primary: #2563eb;        /* 科技蓝 */
--color-primary-light: #3b82f6;
--color-primary-dark: #1d4ed8;

/* 辅助色 */
--color-secondary: #7c3aed;      /* 紫 */
--color-accent: #f59e0b;         /* 琥珀 */
--color-success: #10b981;        /* 绿 */
--color-warning: #f97316;        /* 橙 */
--color-error: #ef4444;          /* 红 */

/* 中性色 */
--color-bg-base: #f8fafc;        /* 页面背景 */
--color-bg-card: #ffffff;        /* 卡片背景 */
--color-bg-hover: #f1f5f9;       /* 悬停背景 */
--color-border: #e2e8f0;         /* 边框 */

/* 文字 */
--color-text-primary: #1e293b;   /* 主文字 */
--color-text-secondary: #64748b; /* 次要文字 */
--color-text-muted: #94a3b8;     /* 辅助文字 */

/* 图表色板 */
--chart-blue: #2563eb;
--chart-purple: #7c3aed;
--chart-orange: #f97316;
--chart-green: #10b981;
--chart-red: #ef4444;
--chart-cyan: #06b6d4;
--chart-pink: #ec4899;
```

### 视觉风格
- **卡片**: 纯白背景 + 细边框 + 阴影
- **图表**: 浅色网格线 + 彩色数据系列
- **导航**: 侧边栏或顶部标签页
- **图标**: Ant Design Icons 全套

---

## 技术实现

### 新增依赖
```bash
# 前端
npm install react-router-dom
npm install echarts-wordcloud
npm install @ant-design/icons

# 后端
pip install scikit-learn
pip install numpy scipy
```

### 目录结构调整
```
frontend/src/
├── components/
│   ├── Layout/           # 布局组件
│   │   ├── Sidebar.tsx   # 侧边导航
│   │   ├── Header.tsx    # 顶部栏
│   │   └── Layout.tsx    # 整体布局
│   ├── common/           # 通用组件
│   │   ├── StatCard.tsx
│   │   ├── ChartCard.tsx
│   │   └── PageHeader.tsx
│   ├── city/             # 城市分析组件
│   ├── experience/       # 经验分析组件
│   ├── tech/             # 技术栈组件
│   └── mining/           # 数据挖掘组件
├── pages/
│   ├── Overview.tsx
│   ├── CityAnalysis.tsx
│   ├── ExperienceAnalysis.tsx
│   ├── TechStack.tsx
│   └── DataMining.tsx
├── hooks/                # 自定义Hooks
├── utils/                # 工具函数
├── theme.ts              # 主题配置
└── App.tsx               # 路由配置
```

---

## API 扩展清单

### 分析接口 (已有基础上扩展)
1. `GET /api/v1/analysis/city-map` - 地图数据
2. `GET /api/v1/analysis/city-compare` - 城市对比
3. `GET /api/v1/analysis/edu-salary` - 学历薪资
4. `GET /api/v1/analysis/exp-distribution` - 经验分布
5. `GET /api/v1/analysis/tech-timeline` - 技术趋势时间线
6. `GET /api/v1/analysis/tech-correlation` - 技能关联
7. `GET /api/v1/analysis/tech-salary-matrix` - 薪资矩阵

### 数据挖掘接口 (新增)
1. `POST /api/v1/mining/cluster` - K-Means聚类
2. `POST /api/v1/mining/predict` - 薪资预测
3. `POST /api/v1/mining/recommend` - 职位推荐
4. `GET /api/v1/mining/anomalies` - 异常检测
5. `GET /api/v1/mining/insights` - 数据洞察

---

## 开发阶段

### Phase 1: 基础重构 (Day 1)
- [ ] 安装react-router-dom，配置路由
- [ ] 创建Layout布局组件 (Sidebar + Header)
- [ ] 重构主题配置为浅色系
- [ ] 创建5个页面骨架

### Phase 2: 首页 (Day 1)
- [ ] 统计卡片组件
- [ ] 热门职位列表
- [ ] 快捷导航

### Phase 3: 城市分析 (Day 2)
- [ ] 中国地图组件
- [ ] 城市对比工具
- [ ] 城市排名表格
- [ ] 后端API开发

### Phase 4: 经验分析 (Day 2)
- [ ] 薪资增长曲线
- [ ] 学历对比图
- [ ] 经验分布图
- [ ] 后端API开发

### Phase 5: 技术栈 (Day 3)
- [ ] 词云组件
- [ ] 技术趋势图
- [ ] 技能网络图
- [ ] 薪资矩阵热力图
- [ ] 后端API开发

### Phase 6: 数据挖掘 (Day 4-5)
- [ ] K-Means聚类算法
- [ ] 薪资预测模型
- [ ] 职位推荐算法
- [ ] 异常检测
- [ ] 数据洞察生成
- [ ] 所有后端API
- [ ] 前端交互界面

### Phase 7: 整合测试 (Day 6)
- [ ] 页面跳转测试
- [ ] 数据流测试
- [ ] 响应式适配
- [ ] 性能优化

---

## 关键算法说明

### 1. K-Means聚类
```python
from sklearn.cluster import KMeans

# 特征: [薪资, 经验数值, 技术栈编码]
features = extract_job_features(jobs)
kmeans = KMeans(n_clusters=5, random_state=42)
clusters = kmeans.fit_predict(features)
```

### 2. 薪资预测 (线性回归)
```python
from sklearn.linear_model import LinearRegression

# 特征工程
X = [[经验年数, 技术栈数量, 城市等级, 学历等级]]
y = [薪资]

model = LinearRegression()
model.fit(X_train, y_train)
prediction = model.predict(X_new)
```

### 3. 职位推荐 (余弦相似度)
```python
from sklearn.metrics.pairwise import cosine_similarity

# TF-IDF向量化职位描述
tfidf = TfidfVectorizer()
job_vectors = tfidf.fit_transform(job_descriptions)

# 计算相似度
similarities = cosine_similarity(query_vector, job_vectors)
top_indices = similarities.argsort()[-5:][::-1]
```

### 4. 异常检测 (箱线图法)
```python
Q1 = df['salary'].quantile(0.25)
Q3 = df['salary'].quantile(0.75)
IQR = Q3 - Q1

# 异常值: 超出 1.5*IQR
outliers = df[(df['salary'] < Q1 - 1.5*IQR) | (df['salary'] > Q3 + 1.5*IQR)]
```

---

## 文档清单

- [x] architecture-v2.md (本文件)
- [ ] api-v2.md - API详细设计
- [ ] theme.md - 主题配置说明
- [ ] components.md - 组件说明
- [ ] algorithm.md - 算法实现细节
