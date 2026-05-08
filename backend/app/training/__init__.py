"""
模型训练模块
包含XGBoost和Prophet模型训练
"""

from .train_xgboost import train_xgboost_model, load_training_data, prepare_features
from .train_prophet import train_prophet_model, load_trend_data, forecast_skill

__all__ = [
    'train_xgboost_model',
    'load_training_data',
    'prepare_features',
    'train_prophet_model',
    'load_trend_data',
    'forecast_skill'
]
