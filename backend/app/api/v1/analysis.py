"""分析相关API路由 - 合并 v1_analysis + v2_core概览 + v3_analytics"""

from fastapi import APIRouter, Query
from typing import Optional, List
from collections import defaultdict
from app.core import get_db, DatabaseException
from app.schemas import (
    CitySalaryResponse, ExpSalaryResponse, TechTrendResponse,
    OverviewResponse, OverviewData
)
from app.services.analytics_engine import get_analytics_engine

router = APIRouter()

v1_router = APIRouter(prefix="/api/v1/analysis", tags=["分析"])
v2_router = APIRouter(prefix="/api/v2", tags=["v2.0核心API"])
v3_router = APIRouter(prefix="/api/v3/analytics", tags=["v3.0数据分析"])


# ==================== v1 分析端点 ====================

@v1_router.get("/overview", response_model=OverviewResponse)
async def get_overview():
    """获取整体统计概览"""
    try:
        db = get_db()

        # 总职位数
        total_jobs = db.execute_one("SELECT COUNT(*) FROM jobs")[0]

        # 公司数
        total_companies = db.execute_one("SELECT COUNT(DISTINCT company_name) FROM jobs")[0]

        # 平均薪资
        avg_salary = int(db.execute_one("SELECT AVG(salary_avg) FROM jobs")[0] or 0)

        # 中位数薪资
        result = db.execute_one(
            "SELECT salary_avg FROM jobs ORDER BY salary_avg LIMIT 1 OFFSET (SELECT COUNT(*) FROM jobs) / 2"
        )
        median_salary = int(result[0]) if result else 0

        # 职位最多的城市
        top_city_row = db.execute_one("""
            SELECT area, COUNT(*) as cnt FROM jobs
            GROUP BY area ORDER BY cnt DESC LIMIT 1
        """)
        top_city = top_city_row[0] if top_city_row else "未知"

        # 城市数量
        city_count = db.execute_one("SELECT COUNT(DISTINCT area) FROM jobs")[0]

        # 最多的职位类型
        top_job_row = db.execute_one("""
            SELECT job_name_clean, COUNT(*) as cnt FROM jobs
            GROUP BY job_name_clean ORDER BY cnt DESC LIMIT 1
        """)
        top_job = top_job_row[0] if top_job_row else "未知"

        # 数据日期范围
        date_range = db.execute_one("SELECT MIN(date), MAX(date) FROM jobs")
        data_date_range = f"{date_range[0][:10] if date_range[0] else 'N/A'} ~ {date_range[1][:10] if date_range[1] else 'N/A'}"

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
    except Exception as e:
        raise DatabaseException(f"获取概览数据失败: {str(e)}")


@v1_router.get("/city-salary", response_model=CitySalaryResponse)
async def get_city_salary(
    limit: int = Query(10, ge=1, le=50),
    sort_by: str = Query("avg_salary", pattern="^(avg_salary|count)$")
):
    """获取各城市薪资统计"""
    try:
        db = get_db()

        # 获取所有城市的薪资数据
        rows = db.execute("""
            SELECT area, salary_avg FROM jobs
            ORDER BY area, salary_avg
        """)

        # 按城市分组统计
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
    except Exception as e:
        raise DatabaseException(f"获取城市薪资数据失败: {str(e)}")


@v1_router.get("/exp-salary", response_model=ExpSalaryResponse)
async def get_exp_salary():
    """获取不同经验年限的薪资统计"""
    try:
        db = get_db()

        # 获取所有经验薪资数据
        rows = db.execute("""
            SELECT job_exp_clean, salary_avg FROM jobs
            ORDER BY job_exp_clean, salary_avg
        """)

        # 按经验分组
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
    except Exception as e:
        raise DatabaseException(f"获取经验薪资数据失败: {str(e)}")


@v1_router.get("/tech-trends", response_model=TechTrendResponse)
async def get_tech_trends(
    category: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    sort_by: str = Query("count", pattern="^(count|salary)$")
):
    """获取技术关键词趋势"""
    try:
        db = get_db()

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

        rows = db.execute(query, params)

        keywords = []
        for row in rows:
            keywords.append({
                "keyword": row[0],
                "category": row[1],
                "count": row[2],
                "avg_salary": row[3]
            })

        return TechTrendResponse(data={"keywords": keywords})
    except Exception as e:
        raise DatabaseException(f"获取技术趋势失败: {str(e)}")


