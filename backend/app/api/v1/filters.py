"""统一的筛选条件接口 - 合并 v1_data filters + v3_analytics filters"""

from fastapi import APIRouter
from app.core import get_db, DatabaseException
from app.services.analytics_engine import get_analytics_engine

router = APIRouter()

v1_router = APIRouter(prefix="/api/v1/data", tags=["数据"])
v3_router = APIRouter(prefix="/api/v3/analytics", tags=["v3.0数据分析"])


@v1_router.get("/filters")
async def get_filters():
    """获取筛选器选项数据"""
    try:
        db = get_db()

        cities = [row[0] for row in db.execute("""
            SELECT area FROM jobs
            GROUP BY area
            HAVING COUNT(*) >= 50
            ORDER BY COUNT(*) DESC
        """)]

        exp_levels = [row[0] for row in db.execute("""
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
        """)]

        edu_levels = [row[0] for row in db.execute("""
            SELECT job_edu FROM jobs
            WHERE job_edu IS NOT NULL AND job_edu != ''
            GROUP BY job_edu
            ORDER BY COUNT(*) DESC
        """)]

        job_types = [row[0] for row in db.execute("""
            SELECT job_name_clean FROM jobs
            GROUP BY job_name_clean
            ORDER BY COUNT(*) DESC
            LIMIT 20
        """)]

        return {
            "code": 200,
            "message": "success",
            "data": {
                "cities": cities,
                "exp_levels": exp_levels,
                "edu_levels": edu_levels,
                "job_types": job_types
            }
        }
    except Exception as e:
        raise DatabaseException(f"获取筛选器数据失败: {str(e)}")


@v3_router.get("/filters")
async def analytics_filters():
    """全局筛选器选项"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_filters()}
    except Exception as e:
        raise DatabaseException(f"获取筛选器失败: {str(e)}")


router.include_router(v1_router)
router.include_router(v3_router)
