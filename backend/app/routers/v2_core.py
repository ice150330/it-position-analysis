"""
项目2.0 API路由 - Phase 1
扩展后端API以支持新的数据维度
"""

from fastapi import APIRouter, Depends, Query
from typing import List, Optional
from pydantic import BaseModel
import sqlite3
from datetime import datetime

from app.database import get_db_connection

router = APIRouter(prefix="/api/v2", tags=["v2.0核心API"])

# ==================== 数据模型 ====================

class CompanyInfo(BaseModel):
    """公司信息模型"""
    id: int
    name: str
    size: str
    stage: str
    industry: str
    avg_salary: float
    job_count: int
    rating: float

class SkillInfo(BaseModel):
    """技能信息模型"""
    id: int
    name: str
    category: str
    popularity: int
    avg_salary: float
    growth_rate: float

class JobFilter(BaseModel):
    """职位筛选条件"""
    city: Optional[str] = None
    experience: Optional[str] = None
    education: Optional[str] = None
    company_size: Optional[str] = None
    remote_work: Optional[bool] = None
    skills: Optional[List[str]] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None

# ==================== 公司相关API ====================

@router.get("/companies", response_model=List[CompanyInfo])
async def get_companies(
    size: Optional[str] = None,
    stage: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取公司列表"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM companies WHERE 1=1"
    params = []
    
    if size:
        query += " AND size = ?"
        params.append(size)
    if stage:
        query += " AND stage = ?"
        params.append(stage)
    
    query += " ORDER BY job_count DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [CompanyInfo(**dict(row)) for row in rows]

@router.get("/companies/{company_name}")
async def get_company_detail(company_name: str):
    """获取公司详情"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM companies WHERE name = ?", (company_name,))
    company = cursor.fetchone()
    
    if not company:
        conn.close()
        return {"error": "公司不存在"}
    
    # 获取该公司的职位
    cursor.execute("""
        SELECT job_name, salary_avg, area, job_exp_clean 
        FROM jobs 
        WHERE company_name = ? 
        ORDER BY salary_avg DESC 
        LIMIT 10
    """, (company_name,))
    jobs = cursor.fetchall()
    
    conn.close()
    
    return {
        "company": dict(company),
        "top_jobs": [dict(job) for job in jobs]
    }

# ==================== 技能相关API ====================

@router.get("/skills", response_model=List[SkillInfo])
async def get_skills(
    category: Optional[str] = None,
    sort_by: str = Query("popularity", enum=["popularity", "avg_salary", "growth_rate"]),
    limit: int = Query(20, ge=1, le=100)
):
    """获取技能列表"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM skills WHERE 1=1"
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    query += f" ORDER BY {sort_by} DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return [SkillInfo(**dict(row)) for row in rows]

@router.get("/skills/{skill_name}/trend")
async def get_skill_trend(skill_name: str, months: int = Query(12, ge=3, le=24)):
    """获取技能趋势"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT date, job_count, avg_salary, growth_rate
        FROM tech_trends
        WHERE skill_name = ?
        ORDER BY date DESC
        LIMIT ?
    """, (skill_name, months))
    
    rows = cursor.fetchall()
    conn.close()
    
    return {
        "skill": skill_name,
        "trend_data": [dict(row) for row in rows]
    }

# ==================== 职位筛选API ====================

@router.post("/jobs/filter")
async def filter_jobs(filter: JobFilter, limit: int = Query(20, ge=1, le=100)):
    """高级职位筛选"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT j.*, c.size as company_size, c.stage as company_stage
        FROM jobs j
        LEFT JOIN companies c ON j.company_name = c.name
        WHERE 1=1
    """
    params = []
    
    if filter.city:
        query += " AND j.area LIKE ?"
        params.append(f"%{filter.city}%")
    
    if filter.experience:
        query += " AND j.job_exp_clean = ?"
        params.append(filter.experience)
    
    if filter.education:
        query += " AND j.edu_level = ?"
        params.append(filter.education)
    
    if filter.company_size:
        query += " AND c.size = ?"
        params.append(filter.company_size)
    
    if filter.remote_work is not None:
        query += " AND j.remote_work = ?"
        params.append(1 if filter.remote_work else 0)
    
    if filter.salary_min:
        query += " AND j.salary_avg >= ?"
        params.append(filter.salary_min)
    
    if filter.salary_max:
        query += " AND j.salary_avg <= ?"
        params.append(filter.salary_max)
    
    query += " ORDER BY j.salary_avg DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    return {
        "total": len(rows),
        "jobs": [dict(row) for row in rows]
    }

