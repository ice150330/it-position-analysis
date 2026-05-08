# 前端设计文档

## 技术栈
- **框架**: React 18 + TypeScript
- **UI库**: Ant Design 5.x
- **图表**: ECharts 5.x (通过 `echarts-for-react`)
- **HTTP**: Axios
- **构建**: Vite
- **主题**: CSS变量 + Ant Design 主题配置

---

## 页面布局

### 整体结构
```
┌─────────────────────────────────────────────────────────┐
│  Header (Logo + 标题 + 主题切换按钮)                      │
├────────────┬────────────────────────────────────────────┤
│            │                                            │
│  Filter    │                                            │
│  Panel     │           Main Dashboard                   │
│  (左侧)     │           (右侧主要内容区)                  │
│            │                                            │
│  - 城市筛选  │  ┌──────────────────────────────────┐     │
│  - 经验筛选  │  │  Overview Cards                  │     │
│  - 学历筛选  │  │  (统计概览卡片)                   │     │
│  - 薪资范围  │  └──────────────────────────────────┘     │
│            │                                            │
│            │  ┌──────────────────┬──────────────────┐   │
│            │  │  City Salary     │  Exp Salary      │   │
│            │  │  Chart           │  Chart           │   │
│            │  │  (城市薪资排名)   │  (经验薪资曲线)   │   │
│            │  └──────────────────┴──────────────────┘   │
│            │                                            │
│            │  ┌──────────────────────────────────┐     │
│            │  │  Tech Trends Chart               │     │
│            │  │  (技术栈需求排行)                 │     │
│            │  └──────────────────────────────────┘     │
│            │                                            │
│            │  ┌──────────────────────────────────┐     │
│            │  │  Salary Distribution Chart       │     │
│            │  │  (薪资分布直方图)                 │     │
│            │  └──────────────────────────────────┘     │
│            │                                            │
│            │  ┌──────────────────────────────────┐     │
│            │  │  Job List Table                  │     │
│            │  │  (职位列表)                       │     │
│            │  └──────────────────────────────────┘     │
│            │                                            │
└────────────┴────────────────────────────────────────────┘
```

### 响应式断点
- **桌面** (>1200px): 左侧筛选面板固定宽度 280px，右侧自适应
- **平板** (768px-1200px): 筛选面板可折叠，图表并排改上下堆叠
- **手机** (<768px): 筛选面板变为抽屉式，图表全宽堆叠

---

## 主题设计

### 主题切换机制
使用 CSS 变量 + Ant Design ConfigProvider 实现自动跟随系统：

```typescript
// 检测系统主题
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)');
```

### 配色方案

#### 深色主题
- **背景**: `#141414` (Ant Design dark bg)
- **卡片背景**: `#1f1f1f`
- **主色**: `#1677ff` (Ant Design 蓝)
- **成功**: `#52c41a`
- **警告**: `#faad14`
- **错误**: `#f5222d`
- **文字主色**: `rgba(255,255,255,0.85)`
- **文字次色**: `rgba(255,255,255,0.45)`
- **边框**: `#434343`

#### 浅色主题
- **背景**: `#f0f2f5`
- **卡片背景**: `#ffffff`
- **主色**: `#1677ff`
- **文字主色**: `rgba(0,0,0,0.88)`
- **文字次色**: `rgba(0,0,0,0.45)`
- **边框**: `#d9d9d9`

### 图表配色
使用 ECharts 渐变色方案：
- 柱状图: 蓝色渐变 `#1677ff` → `#69b1ff`
- 折线图: 青色 `#13c2c2`
- 饼图/玫瑰图: 多色序列

---

## 组件设计

### 1. Layout 布局组件
```typescript
interface LayoutProps {
  children: React.ReactNode;
}

// 包含 Header + Sider + Content 结构
// 处理主题切换和响应式折叠
```

### 2. FilterPanel 筛选面板
```typescript
interface FilterState {
  cities: string[];
  expLevels: string[];
  eduLevels: string[];
  salaryRange: [number, number];
  keyword: string;
}

// 多选下拉框 + 滑块 + 搜索框
// 点击"应用筛选"触发数据刷新
// 点击"重置"清空所有条件
```

