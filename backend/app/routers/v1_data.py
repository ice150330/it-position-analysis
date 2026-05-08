from fastapi import APIRouter, Query
from typing import Optional, List
from app.database import get_db_connection
from app.schemas import FilterResponse, JobListResponse

router = APIRouter()

@router.get("/filters", response_model=FilterResponse)
async def get_filters():
    """获取筛选器选项数据"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 城市列表（按职位数量排序）
    cursor.execute("""
        SELECT area FROM jobs 
        GROUP BY area 
        HAVING COUNT(*) >= 50
        ORDER BY COUNT(*) DESC
    """)
    cities = [row[0] for row in cursor.fetchall()]
    
    # 经验等级
    cursor.execute("""
        SELECT DISTINCT job_exp_clean FROM jobs 
        ORDER BY 
            CASE job_exp_clean
                WHEN '应届' THEN 1
                WHEN '1-3年' THEN 2
                WHEN '3-5年' THEN 3
                WHEN '5-10年' THEN 4
                WHEN '10年+' THEN 5
                ELSE 6
            END
    """)
    exp_levels = [row[0] for row in cursor.fetchall()]
    
    # 学历
    cursor.execute("""
        SELECT job_edu FROM jobs
        WHERE job_edu IS NOT NULL AND job_edu != ''
        GROUP BY job_edu
        ORDER BY COUNT(*) DESC
    """)
    edu_levels = [row[0] for row in cursor.fetchall()]
    
    # 职位类型（Top 20）
    cursor.execute("""
        SELECT job_name_clean FROM jobs 
        GROUP BY job_name_clean 
        ORDER BY COUNT(*) DESC
        LIMIT 20
    """)
    job_types = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    
    return FilterResponse(data={
        "cities": cities,
        "exp_levels": exp_levels,
        "edu_levels": edu_levels,
        "job_types": job_types
    })

@router.get("/jobs", response_model=JobListResponse)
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
    conn = get_db_connection()
    cursor = conn.cursor()
    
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
    cursor.execute(f"SELECT COUNT(*) FROM jobs WHERE {where_sql}", params)
    total = cursor.fetchone()[0]
    
    # 排序
    order_sql = {
        "salary_desc": "salary_avg DESC",
        "salary_asc": "salary_avg ASC",
        "date_desc": "date DESC"
    }.get(sort_by, "date DESC")
    
    # 分页查询
    offset = (page - 1) * page_size
    cursor.execute(f"""
        SELECT 
            id, company_name, job_name, area, 
            job_exp_clean, job_edu, salary_avg,
            CASE 
                WHEN salary_min = salary_max THEN salary_min/1000 || 'k'
                ELSE salary_min/1000 || 'k-' || salary_max/1000 || 'k'
            END as salary_display,
            SUBSTR(date, 1, 10) as date_str
        FROM jobs
        WHERE {where_sql}
        ORDER BY {order_sql}
        LIMIT ? OFFSET ?
    """, params + [page_size, offset])
    
    rows = cursor.fetchall()
    conn.close()
    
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
            "date": row[8]
        })
    
    return JobListResponse(data={
        "total": total,
        "page": page,
        "page_size": page_size,
        "jobs": jobs
    })
