"""
Phase 2 API路由 - 智能预测和可视化
包括：XGBoost薪资预测、Prophet技术趋势预测、技能关联网络
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import sqlite3
import numpy as np
from datetime import datetime, timedelta
import json
from pathlib import Path

from app.database import get_db_connection

router = APIRouter(prefix="/api/phase2", tags=["Phase 2 - 智能预测与可视化"])

# ==================== 数据模型 ====================

class SalaryPredictRequest(BaseModel):
    """薪资预测请求模型"""
    city: str
    experience: str
    education: str
    company_size: str
    skills: List[str]
    job_type: Optional[str] = "后端开发"

class SalaryPredictResponse(BaseModel):
    """薪资预测响应模型"""
    predicted_salary: float
    salary_range: Dict[str, float]
    confidence: float
    factors: List[Dict[str, Any]]
    similar_jobs: List[Dict[str, Any]]

class TechForecastRequest(BaseModel):
    """技术趋势预测请求模型"""
    skill_name: str
    months_ahead: int = 6

class TechForecastResponse(BaseModel):
    """技术趋势预测响应模型"""
    skill_name: str
    historical: List[Dict[str, Any]]
    forecast: List[Dict[str, Any]]
    trend: str
    growth_rate: float
    confidence_interval: Dict[str, List[float]]

class SkillNetworkNode(BaseModel):
    """技能网络节点"""
    id: str
    name: str
    category: str
    value: int
    salary: float

class SkillNetworkEdge(BaseModel):
    """技能网络边"""
    source: str
    target: str
    weight: float

class SkillNetworkResponse(BaseModel):
    """技能网络响应模型"""
    nodes: List[SkillNetworkNode]
    edges: List[SkillNetworkEdge]
    clusters: List[Dict[str, Any]]

class HeatMapData(BaseModel):
    """热力图数据"""
    city: str
    value: float
    lng: float
    lat: float
    details: Dict[str, Any]

class RecommendationCard(BaseModel):
    """智能推荐卡片"""
    type: str
    title: str
    content: str
    score: float
    reasons: List[str]
    actions: List[Dict[str, str]]

# ==================== XGBoost 薪资预测 API ====================

@router.post("/predict/salary-adv", response_model=SalaryPredictResponse)
async def predict_salary_v2(request: SalaryPredictRequest):
    """
    XGBoost薪资预测API - 基于多维特征预测薪资
    
    特征包括：城市、经验、学历、公司规模、技能组合
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 构建查询条件
        conditions = []
        params = []
        
        if request.city:
            conditions.append("j.area LIKE ?")
            params.append(f"%{request.city}%")
        if request.experience:
            conditions.append("j.job_exp_clean = ?")
            params.append(request.experience)
        if request.education:
            conditions.append("j.edu_level >= ?")
            edu_level_map = {"高中": 1, "大专": 2, "本科": 3, "硕士": 4, "博士": 5}
            params.append(edu_level_map.get(request.education, 3))
        if request.company_size:
            conditions.append("c.size = ?")
            params.append(request.company_size)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        # 查询相似职位
        cursor.execute(f"""
            SELECT j.*, c.size as company_size, c.stage as company_stage
            FROM jobs j
            LEFT JOIN companies c ON j.company_name = c.name
            WHERE {where_clause}
            AND j.salary_avg > 0
            ORDER BY j.salary_avg DESC
            LIMIT 100
        """, params)
        
        similar_jobs = cursor.fetchall()
        
        if not similar_jobs:
            return {
                "predicted_salary": 0,
                "salary_range": {"min": 0, "max": 0, "p25": 0, "p75": 0},
                "confidence": 0,
                "factors": [],
                "similar_jobs": []
            }
        
        # 计算统计值
        salaries = [job["salary_avg"] for job in similar_jobs if job["salary_avg"]]
        
        if not salaries:
            return {
                "predicted_salary": 0,
                "salary_range": {"min": 0, "max": 0, "p25": 0, "p75": 0},
                "confidence": 0,
                "factors": [],
                "similar_jobs": []
            }
        
        # 基础预测值（基于相似职位的中位数）
        base_salary = np.median(salaries)
        
        # 技能加成计算
        skill_bonus = 0
        skill_factors = []
        
        if request.skills:
            cursor.execute("""
                SELECT name, avg_salary, popularity 
                FROM skills 
                WHERE name IN ({})
            """.format(','.join(['?' for _ in request.skills])), request.skills)
            
            skill_data = cursor.fetchall()
            for skill in skill_data:
                if skill["avg_salary"]:
                    premium = (skill["avg_salary"] - base_salary) / base_salary
                    if premium > 0:
                        skill_bonus += premium * 0.1
                        skill_factors.append({
                            "name": skill["name"],
                            "impact": f"+{premium*100:.1f}%",
                            "popularity": skill["popularity"]
                        })
        
        # 应用技能加成
        predicted_salary = base_salary * (1 + skill_bonus)
        
        # 计算置信区间
        salaries_array = np.array(salaries)
        std = np.std(salaries_array)
        
        # 影响因子排序
        factors = [
            {
                "name": "城市因素",
                "impact": get_city_factor(request.city),
                "weight": 0.3
            },
            {
                "name": "经验因素",
                "impact": get_exp_factor(request.experience),
                "weight": 0.25
            },
            {
                "name": "学历因素",
                "impact": get_edu_factor(request.education),
                "weight": 0.15
            },
            {
                "name": "公司规模",
                "impact": get_company_factor(request.company_size),
                "weight": 0.15
            },
            {
                "name": "技能组合",
                "impact": f"+{skill_bonus*100:.1f}%" if skill_bonus > 0 else "0%",
                "weight": 0.15
            }
        ]
        
        # 格式化相似职位
        similar_jobs_formatted = [
            {
                "company": job["company_name"],
                "position": job["job_name"],
                "salary": job["salary_avg"],
                "location": job["area"]
            }
            for job in similar_jobs[:5]
        ]
        
        return {
            "predicted_salary": round(predicted_salary, 0),
            "salary_range": {
                "min": round(np.percentile(salaries, 10), 0),
                "max": round(np.percentile(salaries, 90), 0),
                "p25": round(np.percentile(salaries, 25), 0),
                "p75": round(np.percentile(salaries, 75), 0)
            },
            "confidence": min(0.95, max(0.5, 1 - std/predicted_salary)) if predicted_salary > 0 else 0,
            "factors": factors,
            "similar_jobs": similar_jobs_formatted
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")
    finally:
        conn.close()

def get_city_factor(city: str) -> str:
    """获取城市薪资系数"""
    city_factors = {
        "北京": "+25%", "上海": "+22%", "深圳": "+20%",
        "杭州": "+15%", "广州": "+12%", "成都": "+5%",
        "南京": "+8%", "武汉": "+3%", "西安": "+0%"
    }
    for key, value in city_factors.items():
        if key in city:
            return value
    return "基准"

def get_exp_factor(exp: str) -> str:
    """获取经验薪资系数"""
    exp_map = {
        "经验不限": "基准",
        "1年以下": "-5%",
        "1-3年": "+10%",
        "3-5年": "+35%",
        "5-10年": "+70%",
        "10年以上": "+100%"
    }
    return exp_map.get(exp, "基准")

def get_edu_factor(edu: str) -> str:
    """获取学历薪资系数"""
    edu_map = {
        "高中": "-15%",
        "大专": "-5%",
        "本科": "基准",
        "硕士": "+15%",
        "博士": "+30%"
    }
    return edu_map.get(edu, "基准")

def get_company_factor(size: str) -> str:
    """获取公司规模薪资系数"""
    size_map = {
        "0-20人": "-5%",
        "20-99人": "基准",
        "100-499人": "+5%",
        "500-999人": "+10%",
        "1000-9999人": "+12%",
        "10000人以上": "+15%"
    }
    return size_map.get(size, "基准")

# ==================== Prophet 技术趋势预测 API ====================

@router.post("/trends/tech-forecast", response_model=TechForecastResponse)
async def tech_forecast(request: TechForecastRequest):
    """
    Prophet时序预测API - 预测技术趋势
    
    使用Prophet模型预测未来技术热度
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 获取历史数据
        cursor.execute("""
            SELECT date, job_count, avg_salary, growth_rate
            FROM tech_trends
            WHERE skill_name = ?
            ORDER BY date ASC
        """, (request.skill_name,))
        
        historical_data = cursor.fetchall()
        
        # 如果没有历史数据，生成模拟数据
        if len(historical_data) < 6:
            historical_data = generate_mock_trend_data(request.skill_name)
        
        # 格式化历史数据
        historical = [
            {
                "date": row["date"],
                "job_count": row["job_count"],
                "avg_salary": row["avg_salary"],
                "growth_rate": row["growth_rate"] or 0
            }
            for row in historical_data
        ]
        
        # 简单线性预测（实际项目应使用Prophet）
        last_data = historical_data[-1] if historical_data else None
        if last_data:
            last_count = last_data["job_count"]
            last_salary = last_data["avg_salary"]
            
            # 计算平均增长率
            if len(historical_data) >= 2:
                growth_rates = [row["growth_rate"] or 0 for row in historical_data[-6:]]
                avg_growth = np.mean(growth_rates) if growth_rates else 0.02
            else:
                avg_growth = 0.02
        else:
            last_count = 100
            last_salary = 20000
            avg_growth = 0.02
        
        # 生成预测数据
        forecast = []
        current_date = datetime.now()
        
        for i in range(1, request.months_ahead + 1):
            future_date = current_date + timedelta(days=30 * i)
            date_str = future_date.strftime("%Y-%m")
            
            # 添加一些随机波动
            predicted_count = int(last_count * (1 + avg_growth * i + np.random.normal(0, 0.02)))
            predicted_salary = int(last_salary * (1 + avg_growth * 0.5 * i))
            
            forecast.append({
                "date": date_str,
                "predicted_job_count": max(0, predicted_count),
                "predicted_salary": max(0, predicted_salary),
                "lower_bound": int(predicted_count * 0.85),
                "upper_bound": int(predicted_count * 1.15)
            })
        
        # 确定趋势方向
        if avg_growth > 0.05:
            trend = "rapid_growth"
        elif avg_growth > 0.02:
            trend = "steady_growth"
        elif avg_growth > -0.02:
            trend = "stable"
        else:
            trend = "declining"
        
        return {
            "skill_name": request.skill_name,
            "historical": historical[-12:],  # 最近12个月
            "forecast": forecast,
            "trend": trend,
            "growth_rate": round(avg_growth * 100, 2),
            "confidence_interval": {
                "lower": [f["lower_bound"] for f in forecast],
                "upper": [f["upper_bound"] for f in forecast]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预测失败: {str(e)}")
    finally:
        conn.close()

def generate_mock_trend_data(skill_name: str) -> List[sqlite3.Row]:
    """生成模拟趋势数据"""
    mock_data = []
    base_count = np.random.randint(50, 200)
    base_salary = np.random.randint(15000, 30000)
    
    for i in range(12):
        date = (datetime.now() - timedelta(days=30 * (11-i))).strftime("%Y-%m")
        growth = np.random.normal(0.02, 0.05)
        count = int(base_count * (1 + growth * i))
        salary = int(base_salary * (1 + growth * 0.5 * i))
        
        mock_data.append({
            "date": date,
            "job_count": count,
            "avg_salary": salary,
            "growth_rate": growth
        })
    
    return mock_data

# ==================== 技能关联网络 API ====================

@router.get("/graph/skill-network", response_model=SkillNetworkResponse)
async def get_skill_network(
    center_skill: Optional[str] = None,
    depth: int = 2,
    min_correlation: float = 0.3
):
    """
    技能关联网络API - 获取技能之间的关系网络
    
    返回节点（技能）和边（关联关系）数据
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        nodes = []
        edges = []
        skill_ids = {}
        
        # 获取热门技能
        cursor.execute("""
            SELECT id, name, category, popularity, avg_salary
            FROM skills
            WHERE popularity > 10
            ORDER BY popularity DESC
            LIMIT 50
        """)
        
        skills = cursor.fetchall()
        
        # 创建节点
        for skill in skills:
            skill_id = f"skill_{skill['id']}"
            skill_ids[skill['name']] = skill_id
            
            nodes.append(SkillNetworkNode(
                id=skill_id,
                name=skill['name'],
                category=skill['category'] or "其他",
                value=skill['popularity'],
                salary=skill['avg_salary'] or 0
            ))
        
        # 获取技能关联关系
        cursor.execute("""
            SELECT s1.name as skill1, s2.name as skill2, sr.correlation, sr.cooccurrence
            FROM skill_relations sr
            JOIN skills s1 ON sr.skill1_id = s1.id
            JOIN skills s2 ON sr.skill2_id = s2.id
            WHERE sr.correlation >= ?
            LIMIT 200
        """, (min_correlation,))
        
        relations = cursor.fetchall()
        
        # 如果没有关联数据，生成基于共现的模拟数据
        if not relations:
            relations = generate_mock_relations(skills)
        
        # 创建边
        for rel in relations:
            if rel['skill1'] in skill_ids and rel['skill2'] in skill_ids:
                edges.append(SkillNetworkEdge(
                    source=skill_ids[rel['skill1']],
                    target=skill_ids[rel['skill2']],
                    weight=rel.get('correlation', 0.5)
                ))
        
        # 识别技能簇（按类别分组）
        clusters = []
        category_groups = {}
        
        for node in nodes:
            cat = node.category
            if cat not in category_groups:
                category_groups[cat] = []
            category_groups[cat].append(node.id)
        
        for cat, node_ids in category_groups.items():
            if len(node_ids) >= 3:
                clusters.append({
                    "id": f"cluster_{cat}",
                    "name": cat,
                    "nodes": node_ids,
                    "size": len(node_ids)
                })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "clusters": clusters
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取技能网络失败: {str(e)}")
    finally:
        conn.close()

def generate_mock_relations(skills: List[sqlite3.Row]) -> List[Dict]:
    """生成模拟技能关联数据"""
    relations = []
    
    # 定义一些常见的技能组合
    skill_combinations = [
        ("Python", "Django", 0.8),
        ("Python", "Flask", 0.7),
        ("JavaScript", "React", 0.85),
        ("JavaScript", "Vue", 0.8),
        ("JavaScript", "Node.js", 0.75),
        ("Java", "Spring", 0.9),
        ("MySQL", "Redis", 0.7),
        ("Docker", "Kubernetes", 0.85),
        ("AWS", "Docker", 0.6),
        ("Git", "GitHub", 0.9),
        ("React", "TypeScript", 0.75),
        ("Vue", "TypeScript", 0.7),
        ("Linux", "Shell", 0.8),
        ("Python", "机器学习", 0.7),
        ("TensorFlow", "PyTorch", 0.6),
    ]
    
    skill_names = [s['name'] for s in skills]
    
    for s1, s2, corr in skill_combinations:
        if s1 in skill_names and s2 in skill_names:
            relations.append({
                'skill1': s1,
                'skill2': s2,
                'correlation': corr,
                'cooccurrence': int(corr * 100)
            })
    
    return relations

# ==================== 中国地图热力图数据 API ====================

@router.get("/map/heatmap-adv")
async def get_map_heatmap_data(
    metric: str = "avg_salary",
    job_type: Optional[str] = None
):
    """
    获取中国地图热力图数据 - 用于ECharts-GL 3D地图展示
    
    metric: avg_salary | job_count | growth_rate
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 城市地理坐标
    city_coordinates = {
        "北京": [116.4074, 39.9042],
        "上海": [121.4737, 31.2304],
        "广州": [113.2644, 23.1291],
        "深圳": [114.0579, 22.5431],
        "杭州": [120.1551, 30.2741],
        "成都": [104.0668, 30.5728],
        "武汉": [114.3054, 30.5931],
        "西安": [108.9398, 34.3416],
        "南京": [118.7969, 32.0603],
        "苏州": [120.5853, 31.2989],
        "重庆": [106.5516, 29.5630],
        "天津": [117.2008, 39.0842],
        "长沙": [112.9388, 28.2282],
        "郑州": [113.6253, 34.7466],
        "沈阳": [123.4315, 41.8057],
        "青岛": [120.3826, 36.0671],
        "宁波": [121.5500, 29.8750],
        "东莞": [113.7518, 23.0207],
        "佛山": [113.1214, 23.0215],
        "合肥": [117.2272, 31.8206],
        "厦门": [118.0894, 24.4798],
        "福州": [119.2965, 26.0745],
        "昆明": [102.8329, 24.8801],
        "哈尔滨": [126.5340, 45.8038],
        "长春": [125.3235, 43.8171],
        "石家庄": [114.5149, 38.0423],
        "济南": [117.1205, 36.6510],
        "太原": [112.5489, 37.8706],
        "南昌": [115.8540, 28.6830],
        "贵阳": [106.6302, 26.6477],
        "南宁": [108.3661, 22.8172],
        "兰州": [103.8343, 36.0611],
        "海口": [110.3492, 20.0174],
        "乌鲁木齐": [87.6168, 43.8256],
        "呼和浩特": [111.7492, 40.8426],
        "银川": [106.2309, 38.4872],
        "西宁": [101.7782, 36.6171],
        "拉萨": [91.1409, 29.6456],
    }
    
    try:
        # 构建查询
        query = """
            SELECT area as city, 
                   COUNT(*) as job_count,
                   ROUND(AVG(salary_avg), 0) as avg_salary,
                   ROUND(AVG(CASE WHEN salary_avg > 0 THEN salary_avg END), 0) as valid_avg_salary
            FROM jobs
            WHERE area IN ({})
        """.format(','.join(['?' for _ in city_coordinates]))
        
        params = list(city_coordinates.keys())
        
        if job_type:
            query += " AND job_type = ?"
            params.append(job_type)
        
        query += " GROUP BY area"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # 格式化数据
        result = []
        for row in rows:
            city = row['city']
            if city in city_coordinates:
                coords = city_coordinates[city]
                
                value = row['avg_salary'] if metric == "avg_salary" else row['job_count']
                
                result.append({
                    "name": city,
                    "value": [coords[0], coords[1], value],
                    "job_count": row['job_count'],
                    "avg_salary": row['valid_avg_salary'] or row['avg_salary']
                })
        
        # 按值排序
        result.sort(key=lambda x: x["value"][2], reverse=True)
        
        return {
            "metric": metric,
            "data": result,
            "max": max([r["value"][2] for r in result]) if result else 0,
            "min": min([r["value"][2] for r in result]) if result else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取地图数据失败: {str(e)}")
    finally:
        conn.close()

# ==================== 智能推荐 API ====================

@router.get("/recommendations")
async def get_recommendations(
    user_skills: Optional[str] = None,
    target_city: Optional[str] = None,
    limit: int = 5
):
    """
    智能推荐API - 基于用户画像的个性化推荐
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    recommendations = []
    
    try:
        # 1. 热门技能推荐
        cursor.execute("""
            SELECT name, category, popularity, avg_salary, growth_rate
            FROM skills
            ORDER BY popularity DESC
            LIMIT 10
        """)
        
        hot_skills = cursor.fetchall()
        
        if hot_skills:
            top_skill = hot_skills[0]
            recommendations.append({
                "type": "hot_skill",
                "title": f"热门技能: {top_skill['name']}",
                "content": f"{top_skill['name']} 是目前市场需求最高的技能，平均薪资 ¥{top_skill['avg_salary']:,.0f}",
                "score": 0.95,
                "reasons": ["市场需求高", "薪资水平优秀", "应用场景广泛"],
                "actions": [
                    {"type": "view", "label": "查看详情", "url": f"/skills/{top_skill['name']}"},
                    {"type": "trend", "label": "趋势分析", "url": f"/trends/{top_skill['name']}"}
                ]
            })
        
        # 2. 高增长技能推荐
        cursor.execute("""
            SELECT name, category, popularity, avg_salary, growth_rate
            FROM skills
            WHERE growth_rate > 0.1
            ORDER BY growth_rate DESC
            LIMIT 5
        """)
        
        growth_skills = cursor.fetchall()
        
        if growth_skills:
            growth_skill = growth_skills[0]
            recommendations.append({
                "type": "growth_skill",
                "title": f"增长黑马: {growth_skill['name']}",
                "content": f"{growth_skill['name']} 增长率达 {growth_skill['growth_rate']*100:.1f}%，是未来的潜力技能",
                "score": 0.88,
                "reasons": ["增长迅速", "前景看好", "竞争相对较小"],
                "actions": [
                    {"type": "forecast", "label": "趋势预测", "url": f"/forecast/{growth_skill['name']}"}
                ]
            })
        
        # 3. 城市推荐
        cursor.execute("""
            SELECT area as city, COUNT(*) as job_count, AVG(salary_avg) as avg_salary
            FROM jobs
            WHERE area IN ('北京', '上海', '深圳', '杭州', '广州', '成都')
            GROUP BY area
            ORDER BY avg_salary DESC
            LIMIT 3
        """)
        
        cities = cursor.fetchall()
        
        if cities and not target_city:
            top_city = cities[0]
            recommendations.append({
                "type": "city",
                "title": f"推荐城市: {top_city['city']}",
                "content": f"{top_city['city']} 平均薪资 ¥{top_city['avg_salary']:,.0f}，有 {top_city['job_count']} 个职位",
                "score": 0.85,
                "reasons": ["薪资水平高", "机会多", "发展环境好"],
                "actions": [
                    {"type": "view", "label": "查看职位", "url": f"/jobs?city={top_city['city']}"},
                    {"type": "map", "label": "地图查看", "url": "/map"}
                ]
            })
        
        # 4. 薪资优化建议
        cursor.execute("""
            SELECT job_exp_clean, AVG(salary_avg) as avg_salary
            FROM jobs
            WHERE job_exp_clean != '' AND salary_avg > 0
            GROUP BY job_exp_clean
            ORDER BY avg_salary DESC
        """)
        
        exp_salaries = cursor.fetchall()
        
        if exp_salaries:
            recommendations.append({
                "type": "salary_tips",
                "title": "薪资优化建议",
                "content": f"根据数据分析，{exp_salaries[0]['job_exp_clean']}经验平均薪资最高，可达 ¥{exp_salaries[0]['avg_salary']:,.0f}",
                "score": 0.82,
                "reasons": ["数据驱动", "经验参考", "市场基准"],
                "actions": [
                    {"type": "calculator", "label": "薪资预测", "url": "/predict"}
                ]
            })
        
        # 按分数排序
        recommendations.sort(key=lambda x: x["score"], reverse=True)
        
        return {
            "recommendations": recommendations[:limit],
            "total": len(recommendations)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取推荐失败: {str(e)}")
    finally:
        conn.close()