### 3. OverviewCards 统计概览
展示4个关键指标卡片：
- 总职位数 (Total Jobs)
- 平均薪资 (Avg Salary)
- 覆盖城市数 (Cities)
- 最高薪资岗位 (Top Salary)

```typescript
interface OverviewData {
  totalJobs: number;
  avgSalary: number;
  totalCities: number;
  maxSalary: number;
}
```

### 4. CitySalaryChart 城市薪资图表
- **图表类型**: 横向柱状图 (Bar Chart Horizontal)
- **维度**: X轴=平均薪资，Y轴=城市名
- **交互**: 点击城市可筛选该城市数据
- **数据**: Top 15 城市

### 5. ExpSalaryChart 经验薪资图表
- **图表类型**: 折线图 + 柱状图混合
- **维度**: X轴=经验年限，Y轴左=平均薪资（折线），Y轴右=职位数量（柱状）
- **展示**: 薪资随经验增长的趋势

### 6. TechTrendsChart 技术趋势图表
- **图表类型**: 双Y轴柱状图
- **维度**: X轴=技术关键词，左Y轴=需求量（蓝色柱），右Y轴=平均薪资（绿色柱）
- **交互**: 可切换按需求量排序或按薪资排序

### 7. SalaryDistributionChart 薪资分布
- **图表类型**: 柱状图
- **维度**: X轴=薪资区间，Y轴=职位数量
- **功能**: 显示各薪资段的分布情况

### 8. JobListTable 职位列表
- **组件**: Ant Design Table
- **列**: 公司名、职位名、城市、经验、学历、薪资、日期
- **功能**: 分页、排序、点击展开详情

---

## 状态管理

使用 React Hooks 管理状态：

```typescript
// 全局状态
const [theme, setTheme] = useState<'light' | 'dark'>('light');
const [filters, setFilters] = useState<FilterState>({
  cities: [],
  expLevels: [],
  eduLevels: [],
  salaryRange: [0, 100000],
  keyword: ''
});

// 数据状态
const [overview, setOverview] = useState<OverviewData | null>(null);
const [cityData, setCityData] = useState<CitySalaryData[]>([]);
const [expData, setExpData] = useState<ExpSalaryData[]>([]);
const [techData, setTechData] = useState<TechTrendData[]>([]);
const [jobList, setJobList] = useState<Job[]>([]);
const [loading, setLoading] = useState(false);
```

---

## API 封装

```typescript
// services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 10000
});

export const getOverview = () => api.get('/analysis/overview');
export const getCitySalary = (params?: { limit?: number }) => 
  api.get('/analysis/city-salary', { params });
export const getExpSalary = () => api.get('/analysis/exp-salary');
export const getTechTrends = (params?: { category?: string; limit?: number }) => 
  api.get('/analysis/tech-trends', { params });
export const getJobs = (params: JobListParams) => 
  api.get('/data/jobs', { params });
export const getFilters = () => api.get('/data/filters');
```

---

## 目录结构

```
frontend/
├── src/
│   ├── components/
│   │   ├── Layout.tsx           # 主布局
│   │   ├── FilterPanel.tsx      # 筛选面板
│   │   ├── OverviewCards.tsx    # 统计卡片
│   │   ├── CitySalaryChart.tsx  # 城市薪资图
│   │   ├── ExpSalaryChart.tsx   # 经验薪资图
│   │   ├── TechTrendsChart.tsx  # 技术趋势图
│   │   ├── SalaryDistributionChart.tsx
│   │   └── JobListTable.tsx     # 职位列表
│   ├── pages/
│   │   └── Dashboard.tsx        # 主页面
│   ├── services/
│   │   └── api.ts               # API封装
│   ├── types/
│   │   └── index.ts             # TypeScript类型定义
│   ├── theme/
│   │   └── index.ts             # 主题配置
│   ├── App.tsx
│   └── main.tsx
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

---

## 依赖列表

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "antd": "^5.12.0",
    "echarts": "^5.4.3",
    "echarts-for-react": "^3.0.2",
    "axios": "^1.6.2"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "typescript": "^5.2.2",
    "vite": "^5.0.8"
  }
}
```
