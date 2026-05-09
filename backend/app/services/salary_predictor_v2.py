"""
IT岗位招聘数据分析平台 v2.0
XGBoost薪资预测模型 - Phase 2

特征工程：
- 经验年限 (0-4)
- 学历等级 (1-4)
- 城市等级 (1-3)
- 技术栈编码 (多热编码)
"""

import pickle
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 尝试导入xgboost，如果未安装则使用备用方案
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("警告: xgboost未安装，将使用RandomForest作为备选")
    from sklearn.ensemble import RandomForestRegressor

from app.core import DatabaseException, get_db, get_settings
from app.services.feature_encoder import FeatureEncoder


class SalaryPredictorV2:
    """v2.0 薪资预测模型 - XGBoost集成学习"""

    def __init__(self) -> None:
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False

        # 模型文件路径 - 使用 settings
        settings = get_settings()
        self.model_dir = settings.project_root / settings.model_path
        self.model_dir.mkdir(exist_ok=True)
        self.model_path = self.model_dir / "salary_predictor_v2.pkl"

    def _get_city_level(self, city: str) -> int:
        """获取城市等级 (1-3) - 使用FeatureEncoder"""
        return FeatureEncoder.get_city_tier(city)

    def _get_edu_level(self, edu: str) -> int:
        """获取学历等级 (1-4) - 使用FeatureEncoder"""
        return FeatureEncoder.encode_education(edu)

    def _extract_features(self, jobs: list[dict[str, Any]]) -> tuple[np.ndarray, np.ndarray]:
        """从职位数据提取特征 - 使用FeatureEncoder"""
        features = []
        targets = []

        for job in jobs:
            # 经验年限 - 使用FeatureEncoder
            exp = FeatureEncoder.encode_experience(job.get('job_exp_clean', ''))

            # 学历等级 - 使用FeatureEncoder
            edu = self._get_edu_level(job.get('job_edu', '本科'))

            # 城市等级 - 使用FeatureEncoder
            city = self._get_city_level(job.get('area', ''))

            # 技术栈特征 - 使用FeatureEncoder
            job_name = job.get('job_name', '')
            tech_features = FeatureEncoder.extract_tech_features(job_name)

            # 组合特征
            feature = [exp, edu, city] + tech_features
            features.append(feature)

            # 目标值 (平均薪资)
            salary = job.get('salary_avg', 0)
            targets.append(salary)

        return np.array(features), np.array(targets)

    def train(self, force_retrain: bool = False) -> dict[str, Any]:
        """训练模型"""
        if self.is_trained and not force_retrain and self.model_path.exists():
            print("模型已存在，加载缓存...")
            self._load_model()
            return {"status": "loaded", "message": "从缓存加载模型"}

        print("开始训练薪资预测模型...")

        # 获取训练数据
        try:
            db = get_db()
            rows = db.execute("""
                SELECT job_name, job_exp_clean, job_edu, area, salary_avg
                FROM jobs
                WHERE salary_avg > 0 AND salary_avg < 100000
            """)
            jobs = [dict(row) for row in rows]
        except Exception as e:
            raise DatabaseException("获取训练数据失败", details={"error": str(e)})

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
                tech_stack: list[str]) -> dict[str, Any]:
        """预测薪资"""
        if not self.is_trained:
            self.train()

        # 构建特征
        city_level = self._get_city_level(city)

        # 技术栈编码 - 使用FeatureEncoder
        tech_features = FeatureEncoder.extract_tech_features(' '.join(tech_stack))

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

    def _save_model(self) -> None:
        """保存模型"""
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'is_trained': self.is_trained
            }, f)
        print(f"模型已保存: {self.model_path}")

    def _load_model(self) -> None:
        """加载模型"""
        with open(self.model_path, 'rb') as f:
            data = pickle.load(f)
            self.model = data['model']
            self.scaler = data['scaler']
            self.is_trained = data['is_trained']
        print(f"模型已加载: {self.model_path}")

    def get_feature_importance(self) -> list[dict[str, Any]]:
        """获取特征重要性"""
        if not self.is_trained:
            return []

        # 动态生成特征名，与 _extract_features 一致：
        # 3 个基础特征 + FeatureEncoder.TECH_KEYWORDS 个技术特征
        feature_names = ['经验年限', '学历等级', '城市等级'] + list(FeatureEncoder.TECH_KEYWORDS)

        importance = self.model.feature_importances_

        # 防御性校验，避免 zip 隐式截断时不易察觉
        if len(feature_names) != len(importance):
            print(
                f"警告: feature_names({len(feature_names)}) 与 importance({len(importance)}) 长度不一致"
            )

        return [
            {"feature": name, "importance": round(float(imp), 4)}
            for name, imp in zip(feature_names, importance)
        ]


# 全局模型实例
_predictor: SalaryPredictorV2 | None = None


def get_salary_predictor() -> SalaryPredictorV2:
    """获取薪资预测模型实例"""
    global _predictor
    if _predictor is None:
        _predictor = SalaryPredictorV2()
    return _predictor
