"""
项目2.0 API路由 - Phase 3
BERT语义匹配、Prophet趋势预测、智能推荐
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

from app.services.bert_matcher import get_bert_matcher
from app.services.trend_forecaster import get_trend_forecaster
from app.services.skill_network import get_skill_network_service
from app.services.feature_encoder import FeatureEncoder
from app.database import get_db_connection

router = APIRouter(prefix="/api/v3", tags=["v3.0高级功能"])

# ==================== 数据模型 ====================

class JobMatchRequest(BaseModel):
    query: str = Query(..., description="职位描述或关键词")
    top_k: int = Query(5, ge=1, le=20, description="返回结果数量")

class ResumeRecommendRequest(BaseModel):
    resume_text: str = Query(..., description="简历文本内容")
    top_k: int = Query(10, ge=1, le=50, description="推荐职位数量")

class TrendForecastRequest(BaseModel):
    skill: str = Query(..., description="技能名称")
    months: int = Query(6, ge=1, le=12, description="预测月数")

# ==================== BERT语义匹配API ====================

@router.post("/match/jobs")
async def match_jobs(request: JobMatchRequest):
    """
    BERT语义匹配职位
    
    输入职位描述或关键词，返回最相似的职位列表
    """
    try:
        matcher = get_bert_matcher()
        results = matcher.find_similar_jobs(request.query, request.top_k)
        return {
            "query": request.query,
            "matches": results,
            "total": len(results),
            "model": "BERT" if hasattr(matcher, 'model') and matcher.model else "TF-IDF"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"匹配失败: {str(e)}")

@router.post("/recommend/for-resume")
async def recommend_for_resume(request: ResumeRecommendRequest):
    """
    根据简历推荐职位
    
    解析简历内容，智能推荐匹配职位
    """
    try:
        matcher = get_bert_matcher()
        result = matcher.recommend_for_resume(request.resume_text, request.top_k)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"推荐失败: {str(e)}")

@router.post("/match/candidates")
async def match_candidates(
    job_description: str,
    candidate_profiles: List[str]
):
    """
    匹配候选人
    
    HR端功能：给定职位描述，匹配候选人简历
    """
    try:
        matcher = get_bert_matcher()
        results = matcher.match_job_description(job_description, candidate_profiles)
        return {
            "job_description": job_description[:100] + "...",
            "candidates": results,
            "total": len(results)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"匹配失败: {str(e)}")

# ==================== Prophet趋势预测API ====================

@router.get("/trends/forecast")
async def get_trend_forecast(
    skill: str = Query(..., description="技能名称"),
    months: int = Query(6, ge=1, le=12, description="预测月数")
):
    """
    技术趋势预测
    
    使用Prophet模型预测技能需求趋势
    """
    try:
        forecaster = get_trend_forecaster()
        result = forecaster.forecast(skill, months)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")

@router.post("/trends/compare")
async def compare_trends(
    skills: List[str],
    months: int = Query(6, ge=1, le=12)
):
    """
    多技能趋势对比
    
    比较多个技能的未来发展趋势
    """
    try:
        forecaster = get_trend_forecaster()
        result = forecaster.compare_skills(skills, months)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"对比失败: {str(e)}")

@router.get("/trends/insights")
async def get_tech_insights():
    """
    技术趋势洞察
    
    获取热门技术趋势分析
    """
    try:
        forecaster = get_trend_forecaster()
        result = forecaster.get_tech_insights()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取洞察失败: {str(e)}")

# ==================== 智能推荐API ====================

@router.get("/recommend/career-path")
async def recommend_career_path(
    current_role: str = Query(..., description="当前职位"),
    target_role: str = Query(..., description="目标职位"),
    years_exp: int = Query(3, ge=0, le=20, description="工作年限")
):
    """
    职业发展路径推荐

    基于真实数据：
    - 从职位名称提取当前角色和目标角色的技术关键词
    - 使用 SkillNetworkService 计算技能学习路径
    - 从数据库查询目标角色的薪资范围与热门技能
    """
    try:
        # 1) 提取当前/目标角色的技术关键词作为技能集合
        current_skills = sorted(FeatureEncoder.extract_tech_keywords(current_role))
        target_skills = sorted(FeatureEncoder.extract_tech_keywords(target_role))

        # 2) 经验等级
        exp_level = "初级" if years_exp < 3 else "中级" if years_exp < 7 else "高级"

        # 3) 通过技能网络生成推荐路径
        skill_service = get_skill_network_service()
        steps = []
        if current_skills and target_skills:
            # 选取目标角色中第一个技能作为锚点
            primary_target = target_skills[0]
            steps = skill_service.recommend_skill_path(current_skills, primary_target)
        elif target_skills:
            # 没有当前技能时，按目标技能给出基础起步建议
            primary_target = target_skills[0]
            related = skill_service.get_related_skills(primary_target, limit=3)
            for idx, item in enumerate(related, start=1):
                steps.append({
                    "step": idx,
                    "skill": item["skill"],
                    "action": "学习",
                    "reason": f"与目标技能 {primary_target} 共现 {item['cooccurrence']} 次"
                })
            steps.append({
                "step": len(steps) + 1,
                "skill": primary_target,
                "action": "目标",
                "reason": "最终目标技能"
            })

        # 4) 计算技能 gap：目标技能减去当前技能
        skill_gaps = sorted(set(target_skills) - set(current_skills))

        # 5) 查询数据库目标角色的真实薪资和热门技能
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT
                ROUND(AVG(salary_avg), 0) AS avg_salary,
                ROUND(AVG(salary_min), 0) AS min_salary,
                ROUND(AVG(salary_max), 0) AS max_salary,
                COUNT(*) AS sample_size
            FROM jobs
            WHERE job_name LIKE ?
        """, (f"%{target_role}%",))
        salary_row = cursor.fetchone()

        cursor.execute("""
            SELECT job_name
            FROM jobs
            WHERE job_name LIKE ?
            LIMIT 200
        """, (f"%{target_role}%",))
        sample_titles = [row['job_name'] for row in cursor.fetchall()]
        conn.close()

        # 从样本职位中统计热门技术关键词
        keyword_counter = {}
        for title in sample_titles:
            for kw in FeatureEncoder.extract_tech_keywords(title or ''):
                keyword_counter[kw] = keyword_counter.get(kw, 0) + 1
        top_skills = sorted(
            [{"skill": k, "count": v} for k, v in keyword_counter.items()],
            key=lambda x: x['count'], reverse=True
        )[:5]

        sample_size = (salary_row['sample_size'] if salary_row else 0) or 0
        estimated_salary_range = {
            "min": int((salary_row['min_salary'] or 0) if salary_row else 0),
            "avg": int((salary_row['avg_salary'] or 0) if salary_row else 0),
            "max": int((salary_row['max_salary'] or 0) if salary_row else 0),
            "sample_size": sample_size
        }

        # 6) 估计时间
        estimated_time = "1-2年" if exp_level == "初级" else "2-3年" if exp_level == "中级" else "1年内"

        return {
            "is_mock": False,
            "current_role": current_role,
            "target_role": target_role,
            "current_level": exp_level,
            "years_experience": years_exp,
            "current_skills": current_skills,
            "target_skills": target_skills,
            "skill_gaps": skill_gaps,
            "steps": steps,
            "top_skills_for_target": top_skills,
            "estimated_salary_range": estimated_salary_range,
            "estimated_time": estimated_time
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"职业路径推荐失败: {str(e)}")

