"""数据相关API路由 - 合并 v1_data + v2_core数据端点"""

from fastapi import APIRouter, Query
from typing import Optional, List
from pydantic import BaseModel
from app.core import get_db, DatabaseException, ValidationException
from app.schemas import JobListResponse

router = APIRouter()

v1_router = APIRouter(prefix="/api/v1/data", tags=["数据"])
v2_router = APIRouter(prefix="/api/v2", tags=["v2.0核心API"])

# ==================== v1 数据模型 ====================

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


# ==================== v1 数据端点 ====================

@v1_router.get("/jobs", response_model=JobListResponse)
async def get_jobs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    city: Optional[str] = Query(None),
    exp: Optional[str] = Query(None),
    edu: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    min_salary: Optional[int] = Query(None),
    max_salary: Optional[int] = Query(None),
    sort_by: str = Query("date_desc", pattern="^(salary_desc|salary_asc|date_desc)$")
):
    """分页获取职位列表，支持筛选"""
    try:
        db = get_db()

        # 构建WHERE条件
        where_clauses = []
        params = []

        if city:
            where_clauses.append("area = ?")
            params.append(city)

        if exp:
            where_clauses.append("job_exp_clean = ?")
            params.append(exp)

        if edu:
            where_clauses.append("job_edu = ?")
            params.append(edu)

        if keyword:
            where_clauses.append("(job_name LIKE ? OR company_name LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%"])

        if min_salary is not None:
            where_clauses.append("salary_avg >= ?")
            params.append(min_salary)

        if max_salary is not None:
            where_clauses.append("salary_avg <= ?")
            params.append(max_salary)

        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

        # 计算总数
        total = db.execute_one(f"SELECT COUNT(*) FROM jobs WHERE {where_sql}", params)[0]

        # 排序
        order_sql = {
            "salary_desc": "salary_avg DESC",
            "salary_asc": "salary_avg ASC",
            "date_desc": "date DESC"
        }.get(sort_by, "date DESC")

        # 分页查询
        offset = (page - 1) * page_size
        rows = db.execute(f"""
            SELECT
                id, company_name, job_name, area,
                job_exp_clean, job_edu, salary_avg,
                CASE
                    WHEN salary_min = salary_max THEN salary_min/1000 || 'k'
                    ELSE salary_min/1000 || 'k-' || salary_max/1000 || 'k'
                END as salary_display,
                SUBSTR(date, 1, 10) as date_str,
                job_wel,
                remote_work
            FROM jobs
            WHERE {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?
        """, params + [page_size, offset])

        jobs = []
        for row in rows:
            jobs.append({
                "id": row[0],
                "company_name": row[1],
                "job_name": row[2],
                "area": row[3],
                "job_exp_clean": row[4],
                "job_edu": row[5],
                "salary_avg": row[6],
                "salary_display": row[7],
                "date": row[8],
                "job_wel": row[9],
                "remote_work": bool(row[10])
            })

        return JobListResponse(data={
            "total": total,
            "page": page,
            "page_size": page_size,
            "jobs": jobs
        })
    except Exception as e:
        raise DatabaseException(f"获取职位列表失败: {str(e)}")


# ==================== v2 公司相关API ====================

@v2_router.get("/companies", response_model=List[CompanyInfo])
async def get_companies(
    size: Optional[str] = None,
    stage: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取公司列表"""
    try:
        db = get_db()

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

        rows = db.execute(query, params)
        return [CompanyInfo(**dict(row)) for row in rows]
    except Exception as e:
        raise DatabaseException(f"获取公司列表失败: {str(e)}")


@v2_router.get("/companies/{company_name}")
async def get_company_detail(company_name: str):
    """获取公司详情"""
    try:
        db = get_db()

        company = db.execute_one("SELECT * FROM companies WHERE name = ?", (company_name,))

        if not company:
            return {"error": "公司不存在"}

        # 获取该公司的职位
        jobs = db.execute("""
            SELECT job_name, salary_avg, area, job_exp_clean
            FROM jobs
            WHERE company_name = ?
            ORDER BY salary_avg DESC
            LIMIT 10
        """, (company_name,))

        return {
            "company": dict(company),
            "top_jobs": [dict(job) for job in jobs]
        }
    except Exception as e:
        raise DatabaseException(f"获取公司详情失败: {str(e)}")


# ==================== v2 技能相关API ====================

@v2_router.get("/skills", response_model=List[SkillInfo])
async def get_skills(
    category: Optional[str] = None,
    sort_by: str = Query("popularity", enum=["popularity", "avg_salary", "growth_rate"]),
    limit: int = Query(20, ge=1, le=100)
):
    """获取技能列表"""
    try:
        db = get_db()

        query = "SELECT * FROM skills WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)

        query += f" ORDER BY {sort_by} DESC LIMIT ?"
        params.append(limit)

        rows = db.execute(query, params)
        return [SkillInfo(**dict(row)) for row in rows]
    except Exception as e:
        raise DatabaseException(f"获取技能列表失败: {str(e)}")


@v2_router.get("/skills/{skill_name}/trend")
async def get_skill_trend(skill_name: str, months: int = Query(12, ge=3, le=24)):
    """获取技能趋势"""
    try:
        db = get_db()

        rows = db.execute("""
            SELECT date, job_count, avg_salary, growth_rate
            FROM tech_trends
            WHERE skill_name = ?
            ORDER BY date DESC
            LIMIT ?
        """, (skill_name, months))

        return {
            "skill": skill_name,
            "trend_data": [dict(row) for row in rows]
        }
    except Exception as e:
        raise DatabaseException(f"获取技能趋势失败: {str(e)}")


# ==================== v2 职位筛选API ====================

@v2_router.post("/jobs/filter")
async def filter_jobs(filter: JobFilter, limit: int = Query(20, ge=1, le=100)):
    """高级职位筛选"""
    try:
        db = get_db()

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

        rows = db.execute(query, params)

        return {
            "total": len(rows),
            "jobs": [dict(row) for row in rows]
        }
    except Exception as e:
        raise DatabaseException(f"筛选职位失败: {str(e)}")


# ==================== v2 地图数据API ====================

@v2_router.get("/map/city-data")
async def get_city_map_data(metric: str = Query("avg_salary", enum=["avg_salary", "job_count", "growth_rate"])):
    """获取城市地图数据 - 用于热力图展示"""
    try:
        db = get_db()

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

        placeholders = ','.join(['?' for _ in city_coordinates])
        rows = db.execute(f"""
            SELECT area as city, COUNT(*) as job_count,
                   ROUND(AVG(salary_avg), 0) as avg_salary
            FROM jobs
            WHERE area IN ({placeholders})
            GROUP BY area
        """, list(city_coordinates.keys()))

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
    except Exception as e:
        raise DatabaseException(f"获取地图数据失败: {str(e)}")


router.include_router(v1_router)
router.include_router(v2_router)
