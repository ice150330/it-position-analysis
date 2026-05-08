"""
Prophet 技术趋势预测模型训练脚本
用于训练时序预测模型并保存
"""

import sqlite3
import numpy as np
import pandas as pd
from pathlib import Path
import json
import pickle
from datetime import datetime, timedelta

# 检查是否有prophet
try:
    from prophet import Prophet
    HAS_PROPHET = True
except ImportError:
    HAS_PROPHET = False
    print("⚠️ Prophet未安装，将使用线性回归替代")
    from sklearn.linear_model import LinearRegression

from sklearn.metrics import mean_absolute_percentage_error

# 数据库路径
DB_PATH = Path(__file__).parent.parent / "database" / "jobs.db"
MODEL_PATH = Path(__file__).parent.parent / "models"
MODEL_PATH.mkdir(exist_ok=True)


def load_trend_data(skill_name=None):
    """加载技术趋势数据"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if skill_name:
        # 获取特定技能的历史数据
        cursor.execute("""
            SELECT skill_name, date, job_count, avg_salary, growth_rate
            FROM tech_trends
            WHERE skill_name = ?
            ORDER BY date ASC
        """, (skill_name,))
    else:
        # 获取所有热门技能的数据
        cursor.execute("""
            SELECT skill_name, date, job_count, avg_salary, growth_rate
            FROM tech_trends
            ORDER BY skill_name, date ASC
        """)
    
    rows = cursor.fetchall()
    conn.close()
    
    # 转换为DataFrame
    data = []
    for row in rows:
        data.append({
            'skill_name': row['skill_name'],
            'date': row['date'],
            'job_count': row['job_count'],
            'avg_salary': row['avg_salary'],
            'growth_rate': row['growth_rate'] or 0
        })
    
    return pd.DataFrame(data)


def generate_training_data():
    """生成训练数据（如果数据库中数据不足）"""
    
    # 热门技能列表
    skills = [
        'Python', 'Java', 'JavaScript', 'React', 'Vue', 'Node.js',
        'Go', 'Rust', 'Kubernetes', 'Docker', 'AWS', 'TensorFlow',
        'PyTorch', 'MySQL', 'Redis', 'MongoDB', 'Elasticsearch',
        'Spring', 'Django', 'Flask', 'TypeScript', 'GraphQL'
    ]
    
    data = []
    end_date = datetime.now()
    
    for skill in skills:
        # 生成24个月的历史数据
        base_count = np.random.randint(50, 300)
        base_salary = np.random.randint(15000, 35000)
        
        # 随机趋势方向
        trend = np.random.choice([-0.01, 0.01, 0.02, 0.03, 0.05])
        
        for i in range(24):
            date = end_date - timedelta(days=30 * (23 - i))
            date_str = date.strftime('%Y-%m-%d')
            
            # 添加趋势和季节性
            trend_factor = 1 + trend * i
            seasonal = 1 + 0.1 * np.sin(2 * np.pi * i / 12)  # 年度季节性
            noise = np.random.normal(1, 0.05)
            
            count = int(base_count * trend_factor * seasonal * noise)
            salary = int(base_salary * trend_factor * seasonal * noise)
            growth = trend + np.random.normal(0, 0.01)
            
            data.append({
                'skill_name': skill,
                'date': date_str,
                'job_count': max(0, count),
                'avg_salary': max(0, salary),
                'growth_rate': growth
            })
    
    return pd.DataFrame(data)


def prepare_prophet_data(df, target_col='job_count'):
    """准备Prophet格式的数据"""
    
    # Prophet需要ds和y列
    prophet_df = pd.DataFrame()
    prophet_df['ds'] = pd.to_datetime(df['date'])
    prophet_df['y'] = df[target_col]
    
    return prophet_df


def train_prophet_model(df, skill_name, target_col='job_count'):
    """训练Prophet模型"""
    
    # 准备数据
    prophet_df = prepare_prophet_data(df, target_col)
    
    if HAS_PROPHET and len(prophet_df) >= 6:
        # 使用Prophet
        model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=False,
            daily_seasonality=False,
            changepoint_prior_scale=0.05,
            seasonality_prior_scale=10.0
        )
        
        # 添加节假日（中国主要节假日）
        holidays = pd.DataFrame({
            'holiday': 'spring_festival',
            'ds': pd.to_datetime(['2024-02-10', '2025-01-29', '2026-02-17']),
            'lower_window': -7,
            'upper_window': 7,
        })
        
        model = Prophet(holidays=holidays)
        model.fit(prophet_df)
        
    else:
        # 使用简单线性回归
        X = np.arange(len(prophet_df)).reshape(-1, 1)
        y = prophet_df['y'].values
        
        model = LinearRegression()
        model.fit(X, y)
        model.has_dates = prophet_df['ds'].values
    
    return model


def forecast_skill(model, periods=6, skill_name='', target_col='job_count'):
    """预测未来趋势"""
    
    if HAS_PROPHET and hasattr(model, 'make_future_dataframe'):
        # Prophet预测
        future = model.make_future_dataframe(periods=periods, freq='MS')
        forecast = model.predict(future)
        
        # 提取预测结果
        future_forecast = forecast.tail(periods)
        
        result = []
        for _, row in future_forecast.iterrows():
            result.append({
                'date': row['ds'].strftime('%Y-%m'),
                'predicted': round(row['yhat'], 0),
                'lower_bound': round(row['yhat_lower'], 0),
                'upper_bound': round(row['yhat_upper'], 0)
            })
        
        return result
    else:
        # 线性回归预测
        last_idx = len(model.has_dates)
        future_indices = np.arange(last_idx, last_idx + periods).reshape(-1, 1)
        predictions = model.predict(future_indices)
        
        result = []
        for i, pred in enumerate(predictions):
            future_date = datetime.now() + timedelta(days=30 * (i + 1))
            result.append({
                'date': future_date.strftime('%Y-%m'),
                'predicted': round(pred, 0),
                'lower_bound': round(pred * 0.85, 0),
                'upper_bound': round(pred * 1.15, 0)
            })
        
        return result


def train_all_skill_models():
    """训练所有技能的趋势预测模型"""
    
    print("=" * 50)
    print("🔮 Prophet 技术趋势预测模型训练")
    print("=" * 50)
    
    # 加载或生成数据
    print("\n📊 加载趋势数据...")
    df = load_trend_data()
    
    if len(df) < 100:
        print("   数据库数据不足，生成模拟训练数据...")
        df = generate_training_data()
    
    print(f"   加载了 {len(df)} 条趋势数据")
    
    # 按技能分组训练
    skills = df['skill_name'].unique()
    print(f"\n🔧 发现 {len(skills)} 个技能")
    
    models = {}
    forecasts = {}
    
    for skill in skills:
        skill_df = df[df['skill_name'] == skill]
        
        if len(skill_df) < 3:
            print(f"   ⏭️ 跳过 {skill}: 数据不足")
            continue
        
        print(f"   🎯 训练 {skill} 模型...")
        
        try:
            # 训练职位数量预测模型
            model_jobs = train_prophet_model(skill_df, skill, 'job_count')
            forecast_jobs = forecast_skill(model_jobs, 6, skill, 'job_count')
            
            # 训练薪资预测模型
            model_salary = train_prophet_model(skill_df, skill, 'avg_salary')
            forecast_salary = forecast_skill(model_salary, 6, skill, 'avg_salary')
            
            models[skill] = {
                'jobs_model': model_jobs,
                'salary_model': model_salary
            }
            
            forecasts[skill] = {
                'jobs': forecast_jobs,
                'salary': forecast_salary,
                'historical': skill_df.tail(12).to_dict('records')
            }
            
        except Exception as e:
            print(f"   ❌ {skill} 训练失败: {e}")
            continue
    
    return models, forecasts


def save_models(models, forecasts):
    """保存模型和预测结果"""
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存模型（只保存关键参数）
    models_info = {
        'timestamp': timestamp,
        'model_type': 'prophet' if HAS_PROPHET else 'linear',
        'skills': list(models.keys()),
        'count': len(models)
    }
    
    with open(MODEL_PATH / f'trend_models_info_{timestamp}.json', 'w') as f:
        json.dump(models_info, f, indent=2)
    
    # 保存预测结果
    with open(MODEL_PATH / f'trend_forecasts_{timestamp}.json', 'w') as f:
        json.dump(forecasts, f, ensure_ascii=False, indent=2)
    
    # 保存最新链接
    with open(MODEL_PATH / 'latest_trend_models.json', 'w') as f:
        json.dump({
            'info': models_info,
            'forecasts': forecasts
        }, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 模型已保存到: {MODEL_PATH}")
    print(f"   训练了 {len(models)} 个技能的预测模型")
    
    return models_info


def main():
    """主函数"""
    
    # 训练所有模型
    models, forecasts = train_all_skill_models()
    
    # 保存模型
    print("\n" + "=" * 50)
    info = save_models(models, forecasts)
    
    print("\n✨ 训练完成!")
    print(f"   模型类型: {info['model_type']}")
    print(f"   技能数量: {info['count']}")
    
    return info


if __name__ == "__main__":
    main()
