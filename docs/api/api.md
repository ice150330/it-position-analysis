# API 设计文档

## 基础信息
- **基础URL**: `http://localhost:8000/api/v1`
- **文档地址**: `http://localhost:8000/docs` (Swagger UI)
- **响应格式**: JSON

---

## 通用响应格式

### 成功响应
```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

### 错误响应
```json
{
  "code": 400,
  "message": "错误描述",
  "data": null
}
```

---

## API 列表

### 1. 城市薪资分析

**GET** `/analysis/city-salary`

获取各城市的薪资统计信息。

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| limit | int | 否 | 返回城市数量，默认10，最大50 |
| sort_by | string | 否 | 排序字段: `avg_salary` / `count`，默认`avg_salary` |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "cities": [
      {
        "city": "上海",
        "job_count": 3718,
        "avg_salary": 18500,
        "median_salary": 17000,
        "min_salary": 3000,
        "max_salary": 80000,
        "p25": 12000,
        "p75": 24000
      }
    ]
  }
}
```

---

### 2. 经验薪资分析

**GET** `/analysis/exp-salary`

获取不同经验年限的薪资统计。

**请求参数**: 无

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "exp_levels": [
      {
        "exp": "应届",
        "job_count": 1250,
        "avg_salary": 8500,
        "median_salary": 8000
      },
      {
        "exp": "1-3年",
        "job_count": 4200,
        "avg_salary": 12000,
        "median_salary": 11500
      },
      {
        "exp": "3-5年",
        "job_count": 6800,
        "avg_salary": 16500,
        "median_salary": 16000
      },
      {
        "exp": "5-10年",
        "job_count": 3100,
        "avg_salary": 24000,
        "median_salary": 22000
      },
      {
        "exp": "10年+",
        "job_count": 520,
        "avg_salary": 35000,
        "median_salary": 32000
      }
    ]
  }
}
```

---

### 3. 技术栈趋势分析

**GET** `/analysis/tech-trends`

获取技术关键词的需求量和平均薪资。

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category | string | 否 | 筛选类别: `language` / `frontend` / `backend` / `database` / `bigdata` / `ai` / `devops` / `mobile` |
| limit | int | 否 | 返回数量，默认20，最大100 |
| sort_by | string | 否 | 排序: `count` / `salary`，默认`count` |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "keywords": [
      {
        "keyword": "python",
        "category": "language",
        "count": 3212,
        "avg_salary": 19500
      },
      {
        "keyword": "java",
        "category": "language",
        "count": 1770,
        "avg_salary": 18200
      }
    ]
  }
}
```

---

### 4. 筛选器数据

**GET** `/data/filters`

获取筛选器的选项数据（城市列表、经验列表等）。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "cities": ["北京", "上海", "深圳", "广州", "成都", "杭州", "武汉", "南京"],
    "exp_levels": ["应届", "1-3年", "3-5年", "5-10年", "10年+"],
    "edu_levels": ["大专", "本科", "硕士", "博士", "不限"],
    "job_types": ["python开发工程师", "java开发工程师", "前端开发工程师", "数据分析师"]
  }
}
```

---

### 5. 职位列表（带筛选）

**GET** `/data/jobs`

分页获取职位列表，支持多条件筛选。

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认1 |
| page_size | int | 否 | 每页数量，默认20，最大100 |
| city | string | 否 | 城市，多个用逗号分隔 |
| exp | string | 否 | 经验，多个用逗号分隔 |
| edu | string | 否 | 学历，多个用逗号分隔 |
| keyword | string | 否 | 职位关键词搜索 |
| min_salary | int | 否 | 最低薪资 |
| max_salary | int | 否 | 最高薪资 |
| sort_by | string | 否 | 排序: `salary_desc` / `salary_asc` / `date_desc`，默认`date_desc` |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total": 25592,
    "page": 1,
    "page_size": 20,
    "jobs": [
      {
        "id": 1,
        "company_name": "京北方信息技术股份有限公司",
        "job_name": "java开发工程师",
        "area": "深圳",
        "job_exp_clean": "3-5年",
        "job_edu": "本科",
        "salary_avg": 13500,
        "salary_display": "12k-15k",
        "date": "2025-04-05"
      }
    ]
  }
}
```

---

### 6. 统计数据概览

**GET** `/analysis/overview`

获取整体统计数字。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_jobs": 25592,
    "total_companies": 3200,
    "avg_salary": 16800,
    "median_salary": 15000,
    "top_city": "北京",
    "top_job": "python开发工程师",
    "data_date_range": "2025-04-01 ~ 2025-04-05"
  }
}
```

---

### 7. 薪资分布直方图数据

**GET** `/analysis/salary-distribution`

获取薪资分布的分箱数据，用于绘制直方图。

**请求参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| bins | int | 否 | 分箱数量，默认20 |
| city | string | 否 | 筛选特定城市 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "bins": [
      { "range": "0-5k", "count": 520, "percentage": 2.0 },
      { "range": "5-10k", "count": 2580, "percentage": 10.1 },
      { "range": "10-15k", "count": 6200, "percentage": 24.2 },
      { "range": "15-20k", "count": 5800, "percentage": 22.7 },
      { "range": "20-25k", "count": 4200, "percentage": 16.4 },
      { "range": "25-30k", "count": 2800, "percentage": 10.9 },
      { "range": "30k+", "count": 3492, "percentage": 13.7 }
    ]
  }
}
```

---

## 错误码定义

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
