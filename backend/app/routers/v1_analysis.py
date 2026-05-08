from fastapi import APIRouter, Query
from typing import Optional, List
import sqlite3
from app.database import get_db_connection
from app.schemas import (
    CitySalaryResponse, ExpSalaryResponse, TechTrendResponse,
    OverviewResponse, OverviewData
)

router = APIRouter()

@router.get("/overview", response_model=OverviewResponse)
async def get_overview():
    """获取整体统计概览"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 总职位数
    cursor.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = cursor.fetchone()[0]
    
    # 公司数
    cursor.execute("SELECT COUNT(DISTINCT company_name) FROM jobs")
    total_companies = cursor.fetchone()[0]
    
    # 平均薪资
    cursor.execute("SELECT AVG(salary_avg) FROM jobs")
    avg_salary = int(cursor.fetchone()[0] or 0)
    
    # 中位数薪资
    cursor.execute("SELECT salary_avg FROM jobs ORDER BY salary_avg LIMIT 1 OFFSET (SELECT COUNT(*) FROM jobs) / 2")
    result = cursor.fetchone()
    median_salary = int(result[0]) if result else 0
    
    # 职位最多的城市
    cursor.execute("""
        SELECT area, COUNT(*) as cnt FROM jobs
        GROUP BY area ORDER BY cnt DESC LIMIT 1
    """)
    top_city_row = cursor.fetchone()
    top_city = top_city_row[0] if top_city_row else "未知"

    # 城市数量
    cursor.execute("SELECT COUNT(DISTINCT area) FROM jobs")
    city_count = cursor.fetchone()[0]

    # 最多的职位类型
    cursor.execute("""
        SELECT job_name_clean, COUNT(*) as cnt FROM jobs 
        GROUP BY job_name_clean ORDER BY cnt DESC LIMIT 1
    """)
    top_job_row = cursor.fetchone()
    top_job = top_job_row[0] if top_job_row else "未知"
    
    # 数据日期范围
    cursor.execute("SELECT MIN(date), MAX(date) FROM jobs")
    date_range = cursor.fetchone()
    data_date_range = f"{date_range[0][:10] if date_range[0] else 'N/A'} ~ {date_range[1][:10] if date_range[1] else 'N/A'}"
    
    conn.close()
    
    return OverviewResponse(
        data=OverviewData(
            total_jobs=total_jobs,
            total_companies=total_companies,
            avg_salary=avg_salary,
            median_salary=median_salary,
            top_city=top_city,
            top_job=top_job,
            city_count=city_count,
            data_date_range=data_date_range
        )
    )

@router.get("/city-salary", response_model=CitySalaryResponse)
async def get_city_salary(
    limit: int = Query(10, ge=1, le=50),
    sort_by: str = Query("avg_salary", pattern="^(avg_salary|count)$")
):
    """获取各城市薪资统计"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有城市的薪资数据
    cursor.execute("""
        SELECT area, salary_avg FROM jobs
        ORDER BY area, salary_avg
    """)
    rows = cursor.fetchall()
    conn.close()
    
    # 按城市分组统计
    from collections import defaultdict
    city_data = defaultdict(list)
    for area, salary in rows:
        city_data[area].append(salary)
    
    # 计算统计指标
    cities = []
    for city, salaries in city_data.items():
        if len(salaries) < 10:  # 过滤职位数太少的城市
            continue
        
        salaries_sorted = sorted(salaries)
        n = len(salaries_sorted)
        
        cities.append({
            "city": city,
            "job_count": n,
            "avg_salary": int(sum(salaries) / n),
            "median_salary": salaries_sorted[n // 2],
            "min_salary": salaries_sorted[0],
            "max_salary": salaries_sorted[-1],
            "p25": salaries_sorted[int(n * 0.25)],
            "p75": salaries_sorted[int(n * 0.75)]
        })
    
    # 排序
    if sort_by == "avg_salary":
        cities.sort(key=lambda x: x["avg_salary"], reverse=True)
    else:
        cities.sort(key=lambda x: x["job_count"], reverse=True)
    
    return CitySalaryResponse(data={"cities": cities[:limit]})

@router.get("/exp-salary", response_model=ExpSalaryResponse)
async def get_exp_salary():
    """获取不同经验年限的薪资统计"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有经验薪资数据
    cursor.execute("""
        SELECT job_exp_clean, salary_avg FROM jobs
        ORDER BY job_exp_clean, salary_avg
    """)
    rows = cursor.fetchall()
    conn.close()
    
    # 按经验分组
    from collections import defaultdict
    exp_data = defaultdict(list)
    for exp, salary in rows:
        exp_data[exp].append(salary)
    
    # 经验排序
    exp_order = ['应届', '1-3年', '3-5年', '5-10年', '10年+']
    
    exp_levels = []
    for exp in exp_order:
        if exp not in exp_data:
            continue
        salaries = exp_data[exp]
        n = len(salaries)
        salaries_sorted = sorted(salaries)
        
        exp_levels.append({
            "exp": exp,
            "job_count": n,
            "avg_salary": int(sum(salaries) / n),
            "median_salary": salaries_sorted[n // 2]
        })
    
    return ExpSalaryResponse(data={"exp_levels": exp_levels})

@router.get("/tech-trends", response_model=TechTrendResponse)
async def get_tech_trends(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    sort_by: str = Query("count", pattern="^(count|salary)$")
):
    """获取技术关键词趋势"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    order_by = "count" if sort_by == "count" else "avg_salary"
    
    query = """
        SELECT keyword, category, count, avg_salary
        FROM tech_keywords
        WHERE 1=1
    """
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    query += f" ORDER BY {order_by} DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
    keywords = []
    for row in rows:
        keywords.append({
            "keyword": row[0],
            "category": row[1],
            "count": row[2],
            "avg_salary": row[3]
        })
    
    return TechTrendResponse(data={"keywords": keywords})

@router.get("/salary-distribution")
async def get_salary_distribution(
    bins: int = Query(20, ge=5, le=50),
    city: Optional[str] = Query(None)
):
    """获取薪资分布直方图数据"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    where_clause = "WHERE 1=1"
    params = []
    if city:
        where_clause += " AND area = ?"
        params.append(city)
    
    # 获取薪资范围
    cursor.execute(f"SELECT MIN(salary_avg), MAX(salary_avg) FROM jobs {where_clause}", params)
    min_sal, max_sal = cursor.fetchone()
    
    if not min_sal or not max_sal:
        return {"code": 200, "data": {"bins": []}}
    
    # 计算分箱
    bin_size = (max_sal - min_sal) // bins
    
    distribution = []
    for i in range(bins):
        bin_start = min_sal + i * bin_size
        bin_end = min_sal + (i + 1) * bin_size if i < bins - 1 else max_sal + 1
        
        cursor.execute(f"""
            SELECT COUNT(*) FROM jobs {where_clause}
            AND salary_avg >= ? AND salary_avg < ?
        """, params + [bin_start, bin_end])
        count = cursor.fetchone()[0]
        
        range_label = f"{bin_start//1000}k-{bin_end//1000}k"
        distribution.append({
            "range": range_label,
            "count": count,
            "start": bin_start,
            "end": bin_end
        })
    
    conn.close()
    
    return {"code": 200, "data": {"bins": distribution}}
