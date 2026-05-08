# 数据库设计文档

## 数据库选型
**SQLite** - 理由：
- 零配置，无需安装额外服务
- 适合单机部署
- 当前数据量（2.5万条）完全可承受
- Python原生支持

---

## 表结构

### 1. jobs 表（职位数据主表）

存储清洗后的职位数据。

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INTEGER | 主键，自增 |
| job_href | TEXT | 原始职位链接 |
| company_name | TEXT | 公司名称 |
| job_name | TEXT | 职位名称（原始）|
| job_name_clean | TEXT | 清洗后的职位名称（小写去重）|
| area | TEXT | 城市 |
| job_exp | TEXT | 经验要求（原始）|
| job_exp_clean | TEXT | 清洗后的经验（应届/1-3年/3-5年/5-10年/10年+）|
| job_edu | TEXT | 学历要求 |
| salary_min | INTEGER | 薪资下限（元/月）|
| salary_max | INTEGER | 薪资上限（元/月）|
| salary_avg | INTEGER | 薪资平均值（元/月）|
| job_wel | TEXT | 福利待遇 |
| date | TEXT | 发布日期 |
| created_at | TIMESTAMP | 数据入库时间 |

**索引**:
- `idx_area` ON area (城市查询)
- `idx_job_exp_clean` ON job_exp_clean (经验筛选)
- `idx_salary_avg` ON salary_avg (排序)

---

### 2. tech_keywords 表（技术关键词）

从职位名称中提取的技术栈关键词统计。

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INTEGER | 主键 |
| keyword | TEXT | 关键词（如 python, java, vue）|
| category | TEXT | 类别（语言/框架/工具/其他）|
| count | INTEGER | 出现次数 |
| avg_salary | INTEGER | 该关键词的平均薪资 |

**索引**:
- `idx_keyword` ON keyword
- `idx_count` ON count DESC

---

## 数据清洗规则

### 1. 薪资解析
输入: `"12k-15k"`
输出: 
- salary_min = 12000
- salary_max = 15000
- salary_avg = 13500

输入: `"15k"`
输出:
- salary_min = 15000
- salary_max = 15000
- salary_avg = 15000

### 2. 经验标准化
原始值 → 标准化值:
- `不限` / `应届毕业生` / `应届` → `应届`
- `1-3年` / `1年以内` / `1年经验` → `1-3年`
- `3-5年` → `3-5年`
- `5-10年` / `5年以上` → `5-10年`
- `10年以上` → `10年+`

### 3. 职位名称清洗
- 统一小写
- 去除多余空格
- 合并同义词（如 "Java开发" 和 "java开发工程师" 视为同类，但保留原始显示）

### 4. 技术关键词提取
从职位名称中提取以下关键词：

**编程语言**: python, java, go, golang, c++, c, javascript, typescript, php, ruby, rust, scala, kotlin, swift, r, matlab

**前端框架**: vue, react, angular, html, css, jquery, bootstrap, element, antd

**后端框架**: spring, springboot, django, flask, fastapi, express, nestjs, laravel

**数据库**: mysql, postgresql, oracle, mongodb, redis, elasticsearch, sql, nosql

**大数据**: hadoop, spark, flink, kafka, hive, hbase, etl, datawarehouse

**AI/算法**: 算法, 机器学习, 深度学习, tensorflow, pytorch, nlp, cv, 推荐

**测试运维**: 测试, 自动化测试, 运维, devops, docker, kubernetes, linux

**移动端**: android, ios, 移动端, 小程序, flutter, react-native

**其他**: 大数据, 云计算, 微服务, 高并发, 分布式, 区块链

---

## SQL DDL

```sql
-- 职位主表
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_href TEXT,
    company_name TEXT,
    job_name TEXT,
    job_name_clean TEXT,
    area TEXT,
    job_exp TEXT,
    job_exp_clean TEXT,
    job_edu TEXT,
    salary_min INTEGER,
    salary_max INTEGER,
    salary_avg INTEGER,
    job_wel TEXT,
    date TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_area ON jobs(area);
CREATE INDEX IF NOT EXISTS idx_job_exp_clean ON jobs(job_exp_clean);
CREATE INDEX IF NOT EXISTS idx_salary_avg ON jobs(salary_avg);

-- 技术关键词表
CREATE TABLE IF NOT EXISTS tech_keywords (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword TEXT UNIQUE,
    category TEXT,
    count INTEGER DEFAULT 0,
    avg_salary INTEGER
);

CREATE INDEX IF NOT EXISTS idx_keyword ON tech_keywords(keyword);
CREATE INDEX IF NOT EXISTS idx_count ON tech_keywords(count DESC);
```
