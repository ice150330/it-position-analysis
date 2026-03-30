"""
IT岗位招聘数据分析平台 v2.0
XGBoost薪资预测模型 - Phase 2

特征工程：
- 经验年限 (0-4)
- 学历等级 (1-4)
- 城市等级 (1-3)
- 技术栈编码 (多热编码)
"""

import sqlite3
import numpy as np
from typing import List, Dict, Tuple, Optional
import pickle
from pathlib import Path

# 尝试导入xgboost，如果未安装则使用备用方案
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("警告: xgboost未安装，将使用RandomForest作为备选")
    from sklearn.ensemble import RandomForestRegressor

from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

from app.database import get_db_connection

class SalaryPredictorV2:
    """v2.0 薪资预测模型 - XGBoost集成学习"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.city_encoder = LabelEncoder()
        self.tech_encoder = LabelEncoder()
        self.is_trained = False
        
        # 模型文件路径
        self.model_dir = Path(__file__).parent.parent.parent / "models"
        self.model_dir.mkdir(exist_ok=True)
        self.model_path = self.model_dir / "salary_predictor_v2.pkl"
    
    def _get_city_level(self, city: str) -> int:
        """获取城市等级 (1-3)"""
        tier1 = ['北京', '上海', '深圳', '广州']
        tier2 = ['杭州', '南京', '苏州', '成都', '武汉', '西安', '重庆', '天津']
        
        if city in tier1:
            return 3  # 一线城市
        elif city in tier2:
            return 2  # 二线城市
        else:
            return 1  # 其他城市
    
    def _get_edu_level(self, edu: str) -> int:
        """获取学历等级 (1-4)"""
        edu_map = {
            '大专': 1,
            '本科': 2,
            '硕士': 3,
            '博士': 4,
            '不限': 2,
        }
        return edu_map.get(edu, 2)
    
    def _extract_features(self, jobs: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """从职位数据提取特征"""
        features = []
        targets = []
        
        for job in jobs:
            # 经验年限 (0-4)
            exp_map = {'应届生': 0, '1年以下': 0, '1-3年': 1, '3-5年': 2, '5-10年': 3, '10年以上': 4}
            exp = exp_map.get(job.get('job_exp_clean', ''), 2)
            
            # 学历等级
            edu = self._get_edu_level(job.get('job_edu', '本科'))
            
            # 城市等级
            city = self._get_city_level(job.get('area', ''))
            
            # 技术栈特征 (从职位名称提取)
            job_name = job.get('job_name', '').lower()
            tech_features = [
                1 if 'python' in job_name else 0,
                1 if 'java' in job_name else 0,
                1 if 'go' in job_name or 'golang' in job_name else 0,
                1 if 'react' in job_name else 0,
                1 if 'vue' in job_name else 0,
                1 if 'ai' in job_name or '人工智能' in job_name else 0,
                1 if '大数据' in job_name or 'hadoop' in job_name else 0,
                1 if '运维' in job_name else 0,
                1 if '前端' in job_name else 0,
                1 if '后端' in job_name or '后台' in job_name else 0,
            ]
            
            # 组合特征
            feature = [exp, edu, city] + tech_features
            features.append(feature)
            
            # 目标值 (平均薪资)
            salary = job.get('salary_avg', 0)
            targets.append(salary)
        
        return np.array(features), np.array(targets)
    
    def train(self, force_retrain: bool = False) -> Dict:
        """训练模型"""
        if self.is_trained and not force_retrain and self.model_path.exists():
            print("模型已存在，加载缓存...")
            self._load_model()
            return {"status": "loaded", "message": "从缓存加载模型"}
        
        print("开始训练薪资预测模型...")
        
        # 获取训练数据
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT job_name, job_exp_clean, job_edu, area, salary_avg
            FROM jobs
            WHERE salary_avg > 0 AND salary_avg < 100000
        """)
        jobs = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        print(f"训练数据: {len(jobs)} 条职位")
        
        # 提取特征
        X, y = self._extract_features(jobs)
        
        # 划分训练集和测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # 标准化特征
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # 训练模型
        if XGBOOST_AVAILABLE:
            self.model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                subsample=0.8,
                colsample_bytree=0.8,
                random_state=42
            )
        else:
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        
        self.model.fit(X_train_scaled, y_train)
        
        # 评估模型
        y_pred = self.model.predict(X_test_scaled)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        print(f"模型评估 - MAE: {mae:.0f}, R²: {r2:.3f}")
        
        self.is_trained = True
        self._save_model()
        
        return {
            "status": "trained",
            "samples": len(jobs),
            "mae": round(mae, 2),
            "r2": round(r2, 3),
            "model_type": "XGBoost" if XGBOOST_AVAILABLE else "RandomForest"
        }
    
    def predict(self, experience: int, education: int, city: str, 
                tech_stack: List[str]) -> Dict:
        """预测薪资"""
        if not self.is_trained:
            self.train()
        
        # 构建特征
        city_level = self._get_city_level(city)
        
        # 技术栈编码
        tech_set = set(t.lower() for t in tech_stack)
        tech_features = [
            1 if 'python' in tech_set else 0,
            1 if 'java' in tech_set else 0,
            1 if 'go' in tech_set or 'golang' in tech_set else 0,
            1 if 'react' in tech_set else 0,
            1 if 'vue' in tech_set else 0,
            1 if 'ai' in tech_set else 0,
            1 if '大数据' in tech_set else 0,
            1 if '运维' in tech_set else 0,
            1 if '前端' in tech_set else 0,
            1 if '后端' in tech_set else 0,
        ]
        
        feature = np.array([[experience, education, city_level] + tech_features])
        feature_scaled = self.scaler.transform(feature)
        
        # 预测
        prediction = self.model.predict(feature_scaled)[0]
        
        # 计算预测区间 (假设正态分布)
        std_factor = 0.15  # 15%波动
        min_salary = int(prediction * (1 - std_factor))
        max_salary = int(prediction * (1 + std_factor))
        
        return {
            "predicted_min": min_salary,
            "predicted_max": max_salary,
            "predicted_avg": int(prediction),
            "confidence": 0.85,
            "model_version": "v2.0",
            "features": {
                "experience": experience,
                "education": education,
                "city_level": city_level,
                "tech_count": len(tech_stack)
            }
        }
    
    def _save_model(self):
        """保存模型"""
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'is_trained': self.is_trained
            }, f)
        print(f"模型已保存: {self.model_path}")
    
    def _load_model(self):
        """加载模型"""
        with open(self.model_path, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.scaler = data['scaler']
            self.is_trained = data['is_trained']
        print(f"模型已加载: {self.model_path}")
    
    def get_feature_importance(self) -> List[Dict]:
        """获取特征重要性"""
        if not self.is_trained:
            return []
        
        feature_names = [
            '经验年限', '学历等级', '城市等级',
            'Python', 'Java', 'Go', 'React', 'Vue',
            'AI', '大数据', '运维', '前端', '后端'
        ]
        
        importance = self.model.feature_importances_
        
        return [
            {"feature": name, "importance": round(imp, 4)}
            for name, imp in zip(feature_names, importance)
        ]

# 全局模型实例
_predictor = None

def get_salary_predictor() -> SalaryPredictorV2:
    """获取薪资预测模型实例"""
    global _predictor
    if _predictor is None:
        _predictor = SalaryPredictorV2()
    return _predictor