# ==================== 地图数据API ====================

@router.get("/map/city-data")
async def get_city_map_data(metric: str = Query("avg_salary", enum=["avg_salary", "job_count", "growth_rate"])):
    """获取城市地图数据 - 用于热力图展示"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 城市地理坐标映射
    city_coordinates = {
        "北京": {"lng": 116.4074, "lat": 39.9042},
        "上海": {"lng": 121.4737, "lat": 31.2304},
        "广州": {"lng": 113.2644, "lat": 23.1291},
        "深圳": {"lng": 114.0579, "lat": 22.5431},
        "杭州": {"lng": 120.1551, "lat": 30.2741},
        "成都": {"lng": 104.0668, "lat": 30.5728},
        "武汉": {"lng": 114.3054, "lat": 30.5931},
        "西安": {"lng": 108.9398, "lat": 34.3416},
        "南京": {"lng": 118.7969, "lat": 32.0603},
        "苏州": {"lng": 120.5853, "lat": 31.2989},
        "重庆": {"lng": 106.5516, "lat": 29.5630},
        "天津": {"lng": 117.2008, "lat": 39.0842},
        "长沙": {"lng": 112.9388, "lat": 28.2282},
        "郑州": {"lng": 113.6253, "lat": 34.7466},
        "沈阳": {"lng": 123.4315, "lat": 41.8057},
        "青岛": {"lng": 120.3826, "lat": 36.0671},
        "宁波": {"lng": 121.5500, "lat": 29.8750},
        "东莞": {"lng": 113.7518, "lat": 23.0207},
        "佛山": {"lng": 113.1214, "lat": 23.0215},
        "合肥": {"lng": 117.2272, "lat": 31.8206},
    }
    
    cursor.execute(f"""
        SELECT area as city, COUNT(*) as job_count, 
               ROUND(AVG(salary_avg), 0) as avg_salary
        FROM jobs
        WHERE area IN ({','.join(['?' for _ in city_coordinates])})
        GROUP BY area
    """, list(city_coordinates.keys()))
    
    rows = cursor.fetchall()
    conn.close()
    
    result = []
    for row in rows:
        city = row['city']
        if city in city_coordinates:
            result.append({
                "name": city,
                "value": row[metric],
                "lng": city_coordinates[city]["lng"],
                "lat": city_coordinates[city]["lat"],
                "job_count": row["job_count"],
                "avg_salary": row["avg_salary"]
            })
    
    return {
        "metric": metric,
        "data": result
    }

# ==================== 数据概览API ====================

@router.get("/overview")
async def get_overview_v2():
    """v2.0 数据概览 - 扩展统计"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 基础统计
    cursor.execute("SELECT COUNT(*) as total FROM jobs")
    total_jobs = cursor.fetchone()["total"]
    
    cursor.execute("SELECT COUNT(*) as total FROM companies")
    total_companies = cursor.fetchone()["total"]
    
    cursor.execute("SELECT ROUND(AVG(salary_avg), 0) as avg FROM jobs")
    avg_salary = cursor.fetchone()["avg"]
    
    cursor.execute("SELECT ROUND(AVG(salary_avg), 0) as avg FROM jobs WHERE remote_work = 1")
    remote_avg = cursor.fetchone()["avg"] or 0
    
    # 热门城市
    cursor.execute("""
        SELECT area, COUNT(*) as count FROM jobs 
        GROUP BY area ORDER BY count DESC LIMIT 5
    """)
    top_cities = [dict(row) for row in cursor.fetchall()]
    
    # 热门技能
    cursor.execute("""
        SELECT name, popularity FROM skills 
        ORDER BY popularity DESC LIMIT 10
    """)
    top_skills = [dict(row) for row in cursor.fetchall()]
    
    # 公司规模分布
    cursor.execute("""
        SELECT size, COUNT(*) as count FROM companies 
        WHERE size != '未知' GROUP BY size
    """)
    company_sizes = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    return {
        "statistics": {
            "total_jobs": total_jobs,
            "total_companies": total_companies,
            "avg_salary": avg_salary,
            "remote_avg_salary": remote_avg,
        },
        "top_cities": top_cities,
        "top_skills": top_skills,
        "company_size_distribution": company_sizes,
    }
