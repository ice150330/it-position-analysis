"""
项目2.0 API路由扩展 - Phase 2
新增XGBoost预测、地图热力图、技能网络API
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

from app.services.salary_predictor_v2 import get_salary_predictor
from app.services.map_data import get_map_service
from app.services.skill_network import get_skill_network_service

router = APIRouter(prefix="/api/v2-adv", tags=["v2.0高级功能"])

# ==================== 数据模型 ====================

class SalaryPredictionRequest(BaseModel):
    experience: int = Query(..., ge=0, le=4, description="经验年限 0-4")
    education: int = Query(..., ge=1, le=4, description="学历等级 1-4")
    city: str = Query(..., description="城市名称")
    tech_stack: List[str] = Query(default=[], description="技术栈列表")
    company_size: Optional[str] = None
    remote_work: Optional[bool] = False

class SalaryPredictionResponse(BaseModel):
    predicted_min: int
    predicted_max: int
    predicted_avg: int
    confidence: float
    model_version: str
    features: dict

# ==================== XGBoost薪资预测API ====================

@router.post("/predict/salary-v2", response_model=SalaryPredictionResponse)
async def predict_salary_v2(request: SalaryPredictionRequest):
    """
    v2.0 XGBoost薪资预测
    
    使用XGBoost集成学习模型，考虑经验、学历、城市、技术栈多维度
    """
    try:
        predictor = get_salary_predictor()
        result = predictor.predict(
            experience=request.experience,
            education=request.education,
            city=request.city,
            tech_stack=request.tech_stack
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")

@router.post("/predict/train")
async def train_salary_model(force: bool = False):
    """训练/重新训练薪资预测模型"""
    try:
        predictor = get_salary_predictor()
        result = predictor.train(force_retrain=force)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"训练失败: {str(e)}")

@router.get("/predict/features")
async def get_feature_importance():
    """获取特征重要性分析"""
    try:
        predictor = get_salary_predictor()
        importance = predictor.get_feature_importance()
        return {"features": importance}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")

# ==================== 地图热力图API ====================

@router.get("/map/heatmap")
async def get_city_heatmap(
    metric: str = Query("avg_salary", enum=["avg_salary", "job_count", "growth_rate"])
):
    """
    获取城市热力图数据
    
    返回各城市的地理坐标和热力值，用于ECharts-GL地图可视化
    """
    try:
        service = get_map_service()
        data = service.get_heatmap_data(metric=metric)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取地图数据失败: {str(e)}")

@router.get("/map/city/{city_name}")
async def get_city_detail(city_name: str):
    """获取城市详细信息"""
    try:
        service = get_map_service()
        data = service.get_city_detail(city_name)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取城市详情失败: {str(e)}")

@router.get("/map/nearby/{city_name}")
async def get_nearby_cities(
    city_name: str,
    radius: float = Query(200, ge=50, le=500, description="半径(km)")
):
    """获取附近城市"""
    try:
        service = get_map_service()
        data = service.get_nearby_cities(city_name, radius)
        return {"center": city_name, "radius": radius, "cities": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取附近城市失败: {str(e)}")

# ==================== 技能网络API ====================

@router.get("/skills/{skill_name}/related")
async def get_related_skills(skill_name: str, limit: int = Query(5, ge=1, le=10)):
    """
    获取相关技能推荐
    
    基于技能共现网络，推荐经常一起出现的技能
    """
    try:
        service = get_skill_network_service()
        data = service.get_related_skills(skill_name, limit)
        return {"skill": skill_name, "related": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取相关技能失败: {str(e)}")

@router.get("/skills/network")
async def get_skill_network(
    center: str = Query(..., description="中心技能"),
    depth: int = Query(1, ge=1, le=2, description="网络深度")
):
    """
    获取技能关联网络
    
    返回节点和边数据，用于力导向图可视化
    """
    try:
        service = get_skill_network_service()
        data = service.get_skill_network(center, depth)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取技能网络失败: {str(e)}")

@router.get("/skills/combinations")
async def get_skill_combinations(limit: int = Query(10, ge=1, le=20)):
    """获取热门技能组合"""
    try:
        service = get_skill_network_service()
        data = service.get_popular_skill_combinations(limit)
        return {"combinations": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取技能组合失败: {str(e)}")

@router.post("/skills/recommend-path")
async def recommend_skill_path(
    current_skills: List[str],
    target_skill: str
):
    """
    推荐技能学习路径
    
    从当前技能到目标技能的最优学习路径
    """
    try:
        service = get_skill_network_service()
        data = service.recommend_skill_path(current_skills, target_skill)
        return {
            "current": current_skills,
            "target": target_skill,
            "path": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"推荐路径失败: {str(e)}")

# ==================== 技术趋势预测API ====================

@router.get("/trends/forecast")
async def get_tech_forecast(
    skill: str = Query(..., description="技术名称"),
    months: int = Query(6, ge=3, le=12, description="预测月数")
):
    """
    技术趋势预测（简化版）
    
    基于历史数据的增长趋势，预测未来需求
    """
    try:
        # 这里可以集成Prophet或LSTM模型
        # 目前使用简化趋势计算
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取当前统计数据
        cursor.execute("""
            SELECT COUNT(*) as count, ROUND(AVG(salary_avg), 0) as avg_salary
            FROM jobs
            WHERE job_name LIKE ?
        """, (f"%{skill}%",))
        
        row = cursor.fetchone()
        conn.close()
        
        # 模拟预测数据
        current_count = row["count"] if row else 0
        growth_rate = 0.05  # 假设5%月增长率
        
        forecast = []
        for i in range(1, months + 1):
            forecast.append({
                "month": f"2026-{i:02d}",
                "predicted_demand": int(current_count * (1 + growth_rate * i)),
                "confidence": max(0.5, 0.9 - i * 0.05)
            })
        
        return {
            "skill": skill,
            "current_count": current_count,
            "forecast": forecast,
            "note": "此为简化预测，实际应使用时序模型"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")