@v1_router.get("/salary-distribution")
async def get_salary_distribution(
    bins: int = Query(20, ge=5, le=50),
    city: Optional[str] = Query(None)
):
    """获取薪资分布直方图数据"""
    try:
        db = get_db()

        where_clause = "WHERE 1=1"
        params = []
        if city:
            where_clause += " AND area = ?"
            params.append(city)

        # 获取薪资范围
        min_sal, max_sal = db.execute_one(
            f"SELECT MIN(salary_avg), MAX(salary_avg) FROM jobs {where_clause}",
            params
        )

        if not min_sal or not max_sal:
            return {"code": 200, "data": {"bins": []}}

        # 计算分箱
        bin_size = (max_sal - min_sal) // bins

        distribution = []
        for i in range(bins):
            bin_start = min_sal + i * bin_size
            bin_end = min_sal + (i + 1) * bin_size if i < bins - 1 else max_sal + 1

            count = db.execute_one(
                f"SELECT COUNT(*) FROM jobs {where_clause} AND salary_avg >= ? AND salary_avg < ?",
                params + [bin_start, bin_end]
            )[0]

            range_label = f"{bin_start//1000}k-{bin_end//1000}k"
            distribution.append({
                "range": range_label,
                "count": count,
                "start": bin_start,
                "end": bin_end
            })

        return {"code": 200, "data": {"bins": distribution}}
    except Exception as e:
        raise DatabaseException(f"获取薪资分布失败: {str(e)}")


# ==================== v2 数据概览API ====================

@v2_router.get("/overview")
async def get_overview_v2():
    """v2.0 数据概览 - 扩展统计"""
    try:
        db = get_db()

        # 基础统计
        total_jobs = db.execute_one("SELECT COUNT(*) as total FROM jobs")[0]
        total_companies = db.execute_one("SELECT COUNT(*) as total FROM companies")[0]
        avg_salary = db.execute_one("SELECT ROUND(AVG(salary_avg), 0) as avg FROM jobs")[0]
        remote_avg = db.execute_one("SELECT ROUND(AVG(salary_avg), 0) as avg FROM jobs WHERE remote_work = 1")[0] or 0

        # 热门城市
        top_cities = [
            dict(row) for row in db.execute("""
                SELECT area, COUNT(*) as count FROM jobs
                GROUP BY area ORDER BY count DESC LIMIT 5
            """)
        ]

        # 热门技能
        top_skills = [
            dict(row) for row in db.execute("""
                SELECT name, popularity FROM skills
                ORDER BY popularity DESC LIMIT 10
            """)
        ]

        # 公司规模分布
        company_sizes = [
            dict(row) for row in db.execute("""
                SELECT size, COUNT(*) as count FROM companies
                WHERE size != '未知' GROUP BY size
            """)
        ]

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
    except Exception as e:
        raise DatabaseException(f"获取v2概览数据失败: {str(e)}")


# ==================== v3 数据分析API ====================

@v3_router.get("/overview")
async def analytics_overview():
    """综合分析概览"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_overview()}
    except Exception as e:
        raise DatabaseException(f"获取概览失败: {str(e)}")


@v3_router.get("/cities")
async def analytics_cities(limit: Optional[int] = 20):
    """城市多维度分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_city_analytics(limit)}
    except Exception as e:
        raise DatabaseException(f"获取城市分析失败: {str(e)}")


@v3_router.get("/salary")
async def analytics_salary():
    """薪资深度分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_salary_analytics()}
    except Exception as e:
        raise DatabaseException(f"获取薪资分析失败: {str(e)}")


@v3_router.get("/experience")
async def analytics_experience():
    """经验分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_experience_analytics()}
    except Exception as e:
        raise DatabaseException(f"获取经验分析失败: {str(e)}")


@v3_router.get("/tech-stack")
async def analytics_tech_stack(limit: Optional[int] = 20):
    """技术栈分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_tech_analytics(limit)}
    except Exception as e:
        raise DatabaseException(f"获取技术栈分析失败: {str(e)}")


@v3_router.get("/correlation")
async def analytics_correlation():
    """特征相关性矩阵"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_correlation_matrix()}
    except Exception as e:
        raise DatabaseException(f"获取相关性矩阵失败: {str(e)}")


router.include_router(v1_router)
router.include_router(v2_router)
router.include_router(v3_router)
