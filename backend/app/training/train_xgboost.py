"""
XGBoost 薪资预测模型训练脚本
用于训练薪资预测模型并保存
"""

import sqlite3
import numpy as np
import pandas as pd
from pathlib import Path
import json
import pickle
from datetime import datetime

# 检查是否有xgboost，如果没有使用替代方案
try:
    import xgboost as xgb
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False
    print("⚠️ XGBoost未安装，将使用随机森林替代")
    from sklearn.ensemble import RandomForestRegressor

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score

# 数据库路径
DB_PATH = Path(__file__).parent.parent / "database" / "jobs.db"
MODEL_PATH = Path(__file__).parent.parent / "models"
MODEL_PATH.mkdir(exist_ok=True)


def load_training_data():
    """加载训练数据"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 获取职位数据
    cursor.execute("""
        SELECT j.*, c.size as company_size, c.stage as company_stage
        FROM jobs j
        LEFT JOIN companies c ON j.company_name = c.name
        WHERE j.salary_avg > 0 AND j.salary_avg < 100000
    """)
    
    jobs = cursor.fetchall()
    
    # 获取技能数据
    cursor.execute("SELECT * FROM skills")
    skills = {s['name']: s for s in cursor.fetchall()}
    
    conn.close()
    
    return jobs, skills


def prepare_features(jobs, skills):
    """准备特征数据"""
    
    # 城市编码
    cities = list(set([job['area'] for job in jobs if job['area']]))
    city_encoder = LabelEncoder()
    city_encoder.fit(cities)
    
    # 经验编码
    exp_levels = ['经验不限', '1年以下', '1-3年', '3-5年', '5-10年', '10年以上']
    exp_map = {level: i for i, level in enumerate(exp_levels)}
    
    # 学历编码
    edu_levels = {'高中': 1, '大专': 2, '本科': 3, '硕士': 4, '博士': 5}
    
    # 公司规模编码
    size_levels = ['0-20人', '20-99人', '100-499人', '500-999人', '1000-9999人', '10000人以上']
    size_map = {size: i for i, size in enumerate(size_levels)}
    
    features = []
    targets = []
    
    for job in jobs:
        try:
            # 基础特征
            feature = []
            
            # 1. 城市特征
            city = job['area'] or '北京'
            if city in cities:
                city_encoded = city_encoder.transform([city])[0]
            else:
                city_encoded = 0
            feature.append(city_encoded)
            
            # 2. 经验特征
            exp = job['job_exp_clean'] or '经验不限'
            feature.append(exp_map.get(exp, 0))
            
            # 3. 学历特征
            edu = job['edu_level'] or 3
            feature.append(edu)
            
            # 4. 公司规模特征
            size = job['company_size'] or '100-499人'
            feature.append(size_map.get(size, 2))
            
            # 5. 职位类型特征 (基于job_name关键词)
            job_name = job['job_name'] or ''
            job_type_features = extract_job_type_features(job_name)
            feature.extend(job_type_features)
            
            # 6. 公司阶段特征
            stage = job['company_stage'] or ''
            stage_encoded = encode_company_stage(stage)
            feature.append(stage_encoded)
            
            # 目标变量：薪资
            salary = job['salary_avg']
            if salary and salary > 0:
                features.append(feature)
                targets.append(salary)
                
        except Exception as e:
            continue
    
    return np.array(features), np.array(targets), {
        'city_encoder': city_encoder,
        'exp_map': exp_map,
        'edu_levels': edu_levels,
        'size_map': size_map
    }


def extract_job_type_features(job_name):
    """提取职位类型特征"""
    job_name = job_name.lower()
    
    # 定义关键词
    keywords = [
        'java', 'python', '前端', 'react', 'vue', 'angular',
        'android', 'ios', 'php', 'go', 'golang', 'c++', 'c#',
        '算法', 'ai', '人工智能', '大数据', '运维', '测试',
        '产品', '设计', '运营', '数据分析', '架构', '全栈'
    ]
    
    features = []
    for keyword in keywords:
        features.append(1 if keyword in job_name else 0)
    
    return features


def encode_company_stage(stage):
    """编码公司阶段"""
    stage_map = {
        '未融资': 0,
        '天使轮': 1,
        'A轮': 2,
        'B轮': 3,
        'C轮': 4,
        'D轮及以上': 5,
        '上市公司': 6,
        '不需要融资': 4
    }
    return stage_map.get(stage, 2)


def train_xgboost_model(X, y):
    """训练XGBoost模型"""
    
    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # 标准化特征
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    if HAS_XGBOOST:
        # 使用XGBoost
        model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            objective='reg:squarederror'
        )
    else:
        # 使用随机森林作为替代
        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
    
    print("🚀 开始训练模型...")
    model.fit(X_train_scaled, y_train)
    
    # 评估模型
    y_pred = model.predict(X_test_scaled)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"✅ 模型训练完成!")
    print(f"   MAE: ¥{mae:,.0f}")
    print(f"   R²: {r2:.3f}")
    
    return model, scaler, {
        'mae': mae,
        'r2': r2,
        'test_samples': len(y_test)
    }


def save_model(model, scaler, encoders, metrics):
    """保存模型和相关数据"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存模型
    if HAS_XGBOOST:
        model_path = MODEL_PATH / f"salary_predictor_xgb_{timestamp}.json"
        model.save_model(str(model_path))
    else:
        model_path = MODEL_PATH / f"salary_predictor_rf_{timestamp}.pkl"
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
    
    # 保存scaler
    scaler_path = MODEL_PATH / f"scaler_{timestamp}.pkl"
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    
    # 保存encoders
    encoders_path = MODEL_PATH / f"encoders_{timestamp}.json"
    # 将LabelEncoder转换为可序列化的格式
    encoders_serializable = {
        'exp_map': encoders['exp_map'],
        'edu_levels': encoders['edu_levels'],
        'size_map': encoders['size_map'],
        'cities': encoders['city_encoder'].classes_.tolist()
    }
    with open(encoders_path, 'w') as f:
        json.dump(encoders_serializable, f, ensure_ascii=False, indent=2)
    
    # 保存指标
    metrics_path = MODEL_PATH / f"metrics_{timestamp}.json"
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    # 保存最新模型链接
    latest_info = {
        'model_path': str(model_path),
        'scaler_path': str(scaler_path),
        'encoders_path': str(encoders_path),
        'metrics': metrics,
        'timestamp': timestamp,
        'model_type': 'xgboost' if HAS_XGBOOST else 'random_forest'
    }
    
    with open(MODEL_PATH / 'latest_model.json', 'w') as f:
        json.dump(latest_info, f, indent=2)
    
    print(f"💾 模型已保存到: {MODEL_PATH}")
    
    return latest_info


def main():
    """主函数"""
    print("=" * 50)
    print("🤖 XGBoost 薪资预测模型训练")
    print("=" * 50)
    
    # 1. 加载数据
    print("\n📊 加载训练数据...")
    jobs, skills = load_training_data()
    print(f"   加载了 {len(jobs)} 条职位数据")
    
    # 2. 准备特征
    print("\n🔧 准备特征...")
    X, y, encoders = prepare_features(jobs, skills)
    print(f"   特征维度: {X.shape[1]}")
    print(f"   样本数量: {X.shape[0]}")
    
    # 3. 训练模型
    print("\n" + "=" * 50)
    model, scaler, metrics = train_xgboost_model(X, y)
    
    # 4. 保存模型
    print("\n" + "=" * 50)
    info = save_model(model, scaler, encoders, metrics)
    
    print("\n✨ 训练完成!")
    print(f"   模型类型: {info['model_type']}")
    print(f"   R² 分数: {metrics['r2']:.3f}")
    print(f"   平均绝对误差: ¥{metrics['mae']:,.0f}")
    
    return info


if __name__ == "__main__":
    main()
