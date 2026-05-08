"""数据挖掘API路由"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Optional
from app.services.data_mining import get_mining_service

router = APIRouter(prefix="/api/v1/mining", tags=["data-mining"])

# 请求模型
class SalaryPredictRequest(BaseModel):
    experience: int  # 0:应届, 1:1-3年, 2:3-5年, 3:5-10年, 4:10年+
    education: int   # 1:大专, 2:本科, 3:硕士, 4:博士
    tech_stack: List[str]
    city: Optional[str] = None

class JobRecommendRequest(BaseModel):
    query: str
    top_k: int = 5

@router.get("/cluster")
async def get_clusters(n_clusters: int = 5):
    """获取K-Means聚类结果"""
    service = get_mining_service()
    result = service.perform_clustering(n_clusters)
    return {"success": True, "data": result}

@router.post("/predict")
async def predict_salary(request: SalaryPredictRequest):
    """预测薪资"""
    service = get_mining_service()
    result = service.predict_salary(
        experience=request.experience,
        education=request.education,
        tech_stack=request.tech_stack,
        city=request.city
    )
    return {"success": True, "data": result}

@router.get("/model-info")
async def get_model_info():
    """获取预测模型信息"""
    service = get_mining_service()
    info = service.train_salary_predictor()
    return {"success": True, "data": info}

@router.post("/recommend")
async def recommend_jobs(request: JobRecommendRequest):
    """推荐相似职位"""
    service = get_mining_service()
    recommendations = service.recommend_jobs(
        query=request.query,
        top_k=request.top_k
    )
    return {
        "success": True,
        "data": {"recommendations": recommendations, "query": request.query}
    }

@router.get("/anomalies")
async def detect_anomalies(threshold: float = 1.5):
    """检测异常薪资职位"""
    service = get_mining_service()
    anomalies = service.detect_anomalies(threshold)
    return {"success": True, "data": anomalies}

@router.get("/insights")
async def get_insights():
    """获取数据洞察"""
    service = get_mining_service()
    insights = service.generate_insights()
    return {"success": True, "data": {"insights": insights}}

@router.get("/health")
async def mining_health():
    """健康检查"""
    return {"status": "ok", "service": "data-mining"}
