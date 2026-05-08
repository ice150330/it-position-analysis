from pydantic import BaseModel
from typing import List, Optional

# 城市薪资响应模型
class CitySalaryItem(BaseModel):
    city: str
    job_count: int
    avg_salary: int
    median_salary: int
    min_salary: int
    max_salary: int
    p25: int
    p75: int

class CitySalaryResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: dict

# 经验薪资响应模型
class ExpSalaryItem(BaseModel):
    exp: str
    job_count: int
    avg_salary: int
    median_salary: int

class ExpSalaryResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: dict

# 技术趋势响应模型
class TechTrendItem(BaseModel):
    keyword: str
    category: str
    count: int
    avg_salary: int

class TechTrendResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: dict

# 职位列表响应模型
class JobItem(BaseModel):
    id: int
    company_name: str
    job_name: str
    area: str
    job_exp_clean: str
    job_edu: str
    salary_avg: int
    salary_display: str
    date: str

class JobListResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: dict

# 概览统计响应模型
class OverviewData(BaseModel):
    total_jobs: int
    total_companies: int
    avg_salary: int
    median_salary: int
    top_city: str
    top_job: str
    city_count: int
    data_date_range: str

class OverviewResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: OverviewData

# 筛选器响应模型
class FilterOptions(BaseModel):
    cities: List[str]
    exp_levels: List[str]
    edu_levels: List[str]
    job_types: List[str]

class FilterResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: FilterOptions