@router.get("/recommend/salary-negotiation")
async def salary_negotiation_tips(
    city: str,
    role: str,
    years_exp: int,
    current_salary: Optional[int] = None
):
    """
    薪资谈判建议
    
    根据城市、职位、经验提供薪资建议
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 查询市场薪资
        cursor.execute("""
            SELECT 
                ROUND(AVG(salary_avg), 0) as market_avg,
                ROUND(AVG(salary_max), 0) as market_max,
                COUNT(*) as sample_size
            FROM jobs
            WHERE area = ? AND job_name LIKE ?
        """, (city, f"%{role}%"))
        
        row = cursor.fetchone()
        conn.close()
        
        market_avg = row['market_avg'] or 15000
        market_max = row['market_max'] or 25000
        sample_size = row['sample_size'] or 0
        
        # 经验系数
        exp_multiplier = 1 + (years_exp * 0.1)
        suggested_min = int(market_avg * exp_multiplier * 0.9)
        suggested_max = int(market_max * exp_multiplier * 1.1)
        
        return {
            "city": city,
            "role": role,
            "years_experience": years_exp,
            "current_salary": current_salary,
            "market_data": {
                "avg_salary": market_avg,
                "max_salary": market_max,
                "sample_size": sample_size
            },
            "suggested_range": {
                "min": suggested_min,
                "max": suggested_max,
                "target": int((suggested_min + suggested_max) / 2)
            },
            "negotiation_tips": [
                f"市场平均薪资为 ¥{market_avg:,}，可作为基准",
                f"{years_exp}年经验可获得 {years_exp*10}% 的溢价",
                "强调项目经验和量化成果",
                "了解公司薪资结构（基础+期权+福利）"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取建议失败: {str(e)}")
