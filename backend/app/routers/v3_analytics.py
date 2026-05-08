"""
v3 数据分析 API 路由
提供深度分析接口
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from app.services.analytics_engine import get_analytics_engine

router = APIRouter(prefix="/api/v3/analytics", tags=["v3.0数据分析"])

@router.get("/overview")
async def analytics_overview():
    """综合分析概览"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_overview()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取概览失败: {str(e)}")

@router.get("/cities")
async def analytics_cities(limit: Optional[int] = 20):
    """城市多维度分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_city_analytics(limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取城市分析失败: {str(e)}")

@router.get("/salary")
async def analytics_salary():
    """薪资深度分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_salary_analytics()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取薪资分析失败: {str(e)}")

@router.get("/experience")
async def analytics_experience():
    """经验分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_experience_analytics()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取经验分析失败: {str(e)}")

@router.get("/tech-stack")
async def analytics_tech_stack(limit: Optional[int] = 20):
    """技术栈分析"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_tech_analytics(limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取技术栈分析失败: {str(e)}")

@router.get("/correlation")
async def analytics_correlation():
    """特征相关性矩阵"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_correlation_matrix()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取相关性矩阵失败: {str(e)}")

@router.get("/filters")
async def analytics_filters():
    """全局筛选器选项"""
    try:
        engine = get_analytics_engine()
        return {"success": True, "data": engine.get_filters()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取筛选器失败: {str(e)}")
